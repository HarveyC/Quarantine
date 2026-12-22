class_name Kit
extends RefCounted
## In-mission effects of class passives, perks and mutation passives. OWNER: progression workstream.
## Rules, Combat, Infection and EnemyAI call these hooks at one line each; everything that
## changes state still happens inside Rules.apply / the phase functions, so it replicates.
##
## Unit status keys (stamped by Progression.apply_record, see docs/ARCHITECTURE.md):
##   "perks": Array[String]        perk ids the soldier owns
##   "mutations": {slot: id}       grafted mutations ("exposed", "mutating", "critical", "strain")
##   "rank": int, "uid": String    run rank and the run's soldier id
##   "bond": {"id", "partner"}     Bonded mutation and partner unit id (resolved at mission start)
##   "inoculated": bool            half Infection gain this fight (after a Serum cure)
##   "kit_mods": {stat: n}         stat deltas currently applied by refresh_stats
## Per-fight / per-turn bookkeeping keys are prefixed "k_" and are owned by this file.

const TRIAGE_REACH := 3.0   # Triage Cover: nothing farther than this can target the patient
const LAST_WALL_DEFENSE := 20
const STEADY_AIM := 10
const LURE_AIM := 15
const LURE_RADIUS := 6.0
const DEADEYE_CRIT := 100   # Deadeye: a Marked enemy in the open is always a crit
const BONES_FAR := 5
const WILLING_HOST_FLOOR := 25
const SPORE_VEIL_DAMAGE := 2
const UNBREAKABLE_STACKS := 3
const UNBREAKABLE_DAMAGE := 3
const CONTAGION_RADIUS := 2
const FLASHOVER_DAMAGE := 6
const FUEL_LINE_TURNS := 2
const VEINS_RADIUS := 2
const PERCH_FLARE_RADIUS := 3
const SHIELD_UP := 20


# ---------------------------------------------------------------- queries

static func is_soldier(u: Unit) -> bool:
	return u != null and u.team == Types.Team.PLAYER and not u.status.get("turned", false)


static func has_perk(u: Unit, id: String) -> bool:
	return is_soldier(u) and (u.status.get("perks", []) as Array).has(id)


static func has_passive(u: Unit, id: String) -> bool:
	return is_soldier(u) and PerkData.passive(u.kind).get("id", "") == id


## Grafted (awake or dormant).
static func has_mutation(u: Unit, id: String) -> bool:
	return u != null and (u.status.get("mutations", {}) as Dictionary).values().has(id)


## Grafted and the soldier's Infection is at the mutation's tier or higher.
static func awake(u: Unit, id: String) -> bool:
	return is_soldier(u) and has_mutation(u, id) and Infection.tier(u.infection) >= wakes_at(u, id)


## Infection tier `id` wakes at in `u`: its own, or one lower with the Early bloom keystone.
static func wakes_at(u: Unit, id: String) -> int:
	return maxi(Infection.Tier.EXPOSED, MutationData.awake_at(id) - (1 if GearFx.has(u, "ks_early_bloom") else 0))


static func awake_mutations(u: Unit) -> Array[String]:
	var out: Array[String] = []
	if not is_soldier(u):
		return out
	for id in (u.status.get("mutations", {}) as Dictionary).values():
		if awake(u, id):
			out.append(id)
	return out


static func bond_partner(s: GameState, u: Unit, id: String) -> Unit:
	var b: Dictionary = u.status.get("bond", {})
	if b.get("id", "") != id or not has_mutation(u, id):
		return null
	var p := s.get_unit(int(b.get("partner", -1)))
	return p if p != null and p.is_alive() and is_soldier(p) else null


static func cheb(a: Vector2i, b: Vector2i) -> int:
	return maxi(absi(a.x - b.x), absi(a.y - b.y))


## Once-per-fight / once-per-key latch: returns true the first time for a given `key` value.
static func _once(u: Unit, key: String, value: Variant = true) -> bool:
	if u.status.get(key) == value:
		return false
	u.status[key] = value
	return true


# ---------------------------------------------------------------- ammo

## Rounds perks and mutations add to the magazine (Ammo.mag_size).
static func mag_bonus(u: Unit) -> int:
	var n := 0
	if has_perk(u, "belt_fed"):
		n += Ammo.BELT_FED
	return n


## Shell Game: Reload costs no action.
static func free_reload(u: Unit) -> bool:
	return has_perk(u, "shell_game")


static func after_reload(s: GameState, u: Unit, _had: int) -> void:
	if has_perk(u, "fresh_mag"):
		u.status["k_fresh_turn"] = s.turn
		u.status["k_fresh_shot"] = true
		for o in GearLinks._nearest_visible(s, u, 1, 99):
			GearFx._mark(s, o, 2, u)
			s.emit({"type": "perk", "unit": u.id, "perk": "fresh_mag", "target": o.id})
	pass


# ---------------------------------------------------------------- stats

## Re-applies stat deltas that depend on awake mutations and short buffs. Called when a soldier
## spawns, whenever Infection changes tier, at every phase start and after buffs are applied.
static func refresh_stats(s: GameState, u: Unit) -> void:
	var want := {"mobility": 0, "aim": 0}
	if is_soldier(u):
		if awake(u, "chitin_plates"):
			want.mobility -= 1
	if s != null and u.status.has("k_pinned") and Combat.has_status(s, u, "k_pinned"):
		want.mobility -= 2
	Grafts.stat_mods(s, u, want)
	var old: Dictionary = u.status.get("kit_mods", {})
	for stat in want:
		var delta: int = want[stat] - int(old.get(stat, 0))
		u.set(stat, int(u.get(stat)) + delta)
	if want.values().all(func(v): return v == 0):
		u.status.erase("kit_mods")
	else:
		u.status["kit_mods"] = want


# ---------------------------------------------------------------- phases

static func on_team_phase_start(s: GameState) -> void:
	Zones.on_phase_start(s, Types.Team.ENEMY)
	Signatures.on_team_phase_start(s)
	_bleed_tick(s, Types.Team.PLAYER)
	for u in s.living(Types.Team.PLAYER):
		if not is_soldier(u):
			continue
		if s.turn == 1 and has_passive(u, "willing_host") and u.infection < WILLING_HOST_FLOOR:
			u.infection = WILLING_HOST_FLOOR
			Infection.sync_passives(u)
			s.emit({"type": "infection", "unit": u.id, "value": u.infection, "tier": Infection.tier(u.infection)})
		if int(u.status.get("k_symb_bank", 0)) > 0:
			u.actions_left += int(u.status.k_symb_bank)
			u.status.erase("k_symb_bank")
		if u.status.get("k_lose_action") == s.turn:
			u.actions_left = maxi(0, u.actions_left - 1)
		if u.status.get("k_surge_penalty") == s.turn:
			u.actions_left = mini(u.actions_left, 1)
		if has_perk(u, "decon_protocol") and not u.ai_controlled:
			for a in s.living(Types.Team.PLAYER):
				if a != u and is_soldier(a) and cheb(a.pos, u.pos) == 1 and a.infection > 0:
					Infection.add(s, a, -medic_cure(a, 5))
		if has_passive(u, "containment") and not u.ai_controlled:
			for a in s.living(Types.Team.PLAYER):
				if a != u and is_soldier(a) and cheb(a.pos, u.pos) == 1 and a.infection > 0:
					Infection.add(s, a, -medic_cure(a, 5))
		if awake(u, "clotting_blood") and u.hp * 2 <= u.max_hp:
			_shield_once(s, u, "k_clot_shield", "clotting_blood")
		if awake(u, "regenerator"):
			if not u.status.get("k_medshield", false):
				u.status["k_medshield"] = true
				s.emit({"type": "mutation", "unit": u.id, "mutation": "regenerator"})
			Infection.add(s, u, 2)
		Grafts.on_team_phase_start(s, u)
		_ride_the_wave_tick(s, u)
	for u in s.units:
		refresh_stats(s, u)


## Start of the enemy phase = the end of the squad's turn.
static func on_enemy_phase_start(s: GameState) -> void:
	Zones.on_phase_start(s, Types.Team.PLAYER)
	_bleed_tick(s, Types.Team.ENEMY)
	for u in s.living(Types.Team.PLAYER):
		if not is_soldier(u):
			continue
		if has_perk(u, "spore_veil") and Infection.tier(u.infection) >= Infection.Tier.EXPOSED:
			for o in s.living():
				if u.is_enemy_of(o) and cheb(o.pos, u.pos) == 1:
					s.emit({"type": "perk", "unit": u.id, "perk": "spore_veil", "target": o.id})
					o.status["suppressed"] = Combat.suppress_until(s, u)
					Rules.deal_damage(s, o, SPORE_VEIL_DAMAGE, u)
		if awake(u, "barbed_hide"):
			for a in s.living(Types.Team.PLAYER):
				if a != u and is_soldier(a) and cheb(a.pos, u.pos) == 1:
					Infection.add(s, a, 2)
		var twin := bond_partner(s, u, "twin_sight")
		if twin != null and u.id < twin.id and u.pos.distance_to(twin.pos) > 6.0:
			u.status["k_lose_action"] = s.turn + 1
			twin.status["k_lose_action"] = s.turn + 1
		if awake(u, "patient_zero") and not u.ai_controlled and s.phase != Types.Phase.ENDED:
			if Infection.roll_lapse(s, u):
				u.actions_left = Types.ACTIONS_PER_TURN
				EnemyAI.take_turn(s, u)
				u.actions_left = 0
	for u in s.units:
		refresh_stats(s, u)


## Infection relief: what the old passive heals became. Nothing in the game restores HP over and
## over any more; Stim, medkits, the field hospital and event rests are the only ways back.
static func _cleanse(s: GameState, u: Unit, amount: int) -> void:
	if amount > 0 and u.infection > 0:
		Infection.add(s, u, -medic_cure(u, amount))


## A one-hit shield (the medkit's overflow shield), granted once per `key` per fight.
static func _shield_once(s: GameState, u: Unit, key: String, why: String) -> void:
	if not u.status.get("k_medshield", false) and _once(u, key):
		u.status["k_medshield"] = true
		s.emit({"type": "mutation", "unit": u.id, "mutation": why})


static func _heal(s: GameState, u: Unit, amount: int, why: String) -> void:
	var healed := mini(amount, u.max_hp - u.hp)
	if healed <= 0:
		return
	u.hp += healed
	s.emit({"type": "heal", "unit": u.id, "amount": healed, "hp": u.hp, "source": why})


static func _ride_the_wave_tick(s: GameState, u: Unit) -> void:
	if not u.status.has("k_riding"):
		return
	if u.infection < Infection.MAX:
		u.status.erase("k_riding")
		return
	var left: int = int(u.status.k_riding) - 1
	if left > 0:
		u.status["k_riding"] = left
	else:
		u.status.erase("k_riding")
		Infection.force_turn(s, u)


# ---------------------------------------------------------------- actions

## Extra restrictions on top of each module's own validation. "" = allowed.
static func validate(s: GameState, u: Unit, action: Dictionary) -> String:
	var type: String = action.get("type", "")
	if u.status.get("k_move_only") == s.turn and type != Types.MOVE:
		return "Kick In: only a move is left"
	if u.status.get("k_shoot_only") == s.turn and type != Types.SHOOT and type != Types.RELOAD:
		return "Run and Gun: only a shot is left"
	if type == Types.HUNKER:
		if awake(u, "chitin_plates"):
			return "Chitin Plates: can't hunker down"
		if u.status.get("k_lure_turn") == s.turn:
			return "Lure Scent: can't hunker down this turn"
	return ""


static func before_action(s: GameState, u: Unit, action: Dictionary) -> void:
	u.status["k_first_action"] = s.phase == Types.Phase.TEAM and u.actions_left >= Types.ACTIONS_PER_TURN
	if is_soldier(u) and (action.get("type") in [Types.SHOOT, Types.ABILITY] or action.has("target") or action.has("cell")):
		u.status["k_attacked"] = true


static func after_action(s: GameState, u: Unit, action: Dictionary) -> void:
	u.status.erase("k_first_action")
	if action.get("type") == Types.MOVE and u.is_alive() and is_soldier(u):
		var moves: int = int(u.status.get("k_moves", 0)) if u.status.get("k_moves_turn") == s.turn else 0
		u.status["k_moves"] = moves + 1
		u.status["k_moves_turn"] = s.turn
		if u.actions_left == 0 and moves + 1 >= 2 and has_perk(u, "run_and_gun") \
				and not Combat.visible_targets(s, u).is_empty() and _once(u, "k_run_and_gun"):
			u.actions_left = 1
			u.status["k_shoot_only"] = s.turn
	if action.get("type") == Types.SHOOT:
		u.status.erase("k_shoot_only")
		if u.status.get("k_free_shot", false) and u.is_alive():
			u.status.erase("k_free_shot")
			u.actions_left += 1
			s.emit({"type": "perk", "unit": u.id, "perk": "battle_hardened"})
	if action.get("type") == Types.OVERWATCH and u.is_alive() and has_perk(u, "walking_fire"):
		Ammo.free_reload(s, u, "walking_fire")


## Tiles moved this turn (for Steady Aim / Relocate).
static func tiles_moved(s: GameState, u: Unit) -> int:
	return int(u.status.get("k_moved_tiles", 0)) if u.status.get("k_moved_turn") == s.turn else 0


## Called by Rules._do_move for each cell entered (counts tiles for Steady Aim / Relocate).
static func on_step(s: GameState, u: Unit, _c: Vector2i) -> void:
	if is_soldier(u):
		if u.status.get("k_moved_turn") != s.turn:
			u.status["k_moved_turn"] = s.turn
			u.status["k_moved_tiles"] = 0
		u.status["k_moved_tiles"] = int(u.status.k_moved_tiles) + 1


# ---------------------------------------------------------------- odds and damage

## Cover after perks: a Warden's Bulwark covers the ally right behind it (Tower Shield: full
## cover); Expose lowers a Marked enemy's cover by one step for the squad.
static func cover_against(s: GameState, attacker: Unit, target: Unit, cover: int, from: Vector2i = attacker.pos) -> int:
	if has_perk(attacker, "high_perch") and s.grid.level(from) > s.grid.level(target.pos):
		return Types.Cover.NONE
	cover = maxi(cover, bulwark_cover(s, target, from))
	if cover == Types.Cover.NONE or attacker.team != Types.Team.PLAYER or not Combat.has_status(s, target, "tagged"):
		return cover
	for u in s.living(Types.Team.PLAYER):
		if has_perk(u, "expose"):
			return cover - 1
	return cover


## Cover a soldier at `target` gets from an adjacent Warden standing between it and `from`
## (one step toward the attacker on x or y, like a cover tile).
static func bulwark_cover(s: GameState, target: Unit, from: Vector2i) -> int:
	if not is_soldier(target):
		return Types.Cover.NONE
	var best: int = Types.Cover.NONE
	for d in [Vector2i(signi(from.x - target.pos.x), 0), Vector2i(0, signi(from.y - target.pos.y))]:
		if d == Vector2i.ZERO:
			continue
		var w := s.unit_at(target.pos + d)
		if w != null and w != target and w.is_alive() and has_passive(w, "bulwark") and not w.ai_controlled:
			best = maxi(best, Types.Cover.FULL if has_perk(w, "tower_shield") else Types.Cover.HALF)
	return best


## Adds perk/passive/mutation terms to a hit-chance breakdown. Returns extra crit chance.
static func modify_odds(s: GameState, attacker: Unit, target: Unit, from: Vector2i, reaction: bool, breakdown: Array) -> int:
	var crit := 0
	# Defender side.
	if is_soldier(target):
		if target.status.has("k_triage") and Combat.has_status(s, target, "k_triage") and from.distance_to(target.pos) > TRIAGE_REACH:
			breakdown.append(["Triage Cover", -100])
		if target.status.has("k_wall") and Combat.has_status(s, target, "k_wall"):
			breakdown.append(["Last Wall", -LAST_WALL_DEFENSE])
		if target.status.has("k_provoke") and Combat.has_status(s, target, "k_provoke"):
			breakdown.append(["Provoke", -Signatures.PROVOKE_DEFENSE])
		if reaction and has_passive(target, "bulwark"):
			breakdown.append(["Shield up", -SHIELD_UP])
	# Attacker side.
	var field_penalty := Signatures.field_aim_penalty(s, attacker)
	if field_penalty > 0:
		breakdown.append(["Quarantine Field", -field_penalty])
	if is_soldier(attacker):
		if has_passive(attacker, "steady_aim"):
			var moved := tiles_moved(s, attacker) if from == attacker.pos else 99
			if moved == 0 or (has_perk(attacker, "relocate") and moved <= 2):
				breakdown.append(["Steady Aim", STEADY_AIM])
		if has_perk(attacker, "fresh_mag") and attacker.status.get("k_fresh_shot", false):
			breakdown.append(["Fresh Mag", 100])
		if reaction:
			for a in s.living(Types.Team.PLAYER):
				if a != attacker and a.status.get("k_lure_until", -1) > Combat.phase_index(s) and a.pos.distance_to(target.pos) <= LURE_RADIUS:
					breakdown.append(["Lure Scent", LURE_AIM])
					break
		if has_perk(attacker, "deadeye") and Combat.has_status(s, target, "tagged") \
				and Combat.cover_against(s.grid, target.pos, from) == Types.Cover.NONE:
			crit += DEADEYE_CRIT
	return crit


## Damage of a shot that connected, before Rules.deal_damage.
static func shot_damage(s: GameState, u: Unit, t: Unit, dmg: int) -> int:
	if dmg <= 0:
		return dmg
	u.status["k_shot_dmg"] = dmg
	return dmg


## Called by Combat.fire after the shot resolved.
static func after_shot(s: GameState, u: Unit, t: Unit, odds: Dictionary, hit: bool) -> void:
	if is_soldier(u) and odds.get("flanked", false) and u.is_enemy_of(t):
		u.status["k_flanked_turn"] = s.turn
	u.status.erase("k_fresh_shot")
	_bones_surface(u)
	if hit and is_soldier(u) and u.is_enemy_of(t):
		Grafts.after_shot(s, u, t)
	if hit and t.is_alive() and is_soldier(u) and u.is_enemy_of(t):
		_perk_hits(s, u, t, odds)
	if hit and t.is_alive() and has_perk(t, "return_fire") and s.phase == Types.Phase.ENEMY and u.is_alive() \
			and t.is_enemy_of(u) and not t.ai_controlled and Combat.can_see(s, t.pos, u.pos) \
			and _once(t, "k_return_fire", Combat.phase_index(s)):
		Combat.fire(s, t, u, false)


## Perks that fire off a landed shot: Juggernaut, Executioner, Contagion, Fuel Line.
static func _perk_hits(s: GameState, u: Unit, t: Unit, odds: Dictionary) -> void:
	var dmg := int(u.status.get("k_shot_dmg", 0))
	if has_perk(u, "juggernaut") and odds.get("flanked", false) and not EnemyRoster.is_boss(t) and _once(u, "k_juggernaut", s.turn):
		t.status["k_skip_turn"] = true
		t.actions_left = 0
		s.emit({"type": "stunned", "unit": t.id, "by": u.id})
	if has_perk(u, "fuel_line") and int(t.status.get("burning", 0)) > 0:
		t.status["burning"] = int(t.status.burning) + FUEL_LINE_TURNS
		s.emit({"type": "perk", "unit": u.id, "perk": "fuel_line", "target": t.id})
	if has_perk(u, "contagion") and dmg > 1 and EnemyRoster.infects(t) and not u.status.get("k_contagion", false):
		u.status["k_contagion"] = true
		for o in s.living():
			if o != t and u.is_enemy_of(o) and EnemyRoster.infects(o) and cheb(o.pos, t.pos) <= CONTAGION_RADIUS:
				s.emit({"type": "perk", "unit": u.id, "perk": "contagion", "target": o.id})
				Rules.deal_damage(s, o, maxi(1, dmg / 2), u)
		u.status.erase("k_contagion")
	if has_perk(u, "executioner") and t.is_alive() and Combat.has_status(s, t, "tagged") and not EnemyRoster.is_boss(t) \
			and t.hp * 2 <= t.max_hp:
		s.emit({"type": "perk", "unit": u.id, "perk": "executioner", "target": t.id})
		Rules.deal_damage(s, t, t.hp, u)


## Every damage instance passes through here first (Rules.deal_damage). Returns the final amount.
static func modify_incoming(s: GameState, target: Unit, amount: int, source: Unit) -> int:
	if amount <= 0:
		return amount
	if source != null and target.status.get("k_flies", false):
		amount += 1
	if source != null and target.status.has("k_provoke") and Combat.has_status(s, target, "k_provoke"):
		amount = maxi(1, amount - 1)
	if awake(target, "hollow_bones"):
		amount += 1
	amount = Grafts.cap_hit(s, target, amount, source)
	if target.status.get("k_medshield", false):
		target.status.erase("k_medshield")
		amount = 1
	if awake(target, "chitin_plates") and amount >= 2 and target.status.get("k_chitin_turn", -1) != s.turn:
		target.status["k_chitin_turn"] = s.turn
		var stopped := amount - 1
		amount = 1
		s.emit({"type": "perk", "unit": target.id, "perk": "chitin_plates", "target": source.id if source != null else -1})
		if source != null and source.is_alive() and not source.status.get("k_chitin_busy", false):
			source.status["k_chitin_busy"] = true
			Rules.deal_damage(s, source, stopped, target)
			source.status.erase("k_chitin_busy")
	var partner := bond_partner(s, target, "shared_blood")
	if partner != null and amount >= 2 and not target.status.get("k_splitting", false):
		var half := amount / 2
		amount -= half
		partner.status["k_splitting"] = true
		Rules.cause = "Shared blood"
		Rules.deal_damage(s, partner, half, null)
		Rules.cause = ""
		partner.status.erase("k_splitting")
	if amount >= target.hp and is_soldier(target):
		if target.hp > 1 and GearFx.has(target, "ks_aegis"):
			return amount   # Aegis holds the line instead, so Last Stand and the like aren't spent
		if has_perk(target, "last_stand") and _once(target, "k_last_stand"):
			s.emit({"type": "perk", "unit": target.id, "perk": "last_stand"})
			return target.hp - 1
		if has_perk(target, "last_wall") and _once(target, "k_last_wall"):
			s.emit({"type": "perk", "unit": target.id, "perk": "last_wall"})
			for ally in s.living(Types.Team.PLAYER):
				if ally != target and cheb(ally.pos, target.pos) == 1:
					ally.status["k_wall"] = Combat.phase_index(s) + (2 if s.phase == Types.Phase.TEAM else 1)
			return target.hp - 1
		if awake(target, "second_heart") and _once(target, "k_second_heart"):
			target.status["k_second_heart_pending"] = true
			s.emit({"type": "mutation", "unit": target.id, "mutation": "second_heart"})
			return target.hp - 1
	return amount


static func after_damage(s: GameState, target: Unit, amount: int, source: Unit) -> void:
	if amount > 0 and source != null and is_soldier(target) and source.is_enemy_of(target):
		target.status["hits_taken"] = int(target.status.get("hits_taken", 0)) + 1   # Warden unlock
	if amount > 0 and source != null and target.is_alive() and is_soldier(target) and source.is_enemy_of(target):
		if has_perk(target, "battle_hardened") and target.hp * 2 < target.max_hp and int(target.status.get("k_bh_turn", -1)) != s.turn:
			target.status["k_bh_turn"] = s.turn
			target.status["k_free_shot"] = true
		if has_perk(target, "unbreakable"):
			var stacks := int(target.status.get("k_unbreakable", 0)) + 1
			if stacks >= UNBREAKABLE_STACKS:
				stacks = 0
				s.emit({"type": "perk", "unit": target.id, "perk": "unbreakable"})
				for o in s.living():
					if o != target and target.is_enemy_of(o) and cheb(o.pos, target.pos) == 1:
						Rules.deal_damage(s, o, UNBREAKABLE_DAMAGE, target)
						if o.is_alive():
							o.status["k_skip_turn"] = true
							o.actions_left = 0
							s.emit({"type": "stunned", "unit": o.id, "by": target.id})
			target.status["k_unbreakable"] = stacks
	if target.status.get("k_second_heart_pending", false):
		target.status.erase("k_second_heart_pending")
		Infection.add(s, target, 15)
	if amount > 0 and source != null and target.is_alive() and awake(target, "bloom") and source.is_enemy_of(target):
		var near: Array[Unit] = []
		for o in s.living():
			if o != target and cheb(o.pos, target.pos) == 1:
				near.append(o)
		s.emit({"type": "mutation", "unit": target.id, "mutation": "bloom", "units": near.map(func(x: Unit) -> int: return x.id)})
		for o in near:
			if o.is_enemy_of(target):
				Rules.cause = "Bloom"
				Rules.deal_damage(s, o, 2, target)
				Rules.cause = ""
			elif is_soldier(o):
				Infection.add(s, o, 5)


## Combat's claw resolved against `target` (hit or not). Riposte: a Reaper strikes back once
## per enemy phase.
static func after_claw(s: GameState, attacker: Unit, target: Unit) -> void:
	if has_perk(target, "riposte") and target.is_alive() and attacker.is_alive() and not target.ai_controlled \
			and target.is_enemy_of(attacker) and s.grid.melee_reach(target.pos, attacker.pos) \
			and s.phase == Types.Phase.ENEMY and _once(target, "k_riposte", Combat.phase_index(s)):
		ClassAbilities.strike(s, target, attacker, "riposte")


## Bleed Out: a bleeding unit of `team` takes 1 damage at the start of its side's phase.
static func _bleed_tick(s: GameState, team: int) -> void:
	for u in s.living(team):
		var left := int(u.status.get("k_bleed", 0))
		if left <= 0:
			continue
		if left > 1:
			u.status["k_bleed"] = left - 1
		else:
			u.status.erase("k_bleed")
		s.emit({"type": "bleed", "unit": u.id, "damage": 1})
		Rules.cause = "Bleed"
		Rules.deal_damage(s, u, 1, s.get_unit(int(u.status.get("k_bleed_by", -1))))
		Rules.cause = ""
		if s.phase == Types.Phase.ENDED:
			return


## A melee hit landed on `target` (claw). Brawler and Barbed Hide bite back.
static func after_melee(s: GameState, attacker: Unit, target: Unit, dmg: int) -> void:
	if dmg <= 0 or not attacker.is_alive():
		return
	Grafts.after_melee(s, attacker, target)
	var back := 0
	if has_perk(target, "brawler"):
		back += 2
	if awake(target, "barbed_hide"):
		back += 2
	if back > 0:
		Rules.cause = "Barbed hide" if awake(target, "barbed_hide") else "Brawler"
		Rules.deal_damage(s, attacker, back, target)
		Rules.cause = ""


## Hold the Line: a soldier next to a hunkered Hold the Line holder counts as hunkered too.
static func hunker_shared(s: GameState, target: Unit) -> bool:
	if not is_soldier(target):
		return false
	for w in s.living(Types.Team.PLAYER):
		if w != target and has_perk(w, "hold_the_line") and cheb(w.pos, target.pos) == 1 and Combat.is_hunkered(s, w):
			return true
	return false


## Symbiote: each Infection tier the soldier reaches for the first time grants a free action.
static func on_tier(s: GameState, u: Unit, before: int, after: int) -> void:
	if after <= before or not has_perk(u, "symbiote") or after <= int(u.status.get("k_symb_max", 0)) or s.turn == 0:
		return
	u.status["k_symb_max"] = after
	s.emit({"type": "perk", "unit": u.id, "perk": "symbiote"})
	if s.phase == Types.Phase.TEAM:
		u.actions_left += 1
	else:
		u.status["k_symb_bank"] = int(u.status.get("k_symb_bank", 0)) + 1


static func on_death(s: GameState, dead: Unit, source: Unit) -> void:
	if int(dead.status.get("burning", 0)) > 0:
		for p in s.living(Types.Team.PLAYER):
			if has_perk(p, "flashover") and p.is_enemy_of(dead):
				s.emit({"type": "perk", "unit": p.id, "perk": "flashover", "target": dead.id})
				for o in s.living():
					if p.is_enemy_of(o) and cheb(o.pos, dead.pos) <= 1:
						Rules.deal_damage(s, o, FLASHOVER_DAMAGE, p)
	if dead.status.get("k_flies", false):
		var best: Unit = null
		for u in s.living(Types.Team.PLAYER):
			if is_soldier(u) and (best == null or u.pos.distance_to(dead.pos) < best.pos.distance_to(dead.pos)):
				best = u
		if best != null:
			Infection.add(s, best, 5)
	if awake(dead, "martyr_strain"):
		martyr(s, dead)
	if source == null or not source.is_alive() or not dead.is_enemy_of(source):
		return
	if is_soldier(source) and cheb(source.pos, dead.pos) == 1:
		source.status["close_kills"] = int(source.status.get("close_kills", 0)) + 1   # Reaper unlock
	if has_perk(source, "feed"):
		_cleanse(s, source, 10)
		if EnemyRoster.infects(dead):
			_cleanse(s, source, 10)
	if has_perk(source, "open_veins") and Infection.tier(source.infection) >= Infection.Tier.EXPOSED:
		for o in s.living():
			if source.is_enemy_of(o) and cheb(o.pos, dead.pos) <= VEINS_RADIUS:
				GearLinks._tag(s, o, 2)
				s.emit({"type": "perk", "unit": source.id, "perk": "open_veins", "target": o.id})
	if has_perk(source, "high_perch") and s.grid.level(source.pos) > s.grid.level(dead.pos):
		for o in s.living():
			if source.is_enemy_of(o) and cheb(o.pos, dead.pos) <= PERCH_FLARE_RADIUS:
				GearLinks._tag(s, o, 2)
				s.emit({"type": "perk", "unit": source.id, "perk": "high_perch", "target": o.id})
	if has_perk(source, "adrenaline") and source.pos.distance_to(dead.pos) <= Combat.CLOSE_RANGE \
			and _once(source, "k_adrenaline", s.turn):
		_cleanse(s, source, 10)
	if has_perk(source, "double_tap") and source.status.get("k_first_action", false) and _once(source, "k_double_tap", s.turn):
		source.actions_left += 1
		source.status.erase("k_shoot_only")
		s.emit({"type": "perk", "unit": source.id, "perk": "double_tap"})


## Infection._turn calls this after a soldier Turns.
static func on_turned(s: GameState, u: Unit) -> void:
	if has_mutation(u, "martyr_strain") and Infection.tier(u.infection) >= MutationData.awake_at("martyr_strain"):
		martyr(s, u)


static func martyr(s: GameState, u: Unit) -> void:
	if not _once(u, "k_martyred"):
		return
	s.emit({"type": "mutation", "unit": u.id, "mutation": "martyr_strain"})
	for a in s.living(Types.Team.PLAYER):
		if a != u and is_soldier(a):
			Infection.add(s, a, -20)


# ---------------------------------------------------------------- abilities

static func ability_range(u: Unit, id: String, base: int) -> int:
	match id:
		"stim":
			return 3 if has_perk(u, "long_reach") else base
		"breach":
			return 3 if has_perk(u, "long_fuse") else base
	return base


## Action cost (-1 = ends turn) after perks.
static func ability_cost(u: Unit, id: String, cost: int) -> int:
	if id == "suppress" and has_perk(u, "lockdown"):
		return 1
	if id == "stim" and u.status.get("k_steady_free", false):
		return 0
	return cost


static func ability_cooldown(u: Unit, id: String, cd: int) -> int:
	cd = maxi(0, cd - _rig_mk2(u, id))
	match id:
		"stim":
			return cd
		"tag":
			return 1 if has_perk(u, "hunters_mark") else cd
		"incinerate":
			return 1 if has_perk(u, "backdraft") else cd
	return cd


## 1 when the ability comes from a rig or signature item (or the Trench maul's Bash) worn at Mk II.
static func _rig_mk2(u: Unit, id: String) -> int:
	if id == "bash":
		return 1 if GearFx.mk(u, "trench_maul") >= 2 else 0
	for prefix in ["rig_", "sig_"]:
		if GearFx.mk(u, prefix + id) >= 2:
			return 1
	return 0


## HP a Medic heal restores on `t` (Clotting Blood halves, Regenerator blocks).
static func medic_heal(t: Unit, amount: int) -> int:
	if awake(t, "regenerator"):
		return 0
	if awake(t, "clotting_blood"):
		return amount / 2
	return amount


## Infection a Medic purge removes from `t` (Hive Hush halves).
static func medic_cure(t: Unit, amount: int) -> int:
	return amount / 2 if awake(t, "hive_hush") else amount


static func after_stim(s: GameState, u: Unit, t: Unit, removed: int) -> void:
	if has_perk(u, "transfusion") and removed >= 5:
		for o in GearLinks._nearest_visible(s, u, 1, 99):
			s.emit({"type": "perk", "unit": u.id, "perk": "transfusion", "target": o.id, "damage": removed / 5})
			Rules.deal_damage(s, o, removed / 5, u)
	if has_perk(u, "triage_cover"):
		t.status["k_triage"] = Combat.phase_index(s) + (2 if s.phase == Types.Phase.TEAM else 1)
	if has_perk(u, "overdrive"):
		t.actions_left += 1
		Infection.add(s, t, 10)
	if has_perk(u, "field_surgeon"):
		for k in ["burning", "suppressed", "k_skip_turn"]:
			t.status.erase(k)
		if Ammo.tracked(t) and Ammo.rounds(t) < Ammo.mag_size(t):
			Ammo.free_reload(s, t, "field_surgeon")
		s.emit({"type": "perk", "unit": u.id, "perk": "field_surgeon", "target": t.id})
	if has_perk(u, "steady_hands"):
		if u.status.get("k_steady_free", false):
			u.status.erase("k_steady_free")
		else:
			u.status["k_steady_free"] = true
			s.emit({"type": "perk", "unit": u.id, "perk": "steady_hands"})


## Called at the end of Combat._apply_ability for the built abilities.
static func after_ability(s: GameState, u: Unit, id: String, t: Unit) -> void:
	match id:
		"suppress":
			if has_perk(u, "pinned_down") and t != null:
				t.status["k_pinned"] = t.status.get("suppressed", 0)
				refresh_stats(s, t)
			if has_perk(u, "suppressive_volley") and t != null and t.is_alive():
				Rules.deal_damage(s, t, 1, u)
		"tag":
			if has_perk(u, "hunters_mark") and t != null and t.status.has("tagged") and int(t.status.tagged) < GearFx.WARRANT_FOREVER:
				t.status["tagged"] = int(t.status.tagged) + 2
		"breach":
			if t != null and has_perk(u, "frag_charge"):
				for o in s.living():
					if o != t and o != u and cheb(o.pos, t.pos) == 1:
						Rules.deal_damage(s, o, 5, u)
			if t != null and t.is_alive() and has_perk(u, "shrapnel"):
				t.status["suppressed"] = Combat.suppress_until(s, u)
				t.overwatch = false
			if has_perk(u, "kick_in") and u.is_alive():
				u.actions_left = 1
				u.status["k_move_only"] = s.turn


# ---------------------------------------------------------------- overwatch

## Whether watcher `w` may react to `mover` (Kill Zone never shoots the same mover twice).
static func can_react(w: Unit, mover: Unit) -> bool:
	return w.status.get("k_kz_last", -1) != mover.id


## Twin Sight: `w`'s overwatch also triggers on cells its partner can see.
static func shared_sight(s: GameState, w: Unit, cell: Vector2i) -> bool:
	var p := bond_partner(s, w, "twin_sight")
	return p != null and Vision.unit_sees_cell(s, p, cell)


## Called before a reaction shot clears overwatch. True keeps it up (Kill Zone's second shot, and
## every shot of the Field of Fire keystone).
static func keep_overwatch(s: GameState, w: Unit, mover: Unit) -> bool:
	if Signatures.keeps_overwatch(s, w):
		w.status["k_kz_last"] = mover.id   # Lockdown: one shot per mover, the pin lands in Signatures.after_reaction
		return true
	if GearFx.has(w, "ks_field_of_fire"):
		w.status["k_kz_last"] = mover.id   # Field of Fire: one shot per mover, never the same one twice running
		s.emit({"type": "gear", "unit": w.id, "item": "field_of_fire", "target": mover.id})
		return true
	if has_perk(w, "long_watch") and _once(w, "k_long_watch", Combat.phase_index(s)):
		s.emit({"type": "perk", "unit": w.id, "perk": "long_watch"})
		return true
	if not has_perk(w, "kill_zone"):
		return false
	w.status["k_kz_last"] = mover.id
	return _once(w, "k_kill_zone", int(w.status.get("ow_until", Combat.phase_index(s))))


# ---------------------------------------------------------------- infection

## Adjusts an Infection change before it lands (Infection.add). May redirect it (Host Body).
static func infection_change(s: GameState, u: Unit, amount: int) -> int:
	if amount <= 0 or not is_soldier(u) or s.turn == 0:
		return amount   # before turn 1 the run is just restoring carried Infection
	if u.status.has("k_decon") and Combat.has_status(s, u, "k_decon"):
		return 0
	if Signatures.field_blocks_infection(s, u):
		return 0
	for v in s.living(Types.Team.PLAYER):
		if v != u and awake(v, "host_body") and not v.ai_controlled and cheb(v.pos, u.pos) <= 2 \
				and _once(v, "k_host_body", s.turn):
			s.emit({"type": "mutation", "unit": v.id, "mutation": "host_body", "target": u.id})
			Infection.add(s, v, amount)
			return 0
	if has_passive(u, "sealed_suit"):
		amount = maxi(1, amount / 2)
	if u.status.get("inoculated", false):
		amount = maxi(1, amount / 2)
	return Grafts.infection_gain(s, u, amount)


## Called when a soldier would Turn. Returns true if something stopped it.
static func prevent_turn(s: GameState, u: Unit) -> bool:
	if u.status.has("k_riding"):
		return true
	if has_perk(u, "brink") and _once(u, "k_brink"):
		u.infection = Infection.CRITICAL_AT - 1
		s.emit({"type": "perk", "unit": u.id, "perk": "brink"})
		s.emit({"type": "infection", "unit": u.id, "value": u.infection, "tier": Infection.tier(u.infection)})
		Rules.cause = "Brink"
		Rules.deal_damage(s, u, 3, null)
		Rules.cause = ""
		return true
	if awake(u, "ride_the_wave") and _once(u, "k_rode"):
		u.status["k_riding"] = 2
		s.emit({"type": "mutation", "unit": u.id, "mutation": "ride_the_wave"})
		return true
	return false


static func lapse_chance(u: Unit, chance: float) -> float:
	if has_perk(u, "iron_will"):
		chance *= 0.5
	if u.status.get("k_hollow_voice", false):
		chance *= 2.0
	return minf(chance, 1.0)


static func on_lapse(s: GameState, u: Unit) -> void:
	var p := bond_partner(s, u, "shared_blood")
	if p != null and not Infection.is_lapsed(p) and not u.status.get("k_chain_lapse", false):
		p.status["k_chain_lapse"] = true
		Infection.roll_lapse(s, p)
		p.status.erase("k_chain_lapse")
	var linked := s.get_unit(int(u.status.get("k_hive_link_to", -1)))
	if linked != null and linked.is_alive():
		linked.actions_left = maxi(0, linked.actions_left - 1)


## Can `lapsed` be talked down at all (Martyr Strain says no).
static func can_talk_down(lapsed: Unit) -> bool:
	return not awake(lapsed, "martyr_strain")


# ---------------------------------------------------------------- enemy AI

## Hollow Voice: a seized Infected sits out its next turn (consumes the flag).
static func skips_turn(u: Unit) -> bool:
	if not u.status.get("k_skip_turn", false):
		return false
	u.status.erase("k_skip_turn")
	return true


## False if `watcher` (a dormant Infected) cannot spot `h` at this distance (Hive Hush).
static func can_be_spotted(_s: GameState, watcher: Unit, h: Unit) -> bool:
	return not (awake(h, "hive_hush") and watcher.pos.distance_to(h.pos) > 4.0 and not h.status.get("k_attacked", false))


## Extra AI target score: Lure Scent makes the lured soldier the Infected's favourite.
static func target_bias(s: GameState, _u: Unit, t: Unit) -> float:
	var bias := 20.0 if t.status.get("k_lure_until", -1) > Combat.phase_index(s) else 0.0
	return bias + (Signatures.PROVOKE_BIAS if Signatures.provoking(s, t) else 0.0)


## Hollow Bones: a move of BONES_FAR tiles or more leaves the soldier unseen until they shoot.
static func on_move(_s: GameState, u: Unit, steps: int) -> void:
	if awake(u, "hollow_bones") and steps >= BONES_FAR and not u.status.get("hidden", false):
		u.status["hidden"] = true
		u.status["k_bones_hidden"] = true


static func _bones_surface(u: Unit) -> void:
	if u.status.get("k_bones_hidden", false):
		u.status.erase("k_bones_hidden")
		u.status.erase("hidden")

class_name Kit
extends RefCounted
## In-mission effects of class passives, perks and mutation passives. OWNER: progression workstream.
## Rules, Combat, Infection and EnemyAI call these hooks at one line each; everything that
## changes state still happens inside Rules.apply / the phase functions, so it replicates.
##
## Unit status keys (stamped by Progression.apply_record, see docs/ARCHITECTURE.md):
##   "perks": Array[String]        kit rules their overclocked gear switches on (Overclock.perks_of)
##   "mutations": {slot: id}       grafted mutations ("exposed", "mutating", "critical", "strain")
##   "rank": int, "uid": String    run rank and the run's soldier id
##   "bond": {"id", "partner"}     Bonded mutation and partner unit id (resolved at mission start)
##   "inoculated": bool            half Infection gain this fight (after a Serum cure)
##   "kit_mods": {stat: n}         stat deltas currently applied by refresh_stats
## Per-fight / per-turn bookkeeping keys are prefixed "k_" and are owned by this file.

const LURE_AIM := 15
const LURE_RADIUS := 6.0
const BONES_FAR := 5
const WILLING_HOST_FLOOR := 25
const CONTAGION_RADIUS := 2
const FLASHOVER_DAMAGE := 6
const VEINS_RADIUS := 2


# ---------------------------------------------------------------- queries

static func is_soldier(u: Unit) -> bool:
	return u != null and u.team == Types.Team.PLAYER and not u.status.get("turned", false)


static func has_perk(u: Unit, id: String) -> bool:
	return is_soldier(u) and (u.status.get("perks", []) as Array).has(id)


static func has_passive(u: Unit, id: String) -> bool:
	return is_soldier(u) and Passives.of(u.kind).get("id", "") == id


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
		if u.status.get("k_lose_action") == s.turn:
			u.actions_left = maxi(0, u.actions_left - 1)
		if u.status.get("k_surge_penalty") == s.turn:
			u.actions_left = mini(u.actions_left, 1)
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
		return "Kick in: only a move is left"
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


static func after_action(_s: GameState, u: Unit, _action: Dictionary) -> void:
	u.status.erase("k_first_action")



# ---------------------------------------------------------------- odds and damage

## Adds mutation and ability terms to a hit-chance breakdown.
static func modify_odds(s: GameState, attacker: Unit, target: Unit, reaction: bool, breakdown: Array) -> void:
	# Defender side.
	if is_soldier(target):
		if target.status.has("k_provoke") and Combat.has_status(s, target, "k_provoke"):
			breakdown.append(["Provoke", -Signatures.PROVOKE_DEFENSE])
	# Attacker side.
	var field_penalty := Signatures.field_aim_penalty(s, attacker)
	if field_penalty > 0:
		breakdown.append(["Quarantine Field", -field_penalty])
	if is_soldier(attacker):
		if reaction:
			for a in s.living(Types.Team.PLAYER):
				if a != attacker and a.status.get("k_lure_until", -1) > Combat.phase_index(s) and a.pos.distance_to(target.pos) <= LURE_RADIUS:
					breakdown.append(["Lure Scent", LURE_AIM])
					break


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
	_bones_surface(u)
	if hit and is_soldier(u) and u.is_enemy_of(t):
		Grafts.after_shot(s, u, t)
	if hit and t.is_alive() and is_soldier(u) and u.is_enemy_of(t):
		_contagion(s, u, t)


## Contagion (Siphon rig): a landed shot on an Infected also hurts the Infected around it for half.
static func _contagion(s: GameState, u: Unit, t: Unit) -> void:
	var dmg := int(u.status.get("k_shot_dmg", 0))
	if has_perk(u, "contagion") and dmg > 1 and EnemyRoster.infects(t) and not u.status.get("k_contagion", false):
		u.status["k_contagion"] = true
		for o in s.living():
			if o != t and u.is_enemy_of(o) and EnemyRoster.infects(o) and cheb(o.pos, t.pos) <= CONTAGION_RADIUS:
				s.emit({"type": "perk", "unit": u.id, "perk": "contagion", "target": o.id})
				Rules.deal_damage(s, o, maxi(1, dmg / 2), u)
		u.status.erase("k_contagion")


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
			return amount   # Aegis holds the line instead, so Second heart isn't spent
		if awake(target, "second_heart") and _once(target, "k_second_heart"):
			target.status["k_second_heart_pending"] = true
			s.emit({"type": "mutation", "unit": target.id, "mutation": "second_heart"})
			return target.hp - 1
	return amount


static func after_damage(s: GameState, target: Unit, amount: int, source: Unit) -> void:
	if amount > 0 and source != null and is_soldier(target) and source.is_enemy_of(target):
		target.status["hits_taken"] = int(target.status.get("hits_taken", 0)) + 1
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


## A melee hit landed on `target` (claw). Barbed Hide bites back.
static func after_melee(s: GameState, attacker: Unit, target: Unit, dmg: int) -> void:
	if dmg <= 0 or not attacker.is_alive():
		return
	Grafts.after_melee(s, attacker, target)
	var back := 0
	if awake(target, "barbed_hide"):
		back += 2
	if back > 0:
		Rules.cause = "Barbed hide"
		Rules.deal_damage(s, attacker, back, target)
		Rules.cause = ""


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
	if has_perk(source, "open_veins") and Infection.tier(source.infection) >= Infection.Tier.EXPOSED:
		for o in s.living():
			if source.is_enemy_of(o) and cheb(o.pos, dead.pos) <= VEINS_RADIUS:
				GearLinks._tag(s, o, 2)
				s.emit({"type": "perk", "unit": source.id, "perk": "open_veins", "target": o.id})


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

## Action cost (-1 = ends turn) after overclocks.
static func ability_cost(u: Unit, id: String, cost: int) -> int:
	if id == "suppress" and has_perk(u, "lockdown"):
		return 1
	return cost


static func ability_cooldown(u: Unit, id: String, cd: int) -> int:
	return maxi(0, cd - 1) if id == "bash" and GearFx.rule(u, "trench_maul") else cd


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


static func after_stim(s: GameState, u: Unit, t: Unit) -> void:
	if has_perk(u, "overdrive"):
		t.actions_left += 1
		Infection.add(s, t, 10)
	if has_perk(u, "field_surgeon"):
		for k in ["burning", "suppressed", "k_skip_turn"]:
			t.status.erase(k)
		if Ammo.tracked(t) and Ammo.rounds(t) < Ammo.mag_size(t):
			Ammo.free_reload(s, t, "field_surgeon")
		s.emit({"type": "perk", "unit": u.id, "perk": "field_surgeon", "target": t.id})


## Called at the end of Combat._apply_ability for the built abilities.
static func after_ability(s: GameState, u: Unit, id: String, t: Unit) -> void:
	match id:
		"breach":
			if t != null and has_perk(u, "frag_charge"):
				for o in s.living():
					if o != t and o != u and cheb(o.pos, t.pos) == 1:
						Rules.deal_damage(s, o, 5, u)
			if has_perk(u, "kick_in") and u.is_alive():
				u.actions_left = 1
				u.status["k_move_only"] = s.turn


# ---------------------------------------------------------------- overwatch

## Whether watcher `w` may react to `mover` (Lockdown and Field of Fire never shoot the same mover twice running).
static func can_react(w: Unit, mover: Unit) -> bool:
	return w.status.get("k_kz_last", -1) != mover.id


## Twin Sight: `w`'s overwatch also triggers on cells its partner can see.
static func shared_sight(s: GameState, w: Unit, cell: Vector2i) -> bool:
	var p := bond_partner(s, w, "twin_sight")
	return p != null and Vision.unit_sees_cell(s, p, cell)


## Called before a reaction shot clears overwatch. True keeps it up (Lockdown, and
## every shot of the Field of Fire keystone).
static func keep_overwatch(s: GameState, w: Unit, mover: Unit) -> bool:
	if Signatures.keeps_overwatch(s, w):
		w.status["k_kz_last"] = mover.id   # Lockdown: one shot per mover, the pin lands in Signatures.after_reaction
		return true
	if GearFx.has(w, "ks_field_of_fire"):
		w.status["k_kz_last"] = mover.id   # Field of Fire: one shot per mover, never the same one twice running
		s.emit({"type": "gear", "unit": w.id, "item": "field_of_fire", "target": mover.id})
		return true
	return false


# ---------------------------------------------------------------- infection

## Adjusts an Infection change before it lands (Infection.add). May redirect it (Host Body).
static func infection_change(s: GameState, u: Unit, amount: int) -> int:
	if amount <= 0 or not is_soldier(u) or s.turn == 0:
		return amount   # before turn 1 the run is just restoring carried Infection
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
	if awake(u, "ride_the_wave") and _once(u, "k_rode"):
		u.status["k_riding"] = 2
		s.emit({"type": "mutation", "unit": u.id, "mutation": "ride_the_wave"})
		return true
	return false


static func lapse_chance(u: Unit, chance: float) -> float:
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

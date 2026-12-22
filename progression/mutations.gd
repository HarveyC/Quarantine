class_name Mutations
extends RefCounted
## Active mutations: listing for the HUD, validation and effects. Infection.available_mutations /
## validate_mutation / apply_mutation delegate here. OWNER: progression workstream.

const LEECH_INFECTED_EXTRA := 5
const ACID_RANGE := 5.0
const ACID_DAMAGE := 3
const ACID_SPLASH := 5


## Infection per use for `u`, after Sealed Suit (+5), Willing Host (-5), Patient Zero (0).
static func use_cost(u: Unit, id: String) -> int:
	var base := MutationData.base_use_cost(id)
	if base <= 0:
		return 0
	if Kit.awake(u, "patient_zero"):
		return 0
	var cost := base
	if Kit.has_passive(u, "sealed_suit"):
		cost += 5
	if Kit.has_passive(u, "willing_host"):
		cost = maxi(5, cost - 5)
	return cost


## Actions one use costs `u` now: Patient Zero makes the first of a turn free.
static func action_cost(s: GameState, u: Unit, id: String) -> int:
	if _free(s, u):
		return 0
	return int(MutationData.get_def(id).get("actions", 1))


static func _free(s: GameState, u: Unit) -> bool:
	return Kit.awake(u, "patient_zero") and int(u.status.get("k_zero_turn", -1)) != s.turn


## HUD list: {id, name, desc, cost, actions, targeting, ready, reason, cooldown, tier}.
static func available(s: GameState, u: Unit) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not Kit.is_soldier(u):
		return out
	for slot in MutationData.SLOTS:
		var id: String = u.status.get("mutations", {}).get(slot, "")
		var m := MutationData.get_def(id)
		if not m.get("active", false):
			continue
		var reason := reason_for(s, u, id)
		out.append({
			"id": id, "name": m.name, "desc": "%s Drawback: %s" % [m.desc, m.drawback],
			"cost": use_cost(u, id), "actions": action_cost(s, u, id),
			"targeting": m.get("targeting", "none"), "ready": reason == "", "reason": reason,
			"cooldown": int(u.cooldowns.get(id, 0)), "tier": Kit.wakes_at(u, id),
		})
	return out


static func reason_for(s: GameState, u: Unit, id: String) -> String:
	if not MutationData.has(id):
		return "Unknown mutation"
	if not u.is_alive():
		return "No such unit"
	if not Kit.is_soldier(u):
		return "Only soldiers can mutate"
	if not Kit.has_mutation(u, id):
		return "Unknown mutation"
	if not MutationData.get_def(id).get("active", false):
		return "Passive"
	if not Kit.awake(u, id):
		return "Dormant until %s" % Infection.tier_name(Kit.wakes_at(u, id))
	if u.actions_left < maxi(1, action_cost(s, u, id)):
		return "No actions left"
	if int(u.cooldowns.get(id, 0)) > 0:
		return "Cooling down (%d)" % int(u.cooldowns[id])
	if id == "adrenal_surge" and u.status.get("k_surge_turn") == s.turn:
		return "Already used this turn"
	if MutationData.get_def(id).get("targeting", "none") == "unit" and targets_for(s, u, id).is_empty():
		return "No targets"
	return ""


static func targets_for(s: GameState, u: Unit, id: String) -> Array[int]:
	var out: Array[int] = []
	for t in s.units:
		if target_error(s, u, id, t) == "":
			out.append(t.id)
	return out


static func target_error(s: GameState, u: Unit, id: String, t: Unit) -> String:
	if t == null or not t.is_alive() or t == u:
		return "No such target"
	match id:
		"leech_bite":
			if not u.is_enemy_of(t) or not s.grid.melee_reach(u.pos, t.pos):
				return "Not an adjacent enemy"
		"acid_spit":
			if not u.is_enemy_of(t) or u.pos.distance_to(t.pos) > ACID_RANGE or not Combat.can_see(s, u.pos, t.pos):
				return "No enemy in range"
		"hollow_voice":
			if t.team != Types.Team.ENEMY or not UnitData.ENEMIES.has(t.kind) or UnitData.ENEMIES[t.kind].get("boss", false):
				return "Only non-boss Infected"
			if not Combat.can_see(s, u.pos, t.pos):
				return "No line of sight"
		_:
			return "No target needed"
	return ""


## Rampage: anywhere the soldier could walk to.
static func _cell_error(s: GameState, u: Unit, cell: Variant) -> String:
	if not cell is Vector2i or not s.grid.in_bounds(cell):
		return "No target cell"
	return "Out of range" if cell == u.pos or not Rules.move_range(s, u).has(cell) else ""


static func validate(s: GameState, u: Unit, action: Dictionary) -> String:
	var id := str(action.get("mutation", ""))
	var err := reason_for(s, u, id)
	if err != "":
		return err
	match MutationData.get_def(id).get("targeting", "none"):
		"unit":
			return target_error(s, u, id, s.get_unit(int(action.get("target", -1))))
		"cell":
			return _cell_error(s, u, action.get("cell"))
	return ""


## Applies a validated mutation: actions, effect (emits {"type": "mutation", ...}), then Infection cost.
static func apply(s: GameState, u: Unit, action: Dictionary) -> void:
	var id: String = action.mutation
	var cost := use_cost(u, id)
	u.actions_left -= action_cost(s, u, id)
	if _free(s, u):
		u.status["k_zero_turn"] = s.turn
		s.emit({"type": "perk", "unit": u.id, "perk": "patient_zero"})
	var t := s.get_unit(int(action.get("target", -1)))
	var ev := {"type": "mutation", "unit": u.id, "mutation": id}
	if t != null:
		ev["target"] = t.id
	if action.has("cell"):
		ev["cell"] = action.cell
	match id:
		"adrenal_surge":
			u.actions_left += 1
			u.status["k_surge_turn"] = s.turn
			u.status["k_surge_penalty"] = s.turn + 1
			s.emit(ev.merged({"actions": u.actions_left}))
		"leech_bite":
			s.emit(ev)
			_leech(s, u, t)
		"acid_spit":
			s.emit(ev.merged({"damage": ACID_DAMAGE}))
			Rules.deal_damage(s, t, ACID_DAMAGE, u)
			if t.is_alive():
				GearFx.suppress_from(s, u, t)
			for a in s.living(Types.Team.PLAYER):
				if Kit.is_soldier(a) and Kit.cheb(a.pos, t.pos) == 1:
					Infection.add(s, a, ACID_SPLASH)
		"rampage":
			_rampage(s, u, action.cell, ev)
		"hollow_voice":
			u.status["k_hollow_voice"] = true
			s.emit(ev)
			_seize(s, t)
	if cost > 0 and u.is_alive():
		Infection.strain(s, u, cost)


static func _melee(s: GameState, u: Unit, t: Unit) -> int:
	var odds := Combat.melee_chance(s, u, t)
	var r := Combat.resolve_roll(s.rng.randi_range(1, 100), odds)
	if not (r.hit or r.graze):
		return 0
	return Combat.final_damage(s.rng.randi_range(u.damage.x, u.damage.y), r.graze, false)


## Leech Bite: a claw that hits harder for every status on the target and drinks Infection off.
static func _leech(s: GameState, u: Unit, t: Unit) -> void:
	var dmg := ClassAbilities.strike(s, u, t, "bloom_claw", {}, MutationData.LEECH_PER_STATUS * GearFx.status_count(s, t))
	if dmg > 0 and u.is_alive():
		Kit._cleanse(s, u, dmg * MutationData.LEECH_CURE)
	if EnemyRoster.infects(t) and u.is_alive():
		Infection.strain(s, u, LEECH_INFECTED_EXTRA)


static func _rampage(s: GameState, u: Unit, cell: Vector2i, ev: Dictionary) -> void:
	var path := s.grid.find_path(u.pos, cell, s.occupied(u.id))
	var from := u.pos
	var victims: Array[Unit] = []
	for c in path:
		for o in s.living():
			if o != u and u.is_enemy_of(o) and Kit.cheb(o.pos, c) == 1 and not victims.has(o):
				victims.append(o)
	u.pos = cell
	s.emit({"type": "move", "unit": u.id, "from": from, "path": path})
	s.emit(ev.merged({"units": victims.map(func(x: Unit) -> int: return x.id)}))
	for o in victims:
		if not u.is_alive():
			break
		if o.is_alive() and s.phase != Types.Phase.ENDED:
			ClassAbilities.strike(s, u, o, "bloom_claw")
	if u.is_alive():
		Infection.roll_lapse(s, u)


## Hollow Voice: the Infected attacks its nearest ally right now and loses its next turn.
static func _seize(s: GameState, t: Unit) -> void:
	t.status["k_skip_turn"] = true
	var best: Unit = null
	for o in s.living(Types.Team.ENEMY):
		if o != t and (best == null or o.pos.distance_to(t.pos) < best.pos.distance_to(t.pos)):
			best = o
	if best == null:
		return
	if s.grid.melee_reach(t.pos, best.pos) or UnitData.is_melee_only(t.kind):
		if not s.grid.melee_reach(t.pos, best.pos):
			return
		var dmg := _melee(s, t, best)
		s.emit({"type": "ability", "unit": t.id, "ability": "claw", "target": best.id, "hit": dmg > 0,
			"graze": false, "damage": dmg, "chance": Combat.melee_chance(s, t, best).hit})
		if dmg > 0:
			Rules.deal_damage(s, best, dmg, t)
	elif Combat.can_see(s, t.pos, best.pos):
		Combat.fire(s, t, best, false)

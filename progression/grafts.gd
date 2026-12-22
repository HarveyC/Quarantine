class_name Grafts
extends RefCounted
## What the soldier's body parts do and which ones the model wears: the head and chest parts worn
## as gear, and the Machine mutations (Servo Arm, Hydraulic Legs). OWNER: progression workstream.
##
## Unit status keys:
##   "grafts": {slot: id}     every body part the model shows (GraftData.PARTS)
##   "k_jammed": int          phase index a Shrieker's scream jams Machine parts until
##   "g_servo_turn": int      turn the Servo Arm's free gadget was used
##   "k_drop_turn": int       turn the Hydraulic Legs landed on someone

## Graft slot -> the gear slot that wears it, for the head and chest parts.
const GEAR_SLOTS := {"head": "head", "chest": "body"}


static func _prog(record: Dictionary) -> Dictionary:
	return record.prog if record.has("prog") else record


## Every part the soldier's model wears, {slot: id}: from mutations, plus a head or chest part
## worn as gear.
static func of(record: Dictionary) -> Dictionary:
	var g := MutationData.parts(_prog(record).get("mutations", {}))
	if record.has("prog"):
		g.merge(worn_gear(record))
	return g


## The head and chest parts a soldier wears as gear, {graft slot: id}.
static func worn_gear(record: Dictionary) -> Dictionary:
	var out := {}
	for part in GEAR_SLOTS:
		var it = Loadout.item_at(record, GEAR_SLOTS[part])
		if it != null and GraftData.PARTS.has(it.id):
			out[part] = it.id
	return out


static func of_unit(u: Unit) -> Dictionary:
	return u.status.get("grafts", {})


static func count(grafts: Dictionary, path: String) -> int:
	var n := 0
	for id in grafts.values():
		if GraftData.path_of(id) == path:
			n += 1
	return n


# ---------------------------------------------------------------- missions

## Stamps the body parts the record's mutations show on a fresh Unit (from Progression.apply_record).
static func apply_to_unit(u: Unit, prog: Dictionary) -> void:
	var g := MutationData.parts(prog.get("mutations", {}))
	if not g.is_empty():
		u.status["grafts"] = g


static func jammed(s: GameState, u: Unit) -> bool:
	return s != null and Combat.has_status(s, u, "k_jammed")


## True while a Machine part works: worn, and not jammed by a scream.
static func active(s: GameState, u: Unit, id: String) -> bool:
	if jammed(s, u):
		return false
	return Kit.awake(u, id) if MutationData.has(id) else of_unit(u).values().has(id)


## Stat deltas, folded into Kit.refresh_stats. Servo Arm: a heavy gun gives back the move it took.
static func stat_mods(s: GameState, u: Unit, want: Dictionary) -> void:
	if active(s, u, "servo_arm"):
		var gun := int(Weapons.stats(Weapons.id_of(u)).get("mobility", 0))
		if gun < 0:
			want.mobility -= gun


## Plated ribs: one hit takes at most RIBS_CAP HP; the rest vents at the attacker.
static func cap_hit(s: GameState, target: Unit, amount: int, source: Unit) -> int:
	var cap: int = GraftData.RIBS_CAP
	if amount <= cap or not active(s, target, "plated_ribs"):
		return amount
	var excess := amount - cap
	s.emit({"type": "perk", "unit": target.id, "perk": "plated_ribs", "target": source.id if source != null else -1})
	if source != null and source.is_alive() and source != target and not source.status.get("g_vent", false):
		source.status["g_vent"] = true
		Rules.deal_damage(s, source, excess, target)
		source.status.erase("g_vent")
	return cap


## Targeting optic: a shot also paints a second enemy near its target.
static func after_shot(s: GameState, u: Unit, t: Unit) -> void:
	if not active(s, u, "targeting_optic") or not t.is_alive():
		return
	var near: Array = []
	for o in s.living():
		if o != t and u.is_enemy_of(o) and Kit.cheb(o.pos, t.pos) <= GraftData.OPTIC_SPREAD and Combat.can_see(s, u.pos, o.pos):
			near.append(o)
	near.sort_custom(func(a, b): return Kit.cheb(a.pos, t.pos) < Kit.cheb(b.pos, t.pos))
	for o in near.slice(0, 1):
		GearFx._mark(s, o, 2, u)
		s.emit({"type": "perk", "unit": u.id, "perk": "targeting_optic", "target": o.id})


## Servo Arm: a melee hit shoves the target a tile back.
static func after_strike(s: GameState, u: Unit, t: Unit) -> void:
	if not active(s, u, "servo_arm") or not t.is_alive():
		return
	var dir := Vector2i(signi(t.pos.x - u.pos.x), signi(t.pos.y - u.pos.y))
	if dir == Vector2i.ZERO:
		return
	var n := t.pos + dir
	if s.grid.is_walkable(n) and s.unit_at(n) == null:
		EnemyAbilities.knockback(s, t, dir, 1)
		s.emit({"type": "perk", "unit": u.id, "perk": "servo_arm", "target": t.id})


## Servo Arm: the first gadget or pocket item each turn costs no action.
static func gadget_free(s: GameState, u: Unit) -> bool:
	if not active(s, u, "servo_arm") or u.status.get("g_servo_turn", -1) == s.turn:
		return false
	u.status["g_servo_turn"] = s.turn
	s.emit({"type": "perk", "unit": u.id, "perk": "servo_arm"})
	return true


## Hydraulic Legs: once a turn, a long move that ends next to an enemy lands on it.
static func after_move(s: GameState, u: Unit, steps: int) -> void:
	if steps < MutationData.DROP_TILES or not u.is_alive() or not active(s, u, "hydraulic_legs") \
			or u.status.get("k_drop_turn", -1) == s.turn:
		return
	for o in s.living():
		if u.is_enemy_of(o) and s.grid.melee_reach(u.pos, o.pos):
			u.status["k_drop_turn"] = s.turn
			s.emit({"type": "perk", "unit": u.id, "perk": "hydraulic_legs", "target": o.id})
			Rules.deal_damage(s, o, MutationData.DROP_DAMAGE, u)
			if o.is_alive():
				GearFx.suppress_from(s, u, o)
				if not EnemyRoster.is_boss(o):
					o.status["k_skip_turn"] = true
					o.actions_left = 0
			return


## Plated ribs: Infection from spores and Spitters is halved.
static func filtered(s: GameState, u: Unit, amount: int) -> int:
	if amount <= 0 or not active(s, u, "plated_ribs"):
		return amount
	return maxi(1, amount / 2)


static func is_spitter(source: Unit) -> bool:
	return source != null and source.kind == "spitter"


## Servo Arm: thrown pocket items fly further.
static func throw_bonus(u: Unit) -> float:
	return GraftData.SERVO_THROW if Kit.awake(u, "servo_arm") else 0.0


## Hydraulic Legs: ladders cost a normal step.
static func climbs(u: Unit) -> bool:
	return Kit.awake(u, "hydraulic_legs")


## A Shrieker's scream: soldiers within `radius` jam their Machine parts until the end of their
## next phase.
static func jam(s: GameState, screamer: Unit, radius: float) -> void:
	for u in s.living(Types.Team.PLAYER):
		if count(of_unit(u), GraftData.MACHINE) == 0 or u.pos.distance_to(screamer.pos) > radius:
			continue
		u.status["k_jammed"] = Combat.phase_index(s) + 2
		s.emit({"type": "jammed", "unit": u.id, "by": screamer.id})
		Kit.refresh_stats(s, u)

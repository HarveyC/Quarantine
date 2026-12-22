class_name GearLinks
extends RefCounted
## Link items: gear whose effect takes a status in, puts one out, or spreads it, so a pair
## multiplies instead of adding (Chain-link rounds feeding Echo array, Cinder lens turning
## every fire into a Mark, Hair-trigger harness shooting whatever gets Marked...). Rules only;
## GearFx calls these from its hooks and the beats live in EventPlayer.GEAR_PROCS.

const ECHO := 3
const SPREAD := 2          # tiles a spreading link reaches
const CARRY := 4           # tiles a second landing goes on when the first one killed
const LANCE_DAMAGE := 3
const SPORE_DAMAGE := 4

static var _busy := {}   # link ids resolving right now: a link never sets off its own kind, but always sets off the others


static func _enter(id: String) -> bool:
	if _busy.has(id):
		return false
	_busy[id] = true
	return true


static func _leave(id: String) -> void:
	_busy.erase(id)


static func _has(u: Unit, id: String) -> bool:
	return GearFx.has(u, id)


static func _rule(u: Unit, id: String) -> bool:
	return GearFx.rule(u, id)


static func _foes_near(s: GameState, u: Unit, centre: Vector2i, radius: int, skip: Unit = null) -> Array[Unit]:
	var out: Array[Unit] = []
	for o in s.living():
		if o != skip and u.is_enemy_of(o) and GearFx._cheb(o.pos, centre) <= radius:
			out.append(o)
	return out


## The enemy a second landing goes on to when `t` died to the first: the nearest within CARRY that `u` can see.
static func nearest_to(s: GameState, u: Unit, t: Unit) -> Unit:
	var near := _foes_near(s, u, t.pos, CARRY, t).filter(func(o): return Combat.can_see(s, u.pos, o.pos))
	near.sort_custom(func(a, b): return GearFx._dist(a.pos, t.pos) < GearFx._dist(b.pos, t.pos))
	return near[0] if not near.is_empty() else null


static func _tag(s: GameState, o: Unit, phases: int) -> void:
	var until := Combat.phase_index(s) + phases
	if int(o.status.get("tagged", 0)) < until:
		o.status["tagged"] = until


## A Mark landed on `t` (`was` = it was already Marked). Chain-link spreads it; Hair-trigger fires on it.
static func on_marked(s: GameState, u: Unit, t: Unit, was: bool) -> void:
	if t == null or not t.is_alive():
		return
	if u != null and _has(u, "chain_link") and _enter("chain_link"):
		for o in _foes_near(s, u, t.pos, SPREAD, t):
			if not GearFx.is_marked(s, o):
				s.emit({"type": "gear", "unit": u.id, "item": "chain_link", "target": o.id, "from": t.id})
				GearFx._mark(s, o, maxi(1, int(t.status.get("tagged", 0)) - Combat.phase_index(s)), u)
		_leave("chain_link")
	if not was and t.is_alive() and _enter("hair_trigger"):
		for w in s.living(Types.Team.PLAYER):
			if not _has(w, "hair_trigger") or not w.is_enemy_of(t) or not t.is_alive():
				continue
			if Combat.is_overwatching(s, w) and Vision.overwatch_sees(s, w, t, t.pos):
				s.emit({"type": "gear", "unit": w.id, "item": "hair_trigger", "target": t.id})
				if not _rule(w, "hair_trigger") and not Kit.keep_overwatch(s, w, t):
					w.overwatch = false
					w.status.erase("ow_until")
				Combat.fire(s, w, t, true)
		_leave("hair_trigger")


## After a shot resolved (GearFx.after_shot), before kills are handled.
static func after_shot(s: GameState, u: Unit, t: Unit, hit: bool, reaction: bool, dmg: int) -> void:
	u.status["link_dmg"] = dmg
	if not hit:
		return
	if _has(u, "echo_array") and GearFx.is_marked(s, t) and _enter("echo_array"):
		for o in s.living():
			if o != t and u.is_enemy_of(o) and GearFx.is_marked(s, o) and Combat.can_see(s, u.pos, o.pos):
				s.emit({"type": "gear", "unit": u.id, "item": "echo_array", "target": o.id, "damage": ECHO})
				Rules.deal_damage(s, o, ECHO, u)
		_leave("echo_array")
	if t.is_alive() and _has(u, "volatile_spores") and GearFx.is_burning(s, t) and Infection.tier(u.infection) >= Infection.Tier.EXPOSED \
			and _enter("volatile_spores"):
		t.status.erase("burning")
		s.emit({"type": "gear", "unit": u.id, "item": "volatile_spores", "target": t.id})
		for o in _foes_near(s, u, t.pos, SPREAD, t):
			Rules.deal_damage(s, o, SPORE_DAMAGE, u)
		_leave("volatile_spores")


## Pin-tag rounds: a hit on a Marked enemy Suppresses it. Runs once the hit's own Mark is on.
static func pin_tag(s: GameState, u: Unit, t: Unit) -> void:
	if t.is_alive() and _has(u, "pin_tag_rounds") and GearFx.is_marked(s, t):
		GearFx._suppress(s, u, t)
		s.emit({"type": "gear", "unit": u.id, "item": "pin_tag_rounds", "target": t.id})


## Patient eye: an overwatch hit Marks.
static func watch_mark(s: GameState, u: Unit, t: Unit) -> void:
	if not t.is_alive() or not _has(u, "patient_eye"):
		return
	GearFx._mark(s, t, GearFx.MARK_PHASES, u)
	if _rule(u, "patient_eye"):
		for o in _foes_near(s, u, t.pos, 1, t):
			GearFx._mark(s, o, GearFx.MARK_PHASES, u)
	s.emit({"type": "gear", "unit": u.id, "item": "patient_eye", "target": t.id})


## `t` was just set Burning by `u`.
static func on_ignite(s: GameState, u: Unit, t: Unit) -> void:
	if u != null and _has(u, "cinder_lens") and t.is_alive():
		GearFx._mark(s, t, 2, u)
		s.emit({"type": "gear", "unit": u.id, "item": "cinder_lens", "target": t.id})
	if u != null and t.is_alive():
		Overclock.on_ignite(s, u, t)


## `t` was just Suppressed by `u` (any route).
static func on_suppressed(s: GameState, u: Unit, t: Unit) -> void:
	if u == null or not t.is_alive():
		return
	if _has(u, "pressure_nozzle"):
		GearFx.ignite(s, u, t, 1)
		s.emit({"type": "gear", "unit": u.id, "item": "pressure_nozzle", "target": t.id})
	if _has(u, "cascade_rounds") and _enter("cascade_rounds"):
		for o in _foes_near(s, u, t.pos, SPREAD, t):
			s.emit({"type": "gear", "unit": u.id, "item": "cascade_rounds", "target": o.id})
			GearFx._suppress(s, u, o)
		_leave("cascade_rounds")
	if t.is_alive():
		Overclock.on_suppress(s, u, t)


## `u` killed `t` (GearFx.on_kill).
static func on_kill(s: GameState, u: Unit, t: Unit) -> void:
	if GearFx._dist(u.pos, t.pos) <= GearFx.CLOSE and _has(u, "flash_fry"):
		s.emit({"type": "gear", "unit": u.id, "item": "flash_fry", "target": t.id})
		for o in _foes_near(s, u, t.pos, SPREAD):
			GearFx.ignite(s, u, o, 1)


## `target` was damaged by `source` (GearFx.damage_taken).
static func on_hurt(s: GameState, target: Unit, source: Unit) -> void:
	if source == null or not source.is_alive() or not _has(target, "retaliation_plate"):
		return
	GearFx._mark(s, source, 2, target)
	if _rule(target, "retaliation_plate"):
		GearFx._suppress(s, target, source)
	s.emit({"type": "gear", "unit": target.id, "item": "retaliation_plate", "target": source.id})


## `u` took `amount` Infection off `t` (or lost it themselves, `t` == `u`). Serum lance strikes whoever stands next to
## `t`; Catharsis (Keystone) saves the Infection up and bursts it at the nearest enemy.
static func on_infection_removed(s: GameState, u: Unit, t: Unit, amount: int) -> void:
	if _has(u, "serum_lance") and int(u.status.get("lance_turn", -1)) != s.turn:
		for o in _foes_near(s, u, t.pos, SPREAD):
			u.status["lance_turn"] = s.turn
			GearFx._mark(s, o, GearFx.MARK_PHASES, u)
			s.emit({"type": "gear", "unit": u.id, "item": "serum_lance", "target": o.id, "damage": LANCE_DAMAGE})
			Rules.deal_damage(s, o, LANCE_DAMAGE, u)
	if _has(u, "ks_catharsis") and _enter("catharsis"):
		var pool := int(u.status.get("catharsis", 0)) + amount
		var hits := _nearest_visible(s, u, 1, 99)
		var burst := pool / GearFx.CATHARSIS_PER_DAMAGE
		if not hits.is_empty() and burst > 0:
			pool -= burst * GearFx.CATHARSIS_PER_DAMAGE
			s.emit({"type": "gear", "unit": u.id, "item": "catharsis", "target": hits[0].id, "damage": burst})
			Rules.deal_damage(s, hits[0], burst, u)
		u.status["catharsis"] = mini(pool, 30)
		_leave("catharsis")
	Overclock.on_purge(s, u)


## `u` reloaded (GearFx.after_reload).
static func on_reload(s: GameState, u: Unit) -> void:
	if _has(u, "signal_drum"):
		for o in _nearest_visible(s, u, 1, 99):
			GearFx._mark(s, o, 2, u)
			s.emit({"type": "gear", "unit": u.id, "item": "signal_drum", "target": o.id})
	if _has(u, "ember_loader"):
		var wide := _rule(u, "ember_loader")
		for o in _nearest_visible(s, u, 9 if wide else 1, 3 if wide else 4):
			GearFx.ignite(s, u, o, 1)
			s.emit({"type": "gear", "unit": u.id, "item": "ember_loader", "target": o.id})
	if _has(u, "ready_stance"):
		u.overwatch = true
		u.status["ow_until"] = Combat.phase_index(s) + 2
		s.emit({"type": "gear", "unit": u.id, "item": "ready_stance"})


## The `n` nearest enemies `u` can see within `reach` tiles.
static func _nearest_visible(s: GameState, u: Unit, n: int, reach: int) -> Array[Unit]:
	var seen: Array[Unit] = []
	for o in s.living():
		if u.is_enemy_of(o) and GearFx._cheb(o.pos, u.pos) <= reach and Combat.can_see(s, u.pos, o.pos):
			seen.append(o)
	seen.sort_custom(func(a, b): return GearFx._dist(a.pos, u.pos) < GearFx._dist(b.pos, u.pos))
	return seen.slice(0, n)


## Cuts the cooldown on every signature `u` carries by `n`.
static func cut_signature(s: GameState, u: Unit, n: int, item: String) -> void:
	var cut := false
	for id in u.cooldowns.keys():
		if Signatures.is_signature(id) and int(u.cooldowns[id]) > 0:
			u.cooldowns[id] = maxi(0, int(u.cooldowns[id]) - n)
			cut = true
	if cut:
		s.emit({"type": "gear", "unit": u.id, "item": item})


## `u` killed `t`. Bounty ledger: once a turn, if it died with a status on it.
static func on_kill_signature(s: GameState, u: Unit, t: Unit) -> void:
	if _has(u, "bounty_ledger") and int(u.status.get("bounty_turn", -1)) != s.turn and GearFx.status_count(s, t) > 0:
		u.status["bounty_turn"] = s.turn
		cut_signature(s, u, 2, "bounty_ledger")

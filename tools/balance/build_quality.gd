extends RefCounted
## Gives sim soldiers a build of a chosen quality, so the balance sim can measure how much a
## build is worth. Every level starts from the class kit and starting consumable and gets the same
## number of pieces for the act; the levels differ in how well the pieces feed each other
## (GearData "takes" and "makes"):
##   none       the class kit alone (random class perks only)
##   scattered  pieces that don't plug into what the soldier already has
##   lane       each piece plugs into at least one other
##   full       each piece is the best-connected one on offer, best rarity first, Mk II upgrades
##              and, in Act 3, a Keystone that reads what the build makes
## Nothing here ships in the game. The bot does not fire active mutations, so those read lower than
## they play.

const LEVELS: Array[String] = ["none", "scattered", "lane", "full"]

## Tags perks, mutations and Grafts are picked by; the first is the primary tag of a "full" build.
const LANES := GearData.CLASS_LANES

## Pieces a soldier typically owns on entering each act of a run (rank-ups come after fights
## 1/3/5/7, Grafts open from Act 2 and Rank 3).
const BUDGET := {
	1: {"gear": 1, "gun": 0, "mut": 0, "graft": 0},
	2: {"gear": 3, "gun": 1, "mut": 1, "graft": 1},
	3: {"gear": 5, "gun": 1, "mut": 2, "graft": 2},
}
## Highest item rarity on offer by act.
const RARITY_CAP := {1: 0, 2: 1, 3: 2}
const RARITY_ORDER := {"common": 0, "uncommon": 1, "rare": 2}
## Mk II upgrades by level and act (full is "everything upgraded but one").
const MK2 := {"lane": {2: 0, 3: 1}, "full": {2: 1, 3: 3}}
const SLOT_ORDER: Array[String] = ["body", "head", "offhand", "weapon", "ammo", "utility", "utility2"]


## A run-style soldier record {kind, prog, gear, infection, hp, max_hp} with the build.
static func make(rng: RandomNumberGenerator, kind: String, act: int, rank: int, level: String) -> Dictionary:
	var prog := Progression.new_record(kind)
	prog.rank = rank
	var rec := {"kind": kind, "prog": prog, "infection": 0, "hp": 10, "max_hp": 10}
	var prefs := _prefs(kind, level)
	_pick_perks(rng, prog, kind, rank, prefs, level)
	Loadout.give_class_kit(rec)
	var starter: String = GearData.STARTER_CONSUMABLES.get(kind, GearData.STARTER_FALLBACK[0])
	Loadout.add_consumable(rec, starter, int(GearData.STARTER_CHARGES_BY_CLASS.get(kind, GearData.STARTER_CHARGES)))
	if level == "none":
		return rec
	var budget: Dictionary = BUDGET[act]
	_pick_gear(rng, rec, act, int(budget.gear), level)
	if int(budget.gun) > 0:
		_pick_gun(rng, rec, act, prefs, level)
	_pick_mutations(rng, rec, int(budget.mut), prefs, level)
	if act >= 2:
		_pick_grafts(rng, rec, int(budget.graft), prefs, level)
	prog.bedding = false   # the parts have long since settled in
	# A soldier who carries mutations has the Infection to wake them.
	var need := 0
	for slot in prog.mutations:
		need = maxi(need, Infection.THRESHOLDS[MutationData.SLOT_TIER.get(slot, 1)])
	rec.infection = maxi(int(rec.infection), mini(need, Infection.MUTATING_AT))
	return rec


## Tag counts of the record (gear, gun, perks, awake-or-not mutations, Grafts).
static func tags(rec: Dictionary) -> Dictionary:
	return GearTags.counts(rec)


static func has_keystone(rec: Dictionary) -> bool:
	return Loadout.item_at(rec, "keystone") != null


## Connections in the soldier's gear: pairs where one piece makes what the other takes.
static func edges(rec: Dictionary) -> int:
	var ids: Array = Loadout.equipped(rec).map(func(e): return e.id)
	ids.append(Loadout.gun_id(rec))
	var n := 0
	for a in ids:
		for b in ids:
			n += int(GearData.feeds(a, b))
	return n


static func _prefs(kind: String, level: String) -> Array:
	match level:
		"lane", "full":
			return LANES.get(kind, [])
		_:
			return []


## Candidates whose tag comes first in `prefs` (or all of them when none match). `full` always
## takes the best-ranked tag, `lane` any lane tag.
static func _best(cands: Array, tag_of: Callable, prefs: Array, level: String) -> Array:
	if prefs.is_empty() or cands.is_empty():
		return cands
	if level == "full":
		for t in prefs:
			var hit := cands.filter(func(c): return tag_of.call(c) == t)
			if not hit.is_empty():
				return hit
		return cands
	var lane := cands.filter(func(c): return prefs.has(tag_of.call(c)))
	return lane if not lane.is_empty() else cands


static func _pick_perks(rng: RandomNumberGenerator, prog: Dictionary, kind: String, rank: int, prefs: Array, level: String) -> void:
	var pool: Array = []
	for id in PerkData.PERKS:
		var p: Dictionary = PerkData.PERKS[id]
		if p["class"] == kind and (not p.rare or rank >= 4):
			pool.append(id)
	var tag_of := func(id): return PerkData.PERKS[id].get("tag", "")
	for k in mini(rank - 1, 4):
		if pool.is_empty():
			break
		var from := _best(pool, tag_of, prefs, level)
		var id: String = from[rng.randi() % from.size()]
		pool.erase(id)
		prog.perks.append(id)


static func _pick_gear(rng: RandomNumberGenerator, rec: Dictionary, act: int, count: int, level: String) -> void:
	var cap: int = RARITY_CAP[act]
	var slots := SLOT_ORDER.duplicate()
	_shuffle(rng, slots)
	var holder := {"gear": {}}
	var mk2: int = MK2.get(level, {}).get(act, 0)
	for n in count:
		var have := GearTags.links(rec)
		var worn: Array = Loadout.equipped(rec).map(func(e): return e.id)
		var pool := {}
		for id in GearData.ITEMS:
			var it: Dictionary = GearData.ITEMS[id]
			if RARITY_ORDER[it.rarity] > cap or worn.has(id) or Loadout.preview_equip(rec, id).mode != "equip" or it.slot == "melee":
				continue
			pool[id] = _fit(id, have, worn, level)
		if pool.is_empty():
			return
		var top: float = pool.values().max()
		var from: Array = pool.keys().filter(func(id): return pool[id] >= top)
		from.sort()
		Loadout.equip(holder, rec, from[rng.randi() % from.size()], 2 if n < mk2 else 1)
	if level == "full" and act >= 3:
		var made := GearTags.links(rec)
		var keys: Array = GearData.KEYSTONES.keys()
		keys.sort()
		var score := func(id): return (GearData.KEYSTONES[id].takes as Array).filter(func(l): return made.makes.has(l)).size()
		var best: int = keys.map(score).max()
		keys = keys.filter(func(id): return score.call(id) == best)
		Loadout.equip(holder, rec, keys[rng.randi() % keys.size()])


## How much a level wants item `id`: scattered shuns connections, lane wants one, full wants the most, with
## a payoff only once something feeds it.
static func _fit(id: String, have: Dictionary, worn: Array, level: String) -> float:
	var on := GearTags.connects(id, have)
	if level == "scattered":
		return 0.0 if on else 1.0
	if level == "lane":
		return 1.0 if on else 0.0
	var n := 0.0
	for w in worn:
		n += float(GearData.feeds(w, id)) + float(GearData.feeds(id, w))
	var it: Dictionary = GearData.ITEMS[id]
	if it.role == "payoff":
		var fed: bool = it.takes.all(func(l): return have.makes.has(l) or GearTags.LOOSE.has(l))
		n = n + 1.0 if fed else 0.0
	return n + 0.4 * RARITY_ORDER[it.rarity]


static func _pick_gun(rng: RandomNumberGenerator, rec: Dictionary, act: int, prefs: Array, level: String) -> void:
	var cap: int = RARITY_CAP[act]
	var cands: Array = Weapons.alternates_for(rec.kind).filter(func(id): return RARITY_ORDER.get(Weapons.rarity_of(id), 9) <= cap)
	if cands.is_empty():
		return
	var from := _best(cands, func(id): return Weapons.tag_of(id), prefs, level)
	Loadout.add_gun(rec, from[rng.randi() % from.size()])


static func _pick_mutations(rng: RandomNumberGenerator, rec: Dictionary, count: int, prefs: Array, level: String) -> void:
	var slots: Array = ["exposed", "mutating"]
	if rec.kind == "vector":
		slots.push_front("strain")
	var tag_of := func(id): return MutationData.get_def(id).get("tag", "")
	var taken := 0
	for slot in slots:
		if taken >= count:
			break
		var cands: Array = []
		for id in MutationData.MUTATIONS:
			var m: Dictionary = MutationData.MUTATIONS[id]
			if m.slot == slot and not m.get("bonded", false) and Progression.graft_error(rec, id) == "":
				cands.append(id)
		if cands.is_empty():
			continue
		var from := _best(cands, tag_of, prefs, level)
		Progression.graft(rec, from[rng.randi() % from.size()])
		taken += 1


static func _pick_grafts(rng: RandomNumberGenerator, rec: Dictionary, count: int, prefs: Array, level: String) -> void:
	var slots := GraftData.SLOTS.duplicate()
	_shuffle(rng, slots)
	var tag_of := func(id): return GraftData.get_def(id).get("tag", "")
	var taken := 0
	for slot in slots:
		if taken >= count:
			break
		var cands: Array = []
		for id in GraftData.GRAFTS:
			if GraftData.slot_of(id) == slot:
				cands.append(id)
		var from := _best(cands, tag_of, prefs, level)
		Grafts.take(rec, from[rng.randi() % from.size()])
		taken += 1


static func _shuffle(rng: RandomNumberGenerator, a: Array) -> void:
	for i in range(a.size() - 1, 0, -1):
		var j := rng.randi() % (i + 1)
		var t = a[i]
		a[i] = a[j]
		a[j] = t

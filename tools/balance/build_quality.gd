extends RefCounted
## Gives sim soldiers a build of a chosen quality, so the balance sim can measure how much a
## build is worth. Every level starts from the class kit and starting consumable and gets the same
## number of pieces for the act; the levels differ in how well the pieces feed each other
## (GearData "takes" and "makes"):
##   none       the class kit alone
##   scattered  pieces that don't plug into what the soldier already has
##   lane       each piece plugs into at least one other
##   full       one of the THEMES below, picked at random: a source, what spreads it and what pays it
##              off, and, in Act 3, the Keystone that rewrites it
## From Act 3 the other levels with items carry a Keystone too (the Act 2 boss pays one): a random one for
## scattered, one that reads the build for lane.
## Nothing here ships in the game.

const LEVELS: Array[String] = ["none", "scattered", "lane", "full"]

## Tags guns are picked by; the first is the primary tag of a "full" build.
const LANES := GearData.CLASS_LANES

## Pieces a soldier typically owns on entering each act of a run (rank-ups come after fights
## 1/3/5/7).
const BUDGET := {
	1: {"gear": 1, "gun": 0, "mut": 0},
	2: {"gear": 3, "gun": 1, "mut": 2},
	3: {"gear": 5, "gun": 1, "mut": 3},
}
## Highest item rarity on offer by act.
const RARITY_CAP := {1: 0, 2: 1, 3: 2}
const RARITY_ORDER := {"common": 0, "uncommon": 1, "rare": 2}
const SLOT_ORDER: Array[String] = ["body", "head", "offhand", "weapon", "ammo", "utility", "utility2"]


## The builds "full" stands for, each playable by any class. Gear is in the order a run would find it (Act 1 takes
## the first piece, Act 2 three, Act 3 all five).
const THEMES := {
	"mark": {"gear": ["steady_hands", "flare_launcher", "chain_link", "echo_array", "targeting_optic"], "keystone": "ks_warrant"},
	"burn": {"gear": ["flame_coat", "incendiary_rounds", "headhunter", "cinder_lens", "flash_fry"], "keystone": "ks_wildfire"},
	"suppress": {"gear": ["shock_rounds", "plated_rig", "pressure_nozzle", "rig_suppress", "bounty_ledger"], "keystone": "ks_crossfire"},
	"overwatch": {"gear": ["patient_eye", "expanding_rounds", "headhunter", "hair_trigger", "deployable_cover"], "keystone": "ks_field_of_fire"},
	"shots": {"gear": ["match_rounds", "steady_hands", "double_tap", "kill_chain", "sig_death_sweep"], "keystone": "ks_last_round"},
	"close": {"gear": ["slug_rounds", "choke", "exo_frame", "retaliation_plate", "headhunter"], "keystone": "ks_perfect_storm"},
	"strain": {"gear": ["adrenal_pump", "spore_rounds", "plated_ribs", "double_tap", "kill_chain"], "keystone": "ks_early_bloom"},
	"purge": {"gear": ["hazard_liner", "purifier_rounds", "headhunter", "serum_lance", "sig_quarantine_field"], "keystone": "ks_catharsis"},
	"guard": {"gear": ["ballistic_plate", "headhunter", "pin_tag_rounds", "retaliation_plate", "echo_array"], "keystone": "ks_aegis"},
}


## A run-style soldier record {kind, prog, gear, infection, hp, max_hp} with the build.
static func make(rng: RandomNumberGenerator, kind: String, act: int, rank: int, level: String) -> Dictionary:
	var prog := Progression.new_record(kind)
	prog.rank = rank
	var rec := {"kind": kind, "prog": prog, "infection": 0, "hp": 10, "max_hp": 10}
	var prefs := _prefs(kind, level)
	Loadout.give_class_kit(rec)
	var starter: String = GearData.STARTER_CONSUMABLES.get(kind, GearData.STARTER_FALLBACK[0])
	Loadout.add_consumable(rec, starter, int(GearData.STARTER_CHARGES_BY_CLASS.get(kind, GearData.STARTER_CHARGES)))
	if level == "none":
		return rec
	var budget: Dictionary = BUDGET[act]
	if level == "full":
		_wear_theme(rng, rec, act, int(budget.gear))
	else:
		_pick_gear(rng, rec, act, int(budget.gear), level)
		if act >= 3:
			_pick_keystone(rng, rec, level)
	_overclock(rng, rec, rank)
	if int(budget.gun) > 0:
		_pick_gun(rng, rec, act, prefs, level)
	_pick_mutations(rng, rec, int(budget.mut), level)
	# A soldier who carries mutations has the Infection to wake them.
	var need := 0
	for slot in prog.mutations:
		need = maxi(need, Infection.THRESHOLDS[MutationData.SLOT_TIER.get(slot, 1)])
	rec.infection = maxi(int(rec.infection), mini(need, Infection.MUTATING_AT))
	return rec


## Tag counts of the record (gear, gun, awake-or-not mutations).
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


## One overclock per rank gained, on worn items; which branch is luck at every level.
static func _overclock(rng: RandomNumberGenerator, rec: Dictionary, rank: int) -> void:
	for k in mini(rank - 1, 4):
		var open := Progression.open_items(rec)
		if open.is_empty():
			return
		Loadout.overclock(rec, open[rng.randi() % open.size()], 1 + rng.randi() % 2)


static func _pick_gear(rng: RandomNumberGenerator, rec: Dictionary, act: int, count: int, level: String) -> void:
	var cap: int = RARITY_CAP[act]
	var slots := SLOT_ORDER.duplicate()
	_shuffle(rng, slots)
	var holder := {"gear": {}}
	for n in count:
		var have := GearTags.links(rec)
		var worn: Array = Loadout.equipped(rec).map(func(e): return e.id)
		var pool := {}
		for id in GearData.ITEMS:
			var it: Dictionary = GearData.ITEMS[id]
			if RARITY_ORDER[it.rarity] > cap or worn.has(id) or Loadout.preview_equip(rec, id).mode != "equip" or it.slot == "melee":
				continue
			pool[id] = _fit(id, have, level)
		if pool.is_empty():
			return
		var top: float = pool.values().max()
		var from: Array = pool.keys().filter(func(id): return pool[id] >= top)
		from.sort()
		Loadout.equip(holder, rec, from[rng.randi() % from.size()])


## What a won fight in the act adds to a build: one more piece of the same quality, while there is a slot for it.
static func loot(rng: RandomNumberGenerator, rec: Dictionary, act: int, level: String) -> void:
	if level != "none":
		_pick_gear(rng, rec, act, 1, "lane" if level == "full" else level)


## The Act 2 boss pays everyone a Keystone: a random one for loose items, one that reads the build for linked ones.
static func _pick_keystone(rng: RandomNumberGenerator, rec: Dictionary, level: String) -> void:
	var have := GearTags.links(rec)
	var keys: Array = GearData.KEYSTONES.keys()
	keys.sort()
	if level == "lane":
		var fed := keys.filter(func(id): return GearData.KEYSTONES[id].takes.any(func(l): return have.makes.has(l)))
		if not fed.is_empty():
			keys = fed
	Loadout.equip({"gear": {}}, rec, keys[rng.randi() % keys.size()])


static var force_theme := ""   # theme= in the sim: every "full" build is this one


static func _wear_theme(rng: RandomNumberGenerator, rec: Dictionary, act: int, count: int) -> void:
	var names: Array = THEMES.keys()
	var pick: String = names[rng.randi() % names.size()]
	var theme: Dictionary = THEMES[force_theme if force_theme != "" else pick]
	var holder := {"gear": {}}
	for id in theme.gear.slice(0, count):
		Loadout.equip(holder, rec, id)
	if act >= 3:
		Loadout.equip(holder, rec, theme.keystone)


## How much a level wants item `id`: scattered shuns connections, lane wants one.
static func _fit(id: String, have: Dictionary, level: String) -> float:
	return float(GearTags.connects(id, have) == (level == "lane"))


static func _pick_gun(rng: RandomNumberGenerator, rec: Dictionary, act: int, prefs: Array, level: String) -> void:
	var cap: int = RARITY_CAP[act]
	var cands: Array = Weapons.alternates_for(rec.kind).filter(func(id): return RARITY_ORDER.get(Weapons.rarity_of(id), 9) <= cap)
	if cands.is_empty():
		return
	var from := _best(cands, func(id): return Weapons.tag_of(id), prefs, level)
	Loadout.add_gun(rec, from[rng.randi() % from.size()])


## Mutations are picked like gear: by how they plug into what the soldier already has.
static func _pick_mutations(rng: RandomNumberGenerator, rec: Dictionary, count: int, level: String) -> void:
	for slot in MutationData.SLOTS.slice(0, count):
		var have := GearTags.links(rec)
		var pool := {}
		for id in MutationData.MUTATIONS:
			if MutationData.MUTATIONS[id].slot == slot:
				pool[id] = _mutation_fit(MutationData.MUTATIONS[id], have, level)
		var top: float = pool.values().max()
		var from: Array = pool.keys().filter(func(id): return pool[id] >= top)
		from.sort()
		Progression.graft(rec, from[rng.randi() % from.size()])


static func _mutation_fit(d: Dictionary, have: Dictionary, level: String) -> float:
	var fed: int = d.takes.filter(func(l): return have.makes.has(l)).size()
	var feeds: int = d.makes.filter(func(l): return have.takes.has(l)).size()
	match level:
		"scattered":
			return 0.0 if fed + feeds > 0 else 1.0
		"lane":
			return 1.0 if fed + feeds > 0 else 0.0
	return float(fed + feeds) if d.role != "payoff" or fed > 0 else 0.0


static func _shuffle(rng: RandomNumberGenerator, a: Array) -> void:
	for i in range(a.size() - 1, 0, -1):
		var j := rng.randi() % (i + 1)
		var t = a[i]
		a[i] = a[j]
		a[j] = t

class_name Loadout
extends RefCounted
## A soldier's equipment, kept on their run record as `record.gear` (plain data, so it
## serializes for saves and network sync):
##   {"slots": {"head", "body", "offhand", "melee", "gun", "weapon", "ammo", "utility", "utility2", "keystone": {"id", "oc"} | null},
##    "pockets": [{"id", "charges"} | null, ...], "primary": bool (ranged soldiers: found their class gun)}
## Guns live in combat/weapons.gd and are gear: the one in the Gun slot is the one fired, spares
## ride in the stash, and a gun's tag counts like a gear item's.
## The squad stash lives in `run.gear.stash` as an Array of {"id", "oc"} (GearRun owns it).
## Every rule about duplicates, Overclocks and the stash is here, so other modules call these
## functions instead of writing the dictionaries.

const SCRAP_SUPPLIES := 10  # an item that no longer fits anywhere is scrapped for Supplies


static func make() -> Dictionary:
	var slots := {}
	for slot in GearData.SLOTS:
		slots[slot] = null
	var pockets := []
	pockets.resize(GearData.POCKETS)
	return {"slots": slots, "pockets": pockets}


## The record's loadout, created on first use.
static func of(record) -> Dictionary:
	if record.get("gear") == null or (record.gear is Dictionary and record.gear.is_empty()):
		record["gear"] = make()
	_migrate(record.gear)
	_fill_gun(record)
	return record.gear


## Saves from before the slot rework kept "armor" and "gadget" slots.
static func _migrate(g: Dictionary) -> void:
	for slot in GearData.SLOTS:
		if not g.slots.has(slot):
			g.slots[slot] = null
	# Saves from before guns were gear kept the carried gun in "gun" and the spares in "guns".
	if g.has("gun") or g.has("guns"):
		var old := str(g.get("gun", ""))
		if old != "" and g.slots.gun == null:
			g.slots.gun = {"id": old, "oc": 0}
		g.erase("gun")
		g.erase("guns")
	# Items cut from the game since the save was made leave an empty slot.
	for slot in g.slots:
		if g.slots[slot] != null and not GearData.exists(str(g.slots[slot].id)):
			g.slots[slot] = null
		elif g.slots[slot] != null and g.slots[slot].has("mk"):   # saves from before Overclocks: Mk II becomes a branch
			g.slots[slot]["oc"] = 1 if int(g.slots[slot].mk) >= 2 and Overclock.can_take(str(g.slots[slot].id)) else 0
			g.slots[slot].erase("mk")
	for old in ["armor", "gadget"]:
		if not g.slots.has(old):
			continue
		var it = g.slots[old]
		g.slots.erase(old)
		if it != null:
			var s: String = GearData.slots_for(GearData.slot_of(it.id))[0]
			if g.slots.get(s) != null and s == "utility":
				s = "utility2"
			g.slots[s] = it


## A soldier always holds a gun: an empty Gun slot takes their class gun.
static func _fill_gun(record) -> void:
	var g: Dictionary = record.gear
	if g.slots.get("gun") == null:
		g.slots["gun"] = {"id": Weapons.id_for(str(record.get("kind", ""))), "oc": 0}


static func item_at(record, slot: String):
	return of(record).slots.get(slot)


## Every equipped gear item as {"slot", "id", "oc"}, in slot order. The gun is not listed:
## it is always there (see `gun_id`) and has its own rules.
static func equipped(record) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var g := of(record)
	for slot in GearData.SLOTS:
		if slot == "gun":
			continue
		var it = g.slots.get(slot)
		if it != null:
			out.append({"slot": slot, "id": it.id, "oc": int(it.get("oc", 0))})
	return out


static func has_item(record, id: String) -> bool:
	return equipped(record).any(func(e): return e.id == id)


## The Overclock branch the worn item took (0 none, -1 not worn).
static func oc_of(record, id: String) -> int:
	for e in equipped(record):
		if e.id == id:
			return e.oc
	return -1


## Rewrites the worn item with Overclock branch `oc`. An item takes one, once.
static func overclock(record, id: String, oc: int) -> bool:
	for slot in GearData.SLOTS:
		var it = item_at(record, slot)
		if it != null and it.id == id and int(it.get("oc", 0)) == 0 and not Overclock.branch(id, oc).is_empty():
			it["oc"] = oc
			return true
	return false


## Tag counts from gear alone ({"Mark": 2, ...}). The gun being carried counts for its
## tag.
static func gear_tags(record) -> Dictionary:
	var out := {}
	for e in equipped(record):
		for t in GearData.tags_of(e.id):
			out[t] = out.get(t, 0) + 1
	var gt := Weapons.tag_of(gun_id(record))
	if gt != "":
		out[gt] = out.get(gt, 0) + 1
	return out


# --- Guns ---------------------------------------------------------------------------------

## The gun the soldier carries when it is not their class gun, or "" for the class gun.
static func gun(record) -> String:
	var id := gun_id(record)
	return "" if id == Weapons.id_for(str(record.get("kind", ""))) else id


## The weapon id the soldier fires: whatever sits in their Gun slot.
static func gun_id(record) -> String:
	var it = of(record).slots.get("gun")
	return str(it.id) if it != null else Weapons.id_for(str(record.get("kind", "")))


## True when the soldier carries `id` (spares in the stash are not theirs yet).
static func owns_gun(record, id: String) -> bool:
	return id == "" or gun_id(record) == id


## False while a ranged soldier is still on the starting sidearm. Records without the flag
## (older saves, melee classes) count as having their class gun.
static func has_primary(record) -> bool:
	return not Weapons.starts_on_sidearm(str(record.get("kind", ""))) or bool(of(record).get("primary", true))


## Puts a new ranged soldier on the sidearm until they find their class gun.
static func start_on_sidearm(record) -> void:
	if not Weapons.starts_on_sidearm(str(record.get("kind", ""))):
		return
	var g := of(record)
	g["primary"] = false
	g.slots["gun"] = {"id": Weapons.START_GUN, "oc": 0}


## Puts the soldier's class kit on them (see GearData.CLASS_KIT) and marks the record so their
## class's own actives now come from that gear: take it off and the ability goes with it.
static func give_class_kit(record) -> void:
	var g := of(record)
	for id in GearData.CLASS_KIT.get(str(record.get("kind", "")), []):
		for slot in GearData.slots_for(GearData.slot_of(id)):
			if g.slots.get(slot) == null:
				g.slots[slot] = {"id": id, "oc": 0}
				break
	g["kit"] = true


## The abilities this record's class kit stands for, dropped from the Unit when the gear is off.
static func kit_abilities(record) -> Array:
	var out: Array = []
	if bool(of(record).get("kit", false)):
		for id in GearData.CLASS_KIT.get(str(record.get("kind", "")), []):
			var a := GearData.signature_of(id)
			if a != "":
				out.append(a)
	return out


## Takes a gun found on a run and carries it; the gun it replaces goes to the stash when
## `run` is given (and is dropped for a throwaway record, as in previews and the balance sim).
## False if the soldier can't use it.
static func take_gun(record, id: String, run = null) -> bool:
	if not Weapons.is_item(id) or not Weapons.can_carry(str(record.get("kind", "")), id):
		return false
	if id == Weapons.id_for(str(record.get("kind", ""))):
		of(record)["primary"] = true
	if gun_id(record) == id:
		return true
	if run != null:
		equip(run, record, id)
	else:
		of(record).slots["gun"] = {"id": id, "oc": 0}
	return true


## Throwaway helper for sims and previews: carries `id` with no stash involved.
static func add_gun(record, id: String, carry: bool = true) -> bool:
	if not carry:
		return Weapons.is_item(id) and Weapons.can_carry(str(record.get("kind", "")), id)
	return take_gun(record, id)


## Alternate guns this soldier could still be offered (not the one in their hands).
static func gun_pool(record, rarity: String = "") -> Array[String]:
	var have := gun_id(record)
	return Weapons.alternates_for(str(record.get("kind", "")), rarity).filter(func(id): return id != have)


## How picking `id` would land: "equip" (empty slot), "replace" (old item goes to the stash),
## or "stash" (they already wear one).
static func preview_equip(record, id: String) -> Dictionary:
	var options := GearData.slots_for(GearData.slot_of(id))
	for slot in options:
		var held = item_at(record, slot)
		if held != null and held.id == id:
			return {"mode": "stash", "slot": slot}
	for slot in options:
		if item_at(record, slot) == null:
			return {"mode": "equip", "slot": slot}
	return {"mode": "replace", "slot": options[0], "old": item_at(record, options[0]).duplicate()}


## Equips `id` on the soldier. A duplicate goes to the stash, and so does a different item
## in the slot (or is scrapped for Supplies if the stash is full). Returns
## {"mode", "slot", "displaced": {id, oc} or null, "scrapped": bool}.
static func equip(run, record, id: String, oc: int = 0) -> Dictionary:
	assert(GearData.exists(id), "unknown item %s" % id)
	var p := preview_equip(record, id)
	var g := of(record)
	if id == Weapons.id_for(str(record.get("kind", ""))):
		g["primary"] = true
	var hp_before := gear_max_hp(record)
	var res := {"mode": p.mode, "slot": p.slot, "displaced": null, "scrapped": false}
	match p.mode:
		"equip":
			g.slots[p.slot] = {"id": id, "oc": oc}
		"stash":
			res.scrapped = not stash_add(run, id, oc)
		"replace":
			res.displaced = p.old
			res.scrapped = not stash_add(run, p.old.id, int(p.old.get("oc", 0)))
			g.slots[p.slot] = {"id": id, "oc": oc}
	_fit_pockets(run, record)
	_sync_hp(record, hp_before)
	return res


## Moves the item in `slot` to the stash. False if the slot is empty or the stash is full.
static func unequip(run, record, slot: String) -> bool:
	var it = item_at(record, slot)
	if it == null or slot == "gun" or stash_full(run):
		return false
	var hp_before := gear_max_hp(record)
	stash_add(run, it.id, int(it.get("oc", 0)))
	of(record).slots[slot] = null
	_fit_pockets(run, record)
	_sync_hp(record, hp_before)
	return true


## Max HP the soldier's equipped gear adds .
static func gear_max_hp(record) -> int:
	var total := 0
	for e in equipped(record):
		total += int(GearData.stats(e.id).get("max_hp", 0))
	return total


## Gear max HP changed outside a fight: the run record's max_hp and hp move with it, so new
## armour arrives with its HP filled and dropping it can't leave hp above max (never below 1).
static func _sync_hp(record, before: int) -> void:
	var delta := gear_max_hp(record) - before
	if delta == 0 or not record.has("max_hp"):
		return
	record.max_hp += delta
	record.hp = clampi(int(record.hp) + delta, 1, record.max_hp) if int(record.hp) > 0 else record.hp


# --- Stash -----------------------------------------------------------------------------

static func stash(run) -> Array:
	var gs: Dictionary = GearRun.state(run)
	return gs.stash


static func stash_full(run) -> bool:
	return stash(run).size() >= GearData.STASH_SIZE


## Adds an item to the squad stash. If it's full the item is scrapped for Supplies and this
## returns false.
static func stash_add(run, id: String, oc: int = 0) -> bool:
	if stash_full(run):
		GearRun.add_supplies(run, SCRAP_SUPPLIES)
		return false
	stash(run).append({"id": id, "oc": oc})
	return true


## Takes stash item `index` and equips it on the soldier (the item it replaces goes into the
## freed stash space, so a swap never scraps anything).
static func take_from_stash(run, record, index: int) -> Dictionary:
	var st := stash(run)
	if index < 0 or index >= st.size():
		return {}
	var it: Dictionary = st[index]
	st.remove_at(index)
	return equip(run, record, it.id, int(it.get("oc", 0)))


# --- Pockets ---------------------------------------------------------------------------

static func pocket_count(record) -> int:
	return GearData.POCKETS + (1 if has_item(record, "exo_frame") else 0)


static func pockets(record) -> Array:
	return of(record).pockets


## Can `id` go into a pocket (stacking onto the same consumable or an empty pocket)?
static func can_add_consumable(record, id: String) -> bool:
	for p in pockets(record):
		if p == null or p.id == id:
			return true
	return false


static func add_consumable(record, id: String, charges: int = 1) -> bool:
	assert(GearData.CONSUMABLES.has(id), "unknown consumable %s" % id)
	var ps := pockets(record)
	for p in ps:
		if p != null and p.id == id:
			p.charges += charges
			return true
	for i in ps.size():
		if ps[i] == null:
			ps[i] = {"id": id, "charges": charges}
			return true
	return false


## Uses one charge of `id`; empties the pocket at 0. False if the soldier has none.
static func use_consumable(record, id: String) -> bool:
	var ps := pockets(record)
	for i in ps.size():
		if ps[i] != null and ps[i].id == id:
			ps[i].charges -= 1
			if ps[i].charges <= 0:
				ps[i] = null
			return true
	return false


## Grows or shrinks the pocket array when Exo frame comes or goes. A pocket that disappears
## sells its contents at half price.
static func _fit_pockets(run, record) -> void:
	var ps := pockets(record)
	var n := pocket_count(record)
	while ps.size() < n:
		ps.append(null)
	while ps.size() > n:
		var last = ps.pop_back()
		if last != null and not add_consumable(record, last.id, last.charges):
			GearRun.add_supplies(run, GearData.price(last.id) / 2 * last.charges)

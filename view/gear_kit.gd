extends RefCounted
## Equipment a soldier visibly wears: everything in their gear slots and loaded pockets, sculpted for the
## body (tools/sculpt/worn_armour.py, worn_kit.py) and hung on it by WornParts. An item's look has the
## item's id. Read from the unit's replicated state (status "gear" and "pockets"), so every peer dresses
## the same body.
##
## Gear carries no teal: teal is the infection's.

const WornParts := preload("res://view/worn_parts.gd")

## Gear slots that show on the body. Weapon mods, ammo and keystones that sit in other slots do not.
const SLOTS := ["body", "head", "offhand", "utility", "utility2", "melee"]
## Where each pocket's item hangs, in the standing body's space, and which way it is turned: high on the
## two chest straps, clear of the gun, then the belly. The chest ones stand off by how deep the class's
## own kit is there, and a little more over body armour.
const POCKETS := [[Vector3(0.112, 1.375, 0.0), 0.35], [Vector3(-0.112, 1.375, 0.0), -0.35], [Vector3(0.0, 1.03, 0.205), 0.0]]
const CHEST := {"trooper": 0.188, "medic": 0.172, "breacher": 0.222, "hazmat": 0.186, "vector": 0.155, "reaper": 0.172}
const OVER_ARMOUR := 0.028

## Hangs every worn item and loaded pocket on `model`. Call before ModelKit.apply_materials.
## `gear` is unit.status["gear"], `pockets` unit.status["pockets"].
static func dress(model: Node3D, kind: String, gear: Dictionary, pockets: Array) -> void:
	for slot in SLOTS:
		var worn: Variant = gear.get(slot)
		if not worn is Dictionary or (slot == "melee" and kind == "reaper"):   # the Reaper holds its blade
			continue
		var id := str(worn.get("id", ""))
		WornParts.hang(model, id, "gear_%s_" % id)
	var sk := WornParts.skeleton(model)
	var out: float = CHEST.get(kind, 0.18) + (OVER_ARMOUR if gear.get("body") is Dictionary else 0.0)
	for i in mini(pockets.size(), POCKETS.size()):
		var p: Variant = pockets[i]
		if sk == null or not p is Dictionary or int(p.get("charges", 0)) <= 0:
			continue
		var parts := WornParts.bones(str(p.get("id", "")))
		for bone in parts:
			var mi := WornParts.attach(sk, bone, "pocket_%d_item" % i, parts[bone])
			var rest := sk.get_bone_global_rest(sk.find_bone(bone))
			var at := Transform3D(Basis(Vector3.UP, POCKETS[i][1]), POCKETS[i][0])
			if i < 2:
				at.origin.z = out
			mi.transform = rest.affine_inverse() * at * rest


## Names of the gear props on a model (tests, renders).
static func props(model: Node) -> Array[String]:
	return WornParts.names(model, ["gear_", "pocket_"])

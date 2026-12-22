extends RefCounted
## The Reaper: sculpted with its cleaver in hand (tools/sculpt/reaper.py) and no rifle. It carries a
## sidearm, swapped into the weapon hand (and the cleaver put away) while aiming.

const GunModels := preload("res://view/gun_models.gd")
const WornParts := preload("res://view/worn_parts.gd")

const SIZE := {"reaper": 0.98}
## Where the drawn sidearm's muzzle is, in the weapon hand's (hand_r) space.
const MUZZLE := {"reaper": Vector3(-0.035, 0.26, 0.064)}
const FIST := Vector3(-0.035, 0.085, 0.0)   # centre of the right fist, in hand_r space


static func is_melee(kind: String) -> bool:
	return SIZE.has(kind)


static func size_of(kind: String) -> float:
	return SIZE.get(kind, 1.0)


## Gives `model` its sidearm, holstered (hidden) until it aims.
static func dress(model: Node3D, kind: String) -> void:
	model.set_meta("melee", kind)
	var pistol := WornParts.attach(WornParts.skeleton(model), "hand_r", "sidearm_drawn", GunModels.mesh_of("sidearm"))
	pistol.transform = Transform3D(Basis(Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(0, 1, 0)), FIST)
	pistol.visible = false


## Draws the sidearm and hides the melee weapon, or puts it away.
static func set_drawn(model: Node, on: bool) -> void:
	for nm in ["melee_weapon", "sidearm_drawn"]:
		var n := model.find_child(nm, true, false) as Node3D
		if n != null:
			n.visible = on == (nm == "sidearm_drawn")

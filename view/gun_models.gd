extends RefCounted
## The sculpted guns (assets/characters/sculpt/guns.glb, tools/sculpt/guns.py), one mesh per look
## (a signature weapon id, see Weapons.look_of), hung on the "gun" bone (+Z out of the barrel, +Y
## up, origin at the grip) with the "muzzle" and "support" sockets moved to match. Also holds the
## mesh builder the prop kits (melee, grafts, gear, enemies) share.

const Palette := preload("res://view/palette.gd")

## Classes whose body is borrowed, and the look of their own gun.
const KIND_LOOK := {"hazmat": "lmg", "vector": "carbine"}

const SCENE := preload("res://assets/characters/sculpt/guns.glb")
## Sockets per look, in gun space (printed by tools/sculpt/guns.py).
const GUNS := {
	"rifle": {"muzzle": Vector3(0, 0.06, 0.525), "support": Vector3(0, 0.03, 0.185)},
	"dmr": {"muzzle": Vector3(0, 0.06, 0.765), "support": Vector3(0, 0.032, 0.205)},
	"pdw": {"muzzle": Vector3(0, 0.055, 0.28), "support": Vector3(0, 0.018, 0.15)},
	"shotgun": {"muzzle": Vector3(0, 0.066, 0.525), "support": Vector3(0, 0.004, 0.235)},
	"lmg": {"muzzle": Vector3(0, 0.056, 0.645), "support": Vector3(0, 0.018, 0.22)},
	"sidearm": {"muzzle": Vector3(0, 0.064, 0.175), "support": Vector3(0, -0.012, 0.028)},
	"carbine": {"muzzle": Vector3(0, 0.058, 0.435), "support": Vector3(0, 0.026, 0.18)},
}

static var _meshes := {}   # look -> Mesh


static func has_gun(kind: String) -> bool:
	return KIND_LOOK.has(kind)


## Arms `model` with `kind`'s signature gun. No-op on a body with no gun bone.
static func swap(model: Node, kind: String) -> void:
	swap_look(model, kind_look(kind))


## The look a soldier of `kind` shows with no alternate gun.
static func kind_look(kind: String) -> String:
	return KIND_LOOK.get(kind, Weapons.look_of(Weapons.id_for(kind)))


static func mesh_of(look: String) -> Mesh:
	if _meshes.is_empty():
		var root := SCENE.instantiate()
		for mi in root.find_children("*", "MeshInstance3D", true, false):
			_meshes[String(mi.name)] = (mi as MeshInstance3D).mesh
		root.free()
	return _meshes.get(look, null)


## Puts the gun for `look` in `model`'s hands, in place of any it holds. No-op for an unknown look
## or a body with no gun bone. The model remembers the look as meta "gun_look" (SkinnedBody aims a
## pistol at arm's length).
static func swap_look(model: Node, look: String) -> void:
	var skel := model.find_children("*", "Skeleton3D", true, false)
	if not GUNS.has(look) or skel.is_empty():
		return
	var sk := skel[0] as Skeleton3D
	var bone := sk.find_bone("gun")
	if bone < 0:
		return
	var att := model.find_child("gun", true, false) as Node3D
	if att == null:
		att = BoneAttachment3D.new()
		att.name = "gun"
		sk.add_child(att)
		(att as BoneAttachment3D).bone_name = "gun"
		att.transform = sk.get_bone_global_rest(bone)
	var mi: MeshInstance3D = null
	if att.get_child_count() > 0:
		mi = att.get_child(0) as MeshInstance3D
	if mi == null:
		mi = MeshInstance3D.new()
		mi.name = "gun_mesh"
		att.add_child(mi)
	mi.mesh = mesh_of(look)
	model.set_meta("gun_look", look)
	for sock in ["muzzle", "support"]:
		var i := sk.find_bone(sock)
		if i >= 0:
			var rest := sk.get_bone_rest(i)
			rest.origin = GUNS[look][sock]
			sk.set_bone_rest(i, rest)
			sk.set_bone_pose_position(i, rest.origin)

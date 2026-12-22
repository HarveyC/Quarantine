extends RefCounted
## Everything a soldier can wear over their own body, sculpted in place on it by tools/sculpt
## (worn_armour.py, worn_kit.py, worn_growths.py). Each file holds one mesh per look and bone, named
## "<look>__<bone>" and already in that bone's space, so wearing a look is hanging its meshes on the
## skeleton. GearKit, GraftKit and MutationKit decide which looks a soldier wears.

const SCENES: Array[PackedScene] = [
	preload("res://assets/characters/sculpt/worn_armour.glb"),
	preload("res://assets/characters/sculpt/worn_kit.glb"),
	preload("res://assets/characters/sculpt/worn_growths.glb"),
]

static var _looks := {}   # look -> {bone: Mesh}


static func has(look: String) -> bool:
	return not bones(look).is_empty()


## The meshes of `look` by the bone they hang on.
static func bones(look: String) -> Dictionary:
	if _looks.is_empty():
		for scene in SCENES:
			var root := scene.instantiate()
			for n in root.find_children("*__*", "MeshInstance3D", true, false):
				var nm := String(n.name)
				var at := nm.find("__")
				if not _looks.has(nm.left(at)):
					_looks[nm.left(at)] = {}
				_looks[nm.left(at)][nm.substr(at + 2)] = (n as MeshInstance3D).mesh
			root.free()
	return _looks.get(look, {})


## Hangs `look` on `model` as "<prefix><bone>" meshes. `skip` leaves bones out. Call before
## ModelKit.apply_materials.
static func hang(model: Node3D, look: String, prefix: String, skip: Array = []) -> void:
	var sk := skeleton(model)
	var parts := bones(look)
	for bone in parts:
		if sk != null and not bone in skip:
			attach(sk, bone, prefix + bone, parts[bone])


static func attach(sk: Skeleton3D, bone: String, nm: String, mesh: Mesh) -> MeshInstance3D:
	var i := sk.find_bone(bone)
	if i < 0:
		return null
	var att := BoneAttachment3D.new()
	att.name = nm + "_att"
	sk.add_child(att)
	att.bone_name = bone
	att.transform = sk.get_bone_global_rest(i)
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = mesh
	att.add_child(mi)
	return mi


static func skeleton(model: Node) -> Skeleton3D:
	var skels := model.find_children("*", "Skeleton3D", true, false)
	return null if skels.is_empty() else skels[0] as Skeleton3D


## Names of the meshes hung under any of `prefixes` (tests, renders).
static func names(model: Node, prefixes: Array) -> Array[String]:
	var out: Array[String] = []
	for p in prefixes:
		for n in model.find_children(p + "*", "MeshInstance3D", true, false):
			out.append(String(n.name))
	return out

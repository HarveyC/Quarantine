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


## One mesh from primitive parts, one surface per role. Parts: [role, "box", centre, size
## (, euler)], [role, "tube", from, to, radius] (along any direction) or [role, "ball",
## centre, radius]. `by_role` supplies materials to reuse; other roles get a plain one
## (coloured from `colors`: an albedo Color, or [albedo, emission]) that ModelKit tints.
static func build_mesh(parts: Array, by_role := {}, colors := {}) -> ArrayMesh:
	var tools := {}
	for p in parts:
		var role: String = p[0]
		if not tools.has(role):
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			tools[role] = st
		var prim: PrimitiveMesh
		var xf := Transform3D.IDENTITY
		match p[1]:
			"box":
				var b := BoxMesh.new()
				b.size = p[3]
				prim = b
				xf.origin = p[2]
				if p.size() > 4:
					xf.basis = Basis.from_euler(p[4])
			"ball":
				var sp := SphereMesh.new()
				sp.radius = p[3]
				sp.height = p[3] * 2.0
				sp.radial_segments = 10
				sp.rings = 5
				prim = sp
				xf.origin = p[2]
			_:
				var a: Vector3 = p[2]
				var e: Vector3 = p[3]
				var c := CylinderMesh.new()
				c.top_radius = p[5] if p.size() > 5 else p[4]   # a sixth element tapers the tube to a cone
				c.bottom_radius = p[4]
				c.height = a.distance_to(e)
				c.radial_segments = 10
				c.rings = 1
				prim = c
				xf = Transform3D(_y_to((e - a).normalized()), (a + e) * 0.5)
		(tools[role] as SurfaceTool).append_from(prim, 0, xf)
	var mesh := ArrayMesh.new()
	for role in tools:
		var st: SurfaceTool = tools[role]
		st.generate_normals()
		st.commit(mesh)
		var m: Material = by_role.get(role, null)
		if m == null:
			m = _role_material(role, colors.get(role, null))
		mesh.surface_set_material(mesh.get_surface_count() - 1, m)
	return mesh


## Rotation taking +Y onto `d` (a cylinder's axis onto the tube's direction).
static func _y_to(d: Vector3) -> Basis:
	var axis := Vector3.UP.cross(d)
	if axis.length() < 1e-5:
		return Basis.IDENTITY if d.y > 0.0 else Basis(Vector3.RIGHT, PI)
	return Basis(axis.normalized(), acos(clampf(Vector3.UP.dot(d), -1.0, 1.0)))


static func _role_material(role: String, color: Variant = null) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.resource_name = role
	m.albedo_color = {"amber": Palette.AMBER, "glow": Palette.TEAL}.get(role, Color(0.3, 0.3, 0.3))
	if color is Color:
		m.albedo_color = color
	elif color is Array:
		m.albedo_color = color[0]
		m.emission = color[1]
	if role == "metal":
		m.metallic = 0.6
		m.roughness = 0.45
	return m

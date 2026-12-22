extends RefCounted
## Mutations a soldier carries as visible Bloom growths (tools/sculpt/worn_growths.py), hung on the body
## by WornParts. Each has its own shape: Exposed ones are small, Mutating ones swell, Critical ones own
## the silhouette. A mutation only works while Infection is at its tier, so a dormant one is drawn dull
## and unlit (UnitView swaps a dead material in) and glows again when Infection climbs back.
##
## Read from the unit's replicated state (status "mutations"), so every peer draws the same body.

const WornParts := preload("res://view/worn_parts.gd")


## Hangs growths for every mutation in `mutations` ({slot: id}). Call before ModelKit.apply_materials.
static func dress(model: Node3D, mutations: Dictionary) -> void:
	for slot in mutations:
		var id := str(mutations[slot])
		WornParts.hang(model, id, "mut_%s__" % id)


## Every mutation growth on `model` as {mutation id: [MeshInstance3D]}.
static func nodes(model: Node) -> Dictionary:
	var out := {}
	for n in model.find_children("mut_*", "MeshInstance3D", true, false):
		var id := String(n.name).trim_prefix("mut_").get_slice("__", 0)
		if not out.has(id):
			out[id] = []
		out[id].append(n)
	return out

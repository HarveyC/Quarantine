extends RefCounted
## Body parts a soldier has had replaced (GraftData.PARTS), sculpted for the body and hung on it by
## WornParts. Machine parts are bare steel lit in the player's colour; Bloom parts are raw tissue, bark
## and teal growths. Turned soldiers and Echoes reuse the body, so they wear them too.

const WornParts := preload("res://view/worn_parts.gd")


## Hangs every part in `grafts` ({slot: id}) on `model`. Call before ModelKit.apply_materials.
static func dress(model: Node3D, grafts: Dictionary) -> void:
	for slot in grafts:
		var id := str(grafts[slot])
		WornParts.hang(model, id, "graft_%s_" % id)


## Names of the graft props on a model (tests, renders).
static func props(model: Node) -> Array[String]:
	return WornParts.names(model, ["graft_"])

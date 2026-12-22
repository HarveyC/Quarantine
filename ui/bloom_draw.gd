extends RefCounted
## Drawing helpers shared by the Bloom widgets: capsules (rounded bar segments) and soft glows.

static var _pill: StyleBoxFlat
static var _soft: GradientTexture2D
static var _strand: GradientTexture2D


## A rounded bar segment (capsule) from `r`: one antialiased shape, so a translucent one has no
## darker overlaps at its ends.
static func capsule(ci: CanvasItem, r: Rect2, col: Color) -> void:
	if r.size.x <= 0.0 or r.size.y <= 0.0:
		return
	if _pill == null:
		_pill = StyleBoxFlat.new()
		_pill.corner_detail = 6
		_pill.anti_aliasing_size = 0.6
	_pill.bg_color = col
	_pill.set_corner_radius_all(maxi(1, floori(minf(r.size.x, r.size.y) * 0.5)))
	ci.draw_style_box(_pill, r)


## White fading out to nothing from the centre, with a smooth falloff and no rings.
static func soft_disc() -> Texture2D:
	if _soft == null:
		var g := Gradient.new()
		var offs := PackedFloat32Array()
		var cols := PackedColorArray()
		for i in 9:
			var t := i / 8.0
			offs.append(t)
			cols.append(Color(1, 1, 1, pow(1.0 - t, 2.2)))
		g.offsets = offs
		g.colors = cols
		_soft = GradientTexture2D.new()
		_soft.gradient = g
		_soft.width = 256
		_soft.height = 256
		_soft.fill = GradientTexture2D.FILL_RADIAL
		_soft.fill_from = Vector2(0.5, 0.5)
		_soft.fill_to = Vector2(1.0, 0.5)
	return _soft


## A soft round glow of `radius` at `c`.
static func glow(ci: CanvasItem, c: Vector2, radius: float, col: Color, strength := 0.5) -> void:
	var r := Vector2(radius, radius) * 1.25
	ci.draw_texture_rect(soft_disc(), Rect2(c - r, r * 2.0), false, Color(col, clampf(strength * 0.85, 0.0, 1.0) * col.a))


## Cross-section of a tendril: a solid core in the middle, glow fading to either edge.
static func strand() -> Texture2D:
	if _strand == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.2, 0.36, 0.43, 0.57, 0.64, 0.8, 1.0])
		var a := [0.0, 0.06, 0.24, 1.0, 1.0, 0.24, 0.06, 0.0]
		var cols := PackedColorArray()
		for v in a:
			cols.append(Color(1, 1, 1, v))
		g.colors = cols
		_strand = GradientTexture2D.new()
		_strand.gradient = g
		_strand.width = 4
		_strand.height = 64
		_strand.fill_from = Vector2(0, 0)
		_strand.fill_to = Vector2(0, 1)
	return _strand

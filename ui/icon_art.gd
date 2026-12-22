extends RefCounted
## Generated glow art (tools/gen_icon_set.py): white masks under assets/icons/, tinted by the
## caller. Missing files return null, so the line glyphs in icons.gd stay the fallback.

const DIR := "res://assets/icons/"
static var _cache := {}


static func vocab(id: String) -> Texture2D:
	return _load(DIR + id + ".png")


## Gear, guns, consumables and deployment orders, by their data id.
static func item(id: String) -> Texture2D:
	return _load(DIR + "items/" + id + ".png")


static func _load(path: String) -> Texture2D:
	if not _cache.has(path):
		_cache[path] = load(path) if ResourceLoader.exists(path) else null
	return _cache[path]


# --- small sizes --------------------------------------------------------------------------------

## The art is 256 px with hairline strokes, which break into dots when squeezed to the 16 to 60 px
## the UI uses. tools/gen_icon_sizes.py packs every icon redrawn at a few small sizes; draw() picks
## the one nearest to the pixels it will really cover.
const ATLAS := DIR + "atlas/"
static var _sheets: Array = []   # [px, Texture2D, regions], small to large
static var _sheets_ready := false


static func _load_sheets() -> void:
	_sheets_ready = true
	if not FileAccess.file_exists(ATLAS + "icons.json"):
		return
	var all: Variant = JSON.parse_string(FileAccess.get_file_as_string(ATLAS + "icons.json"))
	if not all is Dictionary:
		return
	for px in all:
		var tex := _load(ATLAS + "icons_%s.png" % px)
		if tex != null:
			_sheets.append([int(px), tex, all[px]])
	_sheets.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


## Whether every atlas size has icon `key` (an id, or "items/<id>").
static func in_atlas(key: String) -> bool:
	if not _sheets_ready:
		_load_sheets()
	return not _sheets.is_empty() and _sheets.all(func(s: Array) -> bool: return s[2].has(key))


## Draws icon `key` fitted into `rect` by aspect, tinted `color`. False if there is no such art.
static func draw(ci: CanvasItem, key: String, rect: Rect2, color: Color) -> bool:
	var art := _load(DIR + key + ".png")
	if art == null:
		return false
	var k := minf(rect.size.x / art.get_width(), rect.size.y / art.get_height())
	var sz := Vector2(art.get_size()) * k
	var box := Rect2(rect.get_center() - sz * 0.5, sz)
	if not _sheets_ready:
		_load_sheets()
	# Real pixels on screen: the window stretch, FitBox zoom and any tween all count.
	var zoom := ci.get_global_transform_with_canvas().get_scale().x
	if ci.is_inside_tree():
		zoom *= ci.get_viewport().get_final_transform().get_scale().x
	var px := maxf(sz.x, sz.y) * absf(zoom)
	for s in _sheets:
		if px <= s[0] * 1.12 and s[2].has(key):
			var r: Array = s[2][key]
			ci.draw_texture_rect_region(s[1], box, Rect2(r[0], r[1], r[2], r[3]), color)
			return true
	ci.draw_texture_rect(art, box, false, color)
	return true

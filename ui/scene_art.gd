extends Control
## The line-art scene behind an event, depot, hospital or run-end screen (assets/scenes/<id>.png,
## drawn by tools/gen_scenes.py). It fills the width behind the content: bright inside `window`, a
## Control the layout leaves free, and only a trace of it around that, so text over it stays easy
## to read. Purely decorative.

const Styles := preload("res://ui/styles.gd")
const DIR := "res://assets/scenes/"
## How strong the art is outside its window.
const TRACE := 0.05

const FADE := "
shader_type canvas_item;
uniform vec4 window = vec4(0.0, 0.0, 1.0, 1.0);   // in UV: left, top, right, bottom
uniform float trace = 0.05;
uniform float soft = 0.10;

void fragment() {
	float wx = smoothstep(window.x - soft, window.x + soft, UV.x) * (1.0 - smoothstep(window.z - soft, window.z + soft, UV.x));
	float wy = smoothstep(window.y - soft * 0.9, window.y + soft * 0.9, UV.y) * (1.0 - smoothstep(window.w - soft * 0.9, window.w + soft * 0.9, UV.y));
	// The picture itself thins out towards its own edges, so it never ends on a line.
	vec2 e = smoothstep(vec2(0.0), vec2(0.10, 0.12), UV) * smoothstep(vec2(0.0), vec2(0.10, 0.12), 1.0 - UV);
	COLOR = vec4(COLOR.rgb, COLOR.a * mix(trace, 1.0, wx * wy) * e.x * e.y);
}
"

## The free area of the layout the art shows through.
var window: Control:
	set(v):
		window = v
		_seen = Rect2()
var id := ""

var _tex: TextureRect
var _mat: ShaderMaterial
var _seen := Rect2()


static func has(scene: String) -> bool:
	return ResourceLoader.exists(DIR + scene + ".png")


func _init(scene := "", col := Styles.AMBER) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	clip_contents = true
	_mat = ShaderMaterial.new()
	_mat.shader = Shader.new()
	_mat.shader.code = FADE
	_mat.set_shader_parameter("trace", TRACE)
	_tex = TextureRect.new()
	_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tex.material = _mat
	_tex.visible = false
	add_child(_tex)
	show_scene(scene, col)


func show_scene(scene: String, col := Styles.AMBER) -> void:
	id = scene
	_tex.texture = load(DIR + scene + ".png") if has(scene) else null
	_tex.self_modulate = Color(col, 0.7)
	_seen = Rect2()


## The window moves with the layout (text wraps, the screen zooms), so it is followed, not set once.
func _process(_dt: float) -> void:
	if _tex.texture == null or not is_instance_valid(window) or not window.is_inside_tree():
		_tex.visible = false
		return
	var r := window.get_global_rect()
	r.position -= global_position
	if r == _seen:
		return
	_seen = r
	_tex.visible = r.size.x > 160.0 and r.size.y > 60.0
	if not _tex.visible:
		return
	# Cover the window, but not much more than it: a flat band shows the middle of the scene.
	var ratio := _tex.texture.get_size().y / _tex.texture.get_size().x
	var w := maxf(r.size.x * 1.06, r.size.y * 1.12 / ratio)
	if w * ratio > r.size.y * 1.9:
		w = maxf(r.size.y * 1.9 / ratio, r.size.x * 0.62)
	_tex.size = Vector2(w, w * ratio)
	_tex.position = r.get_center() - _tex.size * 0.5
	var a := (r.position - _tex.position) / _tex.size
	var b := (r.end - _tex.position) / _tex.size
	_mat.set_shader_parameter("window", Vector4(a.x, a.y, b.x, b.y))

extends Control
## The ground every full screen stands on, so none of them is flat black: night blue with a drifting
## teal haze, faint survey contours, a soft light in the screen's own colour and slow spores. The
## title adds the Bloom's heart with its tendrils (heart()). Purely decorative.

const Styles := preload("res://ui/styles.gd")
const W := preload("res://ui/widgets.gd")

const GROUND := "
shader_type canvas_item;
uniform vec2 size = vec2(1600.0, 900.0);
uniform vec2 light = vec2(0.8, 0.4);
uniform vec4 tint : source_color = vec4(0.25, 0.88, 0.77, 1.0);
uniform float strength = 0.3;
uniform float haze = 1.0;

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}
vec2 grad(vec2 i) {
	float a = hash(i) * 6.2831853;
	return vec2(cos(a), sin(a));
}
// Gradient noise, 0..1: it has no visible grid, which value noise shows at this scale.
float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float n = mix(mix(dot(grad(i), f), dot(grad(i + vec2(1.0, 0.0)), f - vec2(1.0, 0.0)), u.x),
			mix(dot(grad(i + vec2(0.0, 1.0)), f - vec2(0.0, 1.0)), dot(grad(i + vec2(1.0, 1.0)), f - vec2(1.0, 1.0)), u.x), u.y);
	return 0.5 + n * 0.75;
}
float fbm(vec2 p) {
	return noise(p) * 0.55 + noise(p * 2.1 + 7.3) * 0.28 + noise(p * 4.3 + 1.7) * 0.17;
}
void fragment() {
	float aspect = size.x / size.y;
	vec2 p = vec2(UV.x * aspect, UV.y);
	vec2 l = vec2(light.x * aspect, light.y);
	float d = distance(p, l);
	float t = TIME * 0.012;
	float n = fbm(p * 2.2 + vec2(t, -t * 0.7));
	vec3 col = mix(vec3(0.020, 0.030, 0.055), vec3(0.043, 0.062, 0.102), smoothstep(0.0, 1.0, 1.0 - UV.y * 0.7));
	// The screen's light, broken up by the haze so it reads as air and not as a disc.
	float fall = exp(-d * d * 1.7);
	col += tint.rgb * strength * fall * (0.22 + 0.5 * n);
	col += tint.rgb * 0.035 * haze * smoothstep(0.45, 0.8, n);
	// Survey contours along the haze's own height field.
	float h = fbm(p * 1.3 + 3.0) * 9.0;
	float line = abs(fract(h) - 0.5) / max(fwidth(h), 0.0001);
	col += vec3(0.5, 0.65, 0.68) * 0.028 * haze * (1.0 - smoothstep(0.4, 1.4, line));
	// Vignette, then a grain of noise so the dark ramps don't band.
	vec2 v = UV - 0.5;
	col *= 1.0 - dot(v, v) * 0.75;
	col += (hash(UV * size + fract(TIME)) - 0.5) / 180.0;
	COLOR = vec4(col, 1.0);
}
"

const HEART := "
shader_type canvas_item;
uniform vec4 teal : source_color = vec4(0.25, 0.88, 0.77, 1.0);

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}
vec2 grad(vec2 i) {
	float a = hash(i) * 6.2831853;
	return vec2(cos(a), sin(a));
}
// Gradient noise, 0..1: it has no visible grid, which value noise shows at this scale.
float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float n = mix(mix(dot(grad(i), f), dot(grad(i + vec2(1.0, 0.0)), f - vec2(1.0, 0.0)), u.x),
			mix(dot(grad(i + vec2(0.0, 1.0)), f - vec2(0.0, 1.0)), dot(grad(i + vec2(1.0, 1.0)), f - vec2(1.0, 1.0)), u.x), u.y);
	return 0.5 + n * 0.75;
}
float fbm(vec2 p) {
	return noise(p) * 0.55 + noise(p * 2.1 + 7.3) * 0.28 + noise(p * 4.3 + 1.7) * 0.17;
}
void fragment() {
	vec2 p = (UV - 0.5) * 2.0;                     // the quad is 2.6 radii across each way
	p *= 2.6;
	float beat = 0.5 + 0.5 * sin(TIME * 1.1);
	p /= 1.0 + 0.025 * beat;
	float a = atan(p.y, p.x);
	float r = length(p);
	float edge = 1.0 + 0.045 * sin(a * 3.0 + TIME * 0.35) + 0.028 * sin(a * 7.0 - TIME * 0.4) + 0.016 * sin(a * 13.0 + TIME * 0.2);
	float k = r / edge;                             // 0 centre, 1 the rind
	float body = 1.0 - smoothstep(0.985, 1.005, k);
	// A lit ball: brighter up and to the left, dark at the rim, folded tissue across it.
	vec2 q = p + 0.35 * vec2(fbm(p * 1.6 + TIME * 0.05), fbm(p * 1.6 + 9.0 - TIME * 0.04));
	float folds = 1.0 - abs(2.0 * fbm(q * 3.4) - 1.0);
	folds = pow(folds, 7.0);
	float lit = exp(-dot(p + vec2(0.16, 0.2), p + vec2(0.16, 0.2)) * 1.5);
	vec3 deep = vec3(0.012, 0.070, 0.078);
	vec3 col = mix(deep, teal.rgb * 0.42, smoothstep(1.0, 0.15, k));
	col += teal.rgb * folds * (0.55 + 0.30 * beat) * (1.0 - k * 0.55);
	col += mix(teal.rgb, vec3(0.80, 1.0, 0.95), 0.6) * lit * (0.40 + 0.10 * beat);
	float rim = smoothstep(0.80, 1.0, k);
	col += teal.rgb * rim * 0.55;
	// Light spilling past the rind.
	float glow = exp(-max(k - 1.0, 0.0) * 2.6) * (0.36 + 0.08 * beat) * smoothstep(2.6, 1.5, r);
	COLOR = vec4(mix(teal.rgb * 0.8, col, body), mix(glow, 1.0, body) * COLOR.a);
}
"

var tint := Styles.TEAL
var light := Vector2(0.82, 0.35)
var strength := 0.3
var with_heart := false
var spores := 34

var _mat: ShaderMaterial
var _heart: ColorRect
var _tendrils: Control
var _motes: Motes


## A backdrop lit in `col` from `at` (0..1 of the screen).
static func make(col := Styles.TEAL, at := Vector2(0.82, 0.35), how := 0.3) -> Control:
	var b: Control = load("res://ui/backdrop.gd").new()
	b.tint = col
	b.light = at
	b.strength = how
	return b


## The title's backdrop, with the Bloom's heart on the right.
static func heart() -> Control:
	var b := make(Styles.TEAL, Vector2(0.78, 0.5), 0.5)
	b.with_heart = true
	b.spores = 70
	return b


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _ready() -> void:
	var ground := ColorRect.new()
	ground.color = Styles.GROUND
	_mat = _material(GROUND)
	ground.material = _mat
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ground.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(ground)
	set_mood(tint, light, strength)
	if with_heart:
		var v := W.Veins.new("center", 0.55, 9, 11)
		v.origin = light
		v.alpha = 0.6
		v.branching = 0.14
		v.start_radius = 60.0
		v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(v)
		_tendrils = v
		_heart = ColorRect.new()
		_heart.material = _material(HEART)
		_heart.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_heart)
	_motes = Motes.new(spores)
	_motes.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_motes)
	resized.connect(_place)
	_place()


## Moves the light and changes its colour (each run screen has its own).
func set_mood(col: Color, at: Vector2, how: float) -> void:
	tint = col
	light = at
	strength = how
	if _mat != null:
		_mat.set_shader_parameter("tint", col)
		_mat.set_shader_parameter("light", at)
		_mat.set_shader_parameter("strength", how)


## Dims the heart and its tendrils while content sits over them (the lobby's class tiles).
func hush(on: bool) -> void:
	for c in [_heart, _tendrils]:
		if c != null:
			c.modulate.a = 0.12 if on else 1.0
	set_mood(tint, light, 0.22 if on else 0.5)


func _place() -> void:
	_mat.set_shader_parameter("size", size.max(Vector2.ONE))
	if _heart != null:
		var r := size.y * 0.17 * 2.6
		_heart.position = size * light - Vector2(r, r)
		_heart.size = Vector2(r, r) * 2.0


static func _material(code: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = code
	return m


## Slow spores drifting up, a few of them pale dust.
class Motes extends Control:
	var _list: Array = []
	var _t := 0.0

	func _init(count: int) -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var rng := RandomNumberGenerator.new()
		rng.seed = 7
		for i in count:
			_list.append({"p": Vector2(rng.randf(), rng.randf()), "v": rng.randf_range(0.004, 0.016),
				"r": rng.randf_range(1.0, 3.0), "ph": rng.randf() * TAU, "a": rng.randf_range(0.15, 0.6),
				"dust": rng.randf() < 0.12})

	func _process(delta: float) -> void:
		if not is_visible_in_tree():
			return
		_t += delta
		for s in _list:
			s.p.y -= s.v * delta
			s.p.x += sin(_t * 0.4 + s.ph) * 0.0006
			if s.p.y < -0.02:
				s.p.y = 1.02
		queue_redraw()

	func _draw() -> void:
		for s in _list:
			var p: Vector2 = s.p * size
			var a: float = s.a * (0.6 + 0.4 * sin(_t * 1.3 + s.ph))
			var c: Color = Color("c9d6d2") if s.dust else Styles.TEAL
			W.Draw.glow(self, p, s.r * 4.5, c, a * 0.7)
			draw_circle(p, s.r * 0.8, Color(c, a), true, -1.0, true)

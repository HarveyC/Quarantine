class_name RoleMark
extends Control
## The small glyph that says what job an item does in a build (GearData.ROLES): a dot throwing
## sparks makes a status, two joined dots pass one on, a burst cashes one in, a bent arrow
## rewrites a rule. Hover shows the role's tip card.

const Styles := preload("res://ui/styles.gd")
const Tips := preload("res://ui/tips/tips.gd")

var role := ""
var color := Color.WHITE


static func make(role_id: String, tint: Color, px := 18.0) -> RoleMark:
	var m := RoleMark.new()
	m.role = role_id
	m.color = tint
	m.custom_minimum_size = Vector2(px, px)
	m.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	Tips.term(m, "role_" + role_id)
	return m


## Glyph and role name on one line.
static func labelled(role_id: String, tint: Color) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	h.add_child(make(role_id, tint))
	h.add_child(Styles.caps(GearData.ROLE_NAMES.get(role_id, role_id), 14, tint))
	h.mouse_filter = Control.MOUSE_FILTER_PASS
	Tips.term(h, "role_" + role_id)
	return h


func _draw() -> void:
	var c := size / 2.0
	var r := minf(size.x, size.y) / 2.0
	var w := maxf(1.5, r * 0.18)
	match role:
		"source":
			draw_circle(c, r * 0.38, color, true, -1.0, true)
			for i in 6:
				var d := Vector2.from_angle(TAU * i / 6.0)
				draw_line(c + d * r * 0.62, c + d * r * 0.95, color, w, true)
		"relay":
			var a := c + Vector2(-r * 0.62, r * 0.4)
			var b := c + Vector2(r * 0.62, -r * 0.4)
			draw_line(a, b, color, w, true)
			draw_circle(a, r * 0.32, color, true, -1.0, true)
			draw_arc(b, r * 0.3, 0, TAU, 20, color, w, true)
		"payoff":
			var pts := PackedVector2Array()
			for i in 8:
				pts.append(c + Vector2.from_angle(TAU * i / 8.0 - PI / 2.0) * (r * (0.95 if i % 2 == 0 else 0.38)))
			draw_colored_polygon(pts, color)
		"bend":
			draw_arc(c, r * 0.62, PI * 0.75, PI * 2.05, 22, color, w * 1.2, true)
			var tip := c + Vector2.from_angle(PI * 2.05) * r * 0.62
			draw_colored_polygon(PackedVector2Array([tip + Vector2(-r * 0.34, -r * 0.08), tip + Vector2(r * 0.34, -r * 0.08), tip + Vector2(0, r * 0.42)]), color)

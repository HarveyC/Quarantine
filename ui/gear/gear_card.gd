extends PanelContainer
## One pick card, shared by the reward screen and the rank-up screen: gear, Keystone, alternate
## gun, mutation, overclock, consumable, cache, or a run-start deployment order bundling several
## of those. Every kind lays out the same way so cards read across: what it is and how rare, the
## art, the name on one line, tags, the effect, its numbers, and at the foot what it replaces.
## Hover lifts it; a selected card gets an amber frame, a Keystone a gold one that breathes.

signal pressed

const Tips := preload("res://ui/tips/tips.gd")
const UI := preload("res://ui/gear/gear_ui.gd")
const IconArt := preload("res://ui/icon_art.gd")
const ActionCard := preload("res://ui/tips/action_card.gd")
const Widgets := preload("res://ui/widgets.gd")
const Styles := preload("res://ui/styles.gd")
const Draw := preload("res://ui/bloom_draw.gd")
const Icons := preload("res://ui/icons.gd")
const W := 330
const H := 470
## Height of the art band under the header row (an order needs the room for its bundle).
const ART_H := 150.0
const ORDER_ART_H := 92.0

var card: Dictionary
var record: Dictionary
var selected := false
var _hover := false
var _sb: StyleBoxFlat
var _t := 0.0
var _foot := ""       # what taking it replaces, on the card's last line
var _foot_color := UI.FAINT


func setup(c: Dictionary, rec: Dictionary, index: int) -> void:
	card = c
	record = rec
	custom_minimum_size = Vector2(W, H)
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pivot_offset = Vector2(W, H) / 2
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_sb = UI.box(UI.PANEL, UI.BORDER, 1, 0, 20)
	add_theme_stylebox_override("panel", _sb)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 9)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(v)
	match str(c.get("kind", "gear")):
		"gear": _build_gear(v)
		"gun": _build_gun(v)
		"mutation": _build_mutation(v)
		"overclock": _build_overclock(v)
		"consumable": _build_consumable(v)
		"cache": _build_cache(v)
		"order": _build_order(v)
	var art := Art.new()
	art.kind = _art_kind()
	art.art_id = str(c.get("item", c.get("id", "")))
	art.color = _art_color()
	art.custom_minimum_size = Vector2(0, ORDER_ART_H if art.kind == "order" else ART_H)
	v.add_child(art)
	v.move_child(art, 1)   # straight under the header row on every card
	var air := Control.new()
	air.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(air)
	if art.kind == "order":
		v.move_child(air, air.get_index() - 1)   # the Infection bars line up along the bottom
	var foot := Styles.hbox(10)
	var note := UI.wrap(UI.label(_foot, 14, _foot_color))
	note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	note.size_flags_vertical = Control.SIZE_SHRINK_END
	foot.add_child(note)
	var key := Widgets.keycap("%d" % (index + 1), 13, UI.DIM)
	key.size_flags_vertical = Control.SIZE_SHRINK_END
	foot.add_child(key)
	v.add_child(foot)
	for n in v.get_children():
		if n is Control and not n.has_method("tip_at"):   # rules text keeps the pointer for its bold terms
			n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Parts with a hover card (tag chips, set previews, ...) still take the pointer;
	# PASS hands their clicks on to the card.
	for n in v.find_children("*", "Control", true, false):
		if n.has_meta(Tips.META):
			(n as Control).mouse_filter = Control.MOUSE_FILTER_PASS
	mouse_entered.connect(func() -> void:
		_hover = true
		UI.play(self, "ui_hover")
		_refresh())
	mouse_exited.connect(func() -> void:
		_hover = false
		_refresh())
	_refresh()


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		pressed.emit()
		accept_event()


func set_selected(on: bool) -> void:
	selected = on
	_refresh()


func _refresh() -> void:
	var lift := 1.04 if selected else (1.02 if _hover else 1.0)
	var tw := create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "scale", Vector2(lift, lift), 0.18)
	var key: bool = card.get("rarity", "") == "keystone"
	_sb.set_border_width_all(3 if selected or key else (2 if _hover else 1))
	if not key:
		_sb.border_color = UI.AMBER if selected else (UI.BORDER_HI if _hover else UI.BORDER)
	_sb.shadow_size = 24 if selected else (10 if _hover else 0)
	_sb.shadow_color = Color(UI.AMBER, 0.18) if selected else Color(0, 0, 0, 0.6)
	z_index = 2 if selected else (1 if _hover else 0)


func _process(delta: float) -> void:
	if card.get("rarity", "") != "keystone":
		return
	_t += delta * 0.6
	var gold := UI.rarity_color("keystone")
	_sb.border_color = gold.darkened(0.35).lerp(gold, 0.5 + 0.5 * sin(_t * TAU))


func _row(v: Container, left: Control, right: Control) -> void:
	var h := HBoxContainer.new()
	h.add_child(left)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(sp)
	h.add_child(right)
	v.add_child(h)


## The card's name on one line: a long one steps its size down, so what sits under it stays level
## from card to card.
func _name(v: VBoxContainer, text: String) -> void:
	var l := UI.caps(text, 30)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = W - 40
	Styles.fit_width(l, W - 42)
	v.add_child(l)


func _tags(v: VBoxContainer, tag: String, role: String) -> void:
	var row := Styles.hbox(12)
	if tag != "":
		row.add_child(UI.tag_chip(tag))
	if role != "":
		row.add_child(RoleMark.labelled(role, GearData.tag_color(tag) if tag != "" else UI.DIM))
	if row.get_child_count() > 0:
		v.add_child(row)
	else:
		row.free()


func _build_gear(v: VBoxContainer) -> void:
	var id: String = card.id
	var item := GearData.get_item(id)
	var pv := Loadout.preview_equip(record, id)
	var rar := UI.rarity_color(item.rarity)
	var rar_label := UI.caps(GearData.RARITY_NAMES[item.rarity], 13, rar)
	if item.rarity == "keystone":
		Tips.term(rar_label, "keystone")
	_row(v, UI.label(GearData.SLOT_NAMES[item.slot].to_upper(), 12, UI.FAINT, "mono"), rar_label)
	_name(v, item.name)
	var tags := HBoxContainer.new()
	tags.add_theme_constant_override("separation", 6)
	for t in item.tags:
		tags.add_child(UI.tag_chip(t))
	if item.has("role"):
		tags.add_theme_constant_override("separation", 12)
		tags.add_child(RoleMark.labelled(item.role, GearData.tag_color(item.tag)))
	v.add_child(tags)
	var cells := ActionCard.gear_cells(id)
	v.add_child(UI.text(ActionCard.gear_effect(GearData.desc(id)) if not cells.is_empty() else GearData.desc(id), 17, UI.COPY, W - 40))
	if not cells.is_empty():
		v.add_child(ActionCard.fact_row(cells, W - 40, UI.AMBER, true))
	# What taking it does to the slot.
	match str(pv.mode):
		"stash":
			_foot = "Already worn, goes to the stash"
		"replace":
			_foot = "Replaces %s" % GearData.item_name(pv.old.id)


func _build_gun(v: VBoxContainer) -> void:
	var g := Weapons.get_gun(card.id)
	_row(v, UI.label("GUN", 12, UI.FAINT, "mono"), UI.caps(GearData.RARITY_NAMES[g.rarity], 13, UI.rarity_color(g.rarity)))
	_name(v, g.name)
	var tags := HBoxContainer.new()
	tags.add_theme_constant_override("separation", 6)
	if g.has("tag"):
		tags.add_child(UI.tag_chip(g.tag))
	v.add_child(tags)
	v.add_child(UI.mag_row(Weapons.mag_for(card.id, str(record.get("kind", "")))))
	v.add_child(UI.text(g.desc, 17, UI.COPY, W - 40))
	_foot = "Replaces %s" % Weapons.gun_name(Loadout.gun_id(record))


## A mutation's face comes from MutationBrief: one short line, its numbers and the drawback. The
## full rule is on hover.
func _build_mutation(v: VBoxContainer) -> void:
	var id := str(card.get("id", ""))
	var b := MutationBrief.mutation(id)
	var col := _art_color()
	var tier := int(card.get("tier", 1))
	var sub_label := UI.caps(Infection.tier_name(tier), 13, UI.TEAL)
	Tips.term(sub_label, "mutation", {"value": Infection.THRESHOLDS[clampi(tier, 0, 4)]})
	_row(v, UI.label("MUTATION", 12, UI.FAINT, "mono"), sub_label)
	_name(v, str(card.get("name", id)))
	_tags(v, GearTags.normalize(str(card.get("tag", ""))), str(card.get("role", "")))
	v.add_child(UI.text(b.short, 17, UI.COPY, W - 40))
	var cells: Array = [["+%d" % MutationData.graft_cost(id), "Infection"]]
	for c in b.chips:
		cells.append([str(c[0]), str(c[1]).capitalize()])
	v.add_child(ActionCard.fact_row(cells, W - 40, UI.TEAL, true))
	if b.drawback != "":
		var dr := Styles.hbox(8)
		var ic := Widgets.Icon.new("danger", UI.DANGER, 18, 1.8)
		ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		dr.add_child(ic)
		dr.add_child(UI.text(b.drawback, 16, UI.DANGER, W - 66))
		v.add_child(dr)
	tooltip_text = str(card.get("desc", ""))
	_foot = "Sleeps below its Infection tier"
	_foot_color = UI.FAINT


## A rank-up overclock: `item` is the carried piece it rewrites, `oc` the branch it takes.
func _build_overclock(v: VBoxContainer) -> void:
	var id: String = card.item
	var oc := int(card.oc)
	var item := GearData.get_item(id)
	_row(v, UI.label(GearData.SLOT_NAMES[item.slot].to_upper(), 12, UI.FAINT, "mono"),
		Tips.term(UI.caps("Overclock", 13, UI.AMBER), "overclock"))
	_name(v, Overclock.branch_name(id, oc))
	_tags(v, str(item.get("tag", "")), "")
	v.add_child(UI.text(str(Overclock.branch(id, oc).desc), 17, UI.COPY, W - 40))
	tooltip_text = GearData.desc(id, oc)
	_foot = "Rewrites %s" % GearData.item_name(id)
	_foot_color = UI.DIM


func _build_consumable(v: VBoxContainer) -> void:
	_row(v, Tips.term(UI.label("POCKET", 12, UI.FAINT, "mono"), "pocket"), UI.caps("Consumable ×%d" % int(card.get("charges", 2)), 13, UI.DIM))
	_name(v, GearData.item_name(card.id))
	v.add_child(UI.text(GearData.desc(card.id), 17, UI.COPY, W - 40))
	var cells := ActionCard.gear_cells(str(card.id))
	if not cells.is_empty():
		v.add_child(ActionCard.fact_row(cells, W - 40, UI.AMBER, true))
	if not Loadout.can_add_consumable(record, card.id):
		_foot = "Pockets are full"
		_foot_color = UI.DANGER


func _build_cache(v: VBoxContainer) -> void:
	_row(v, UI.label("CACHE", 12, UI.FAINT, "mono"), UI.caps("Squad", 13, UI.DIM))
	_name(v, "Supply cache")
	v.add_child(UI.mono("+%d" % int(card.get("supplies", GearRun.CACHE_SUPPLIES)), 40, UI.AMBER))
	v.add_child(Tips.term(UI.label("Supplies to the squad, for the depot and the hospital.", 15, UI.COPY), "supplies"))


## Deployment order: insignia, what's in the bundle (one row per item), and the Infection the
## soldier deploys at on a tier bar.
func _build_order(v: VBoxContainer) -> void:
	var inf := int(card.get("infection", 0))
	var risk := Tips.term(UI.caps("+%d Infection" % inf, 13, UI.TEAL if inf > 0 else UI.DIM), "infection")
	_row(v, UI.label("ORDER", 12, UI.FAINT, "mono"), risk)
	_name(v, str(card.get("name", "")))
	v.add_child(UI.text(str(card.get("desc", "")), 17, UI.COPY, W - 40))
	for c in card.get("contents", []):
		v.add_child(_content_row(c))
	v.add_child(InfectionBar.new(inf))


## One line of an order's bundle: a rarity stripe, what it is and its tags.
func _content_row(c: Dictionary) -> Control:
	var kind := str(c.get("kind", "gear"))
	var col := UI.TEAL if kind == "mutation" else UI.rarity_color(str(c.get("rarity", "common")))
	var nm := ""
	var what := ""
	var desc := ""
	var tags: Array = []
	match kind:
		"gear":
			var item := GearData.get_item(c.id)
			nm = item.name
			what = "%s · %s" % [GearData.RARITY_NAMES[item.rarity], GearData.SLOT_NAMES[item.slot]]
			desc = GearData.desc(c.id, 1)
			tags = item.tags
		"gun":
			var g := Weapons.get_gun(c.id)
			col = UI.rarity_color(g.rarity)
			nm = g.name
			what = "%s · Gun" % GearData.RARITY_NAMES[g.rarity]
			desc = g.desc
			tags = [g.tag] if g.has("tag") else []
		"mutation":
			nm = str(c.get("name", c.id))
			what = "Mutation · %s" % Infection.tier_name(int(c.get("tier", 1)))
			desc = str(c.get("desc", ""))
			tags = [GearTags.normalize(str(c.get("tag", "")))]
	# No box: the colour stripe alone ties the block together.
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	var stripe := ColorRect.new()
	stripe.color = col
	stripe.custom_minimum_size = Vector2(3, 0)
	h.add_child(stripe)
	var col_box := VBoxContainer.new()
	col_box.add_theme_constant_override("separation", 3)
	col_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col_box.add_child(UI.caps(what, 11, col))
	col_box.add_child(UI.wrap(UI.caps(nm, 19), W - 80))
	var chips := HBoxContainer.new()
	chips.add_theme_constant_override("separation", 4)
	for t in tags:
		if str(t) != "":
			chips.add_child(UI.tag_chip(str(t)))
	if chips.get_child_count() > 0:
		col_box.add_child(chips)
	col_box.add_child(UI.text(desc, 13, UI.COPY, W - 80))
	h.add_child(col_box)
	p.add_child(h)
	return p


## Short label for the Take button.
func title() -> String:
	match str(card.get("kind", "gear")):
		"gear":
			return GearData.item_name(card.id)
		"consumable":
			return GearData.item_name(card.id)
		"gun":
			return Weapons.gun_name(card.id)
		"cache":
			return "+%d Supplies" % int(card.get("supplies", 25))
		"order":
			return str(card.get("name", "order"))
		"overclock":
			return Overclock.branch_name(card.item, int(card.oc))
	return str(card.get("name", card.get("id", "card")))


func _art_kind() -> String:
	match str(card.get("kind", "gear")):
		"gear":
			return GearData.slot_of(card.id)
	return str(card.get("kind", "gear"))


func _art_color() -> Color:
	match str(card.get("kind", "gear")):
		"gear":
			return UI.rarity_color(GearData.rarity_of(card.id))
		"gun":
			return UI.rarity_color(Weapons.rarity_of(card.id))
		"mutation":
			return Styles.STEEL if MutationData.is_machine(str(card.get("id", ""))) else UI.TEAL
		"overclock":
			var tag := str(GearData.get_item(card.item).get("tag", ""))
			return GearData.tag_color(tag) if tag != "" else UI.AMBER
		"cache":
			return UI.AMBER
		"order":
			return UI.TEAL if int(card.get("infection", 0)) > 0 else UI.AMBER
	return UI.DIM


## Line-art glyph for the card's slot or kind.
class Art:
	extends Control

	var kind := "weapon"
	var color := Color.WHITE
	var art_id := ""   # the item's generated art; without any, the line glyph is drawn

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		# The glyph straight on the card: no framed grid box round it.
		var c := size / 2
		var s := minf(size.y * 0.36, 60.0)
		var w := 2.0
		Draw.glow(self, c, size.y * 0.62, color, 0.16)
		if IconArt.item(art_id) != null:
			var box := Vector2(minf(size.x - 24.0, 280.0), size.y)
			IconArt.draw(self, "items/" + art_id, Rect2(c - box * 0.5, box), color)
			return
		if kind == "mutation":
			var m := Vector2.ONE * size.y * 0.82
			Icons.draw(self, MutationBrief.mutation(art_id).icon, Rect2(c - m * 0.5, m), color, 3.0)
			return
		match kind:
			"weapon":
				draw_arc(c, s, 0, TAU, 48, color, w, true)
				draw_arc(c, s * 0.35, 0, TAU, 24, color, w, true)
				for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
					draw_line(c + d * s * 0.55, c + d * s * 1.3, color, w, true)
			"ammo":
				for i in 3:
					var bx := c.x + (i - 1) * s * 0.75
					var top := c.y - s * 0.8
					draw_polyline(PackedVector2Array([Vector2(bx - s * 0.22, c.y + s), Vector2(bx - s * 0.22, top + s * 0.3),
						Vector2(bx, top), Vector2(bx + s * 0.22, top + s * 0.3), Vector2(bx + s * 0.22, c.y + s),
						Vector2(bx - s * 0.22, c.y + s)]), color, w, true)
			"armor", "body", "head", "offhand":
				draw_polyline(PackedVector2Array([c + Vector2(0, -s), c + Vector2(s * 0.85, -s * 0.65), c + Vector2(s * 0.85, 0),
					c + Vector2(0, s), c + Vector2(-s * 0.85, 0), c + Vector2(-s * 0.85, -s * 0.65), c + Vector2(0, -s)]), color, w, true)
			"gadget", "utility", "utility2", "consumable":
				var pts := PackedVector2Array()
				for i in 7:
					pts.append(c + Vector2.from_angle(TAU * i / 6.0 + PI / 6.0) * s)
				draw_polyline(pts, color, w, true)
				draw_polyline(PackedVector2Array([c + Vector2(s * 0.1, -s * 0.6), c + Vector2(-s * 0.25, s * 0.05),
					c + Vector2(s * 0.2, s * 0.05), c + Vector2(-s * 0.1, s * 0.6)]), color, w, true)
			"gun":
				var u := s * 0.5
				draw_polyline(PackedVector2Array([c + Vector2(-3.4, -0.3) * u, c + Vector2(2.6, -0.3) * u, c + Vector2(2.6, 0.15) * u,
					c + Vector2(-0.2, 0.15) * u, c + Vector2(-0.6, 1.1) * u, c + Vector2(-1.1, 1.1) * u, c + Vector2(-0.9, 0.15) * u,
					c + Vector2(-1.9, 0.15) * u, c + Vector2(-3.4, 0.7) * u, c + Vector2(-3.4, -0.3) * u]), color, w, true)
				draw_line(c + Vector2(2.6, -0.1) * u, c + Vector2(3.6, -0.1) * u, color, w, true)
				draw_rect(Rect2(c + Vector2(0.2, 0.15) * u, Vector2(0.45, 0.9) * u), color, false, w)
			"order":
				# Drop insignia: a ring with a descending chevron stack.
				draw_arc(c, s, 0, TAU, 48, color, w, true)
				for i in 3:
					var yy := c.y - s * 0.5 + i * s * 0.38
					draw_polyline(PackedVector2Array([Vector2(c.x - s * 0.55, yy), Vector2(c.x, yy + s * 0.32), Vector2(c.x + s * 0.55, yy)]), color, w, true)
			"cache":
				draw_rect(Rect2(c - Vector2(s, s * 0.7), Vector2(s * 2, s * 1.4)), color, false, w)
				draw_line(c + Vector2(-s, -s * 0.2), c + Vector2(s, -s * 0.2), color, w, true)
				draw_rect(Rect2(c + Vector2(-s * 0.2, -s * 0.35), Vector2(s * 0.4, s * 0.3)), color, false, w)


## Where an order leaves the soldier's Infection: a 0-100 bar with the tier marks, teal fill to
## the starting value, and a caption with the tier.
class InfectionBar:
	extends VBoxContainer

	var value := 0

	func _init(v: int) -> void:
		value = v
		add_theme_constant_override("separation", 4)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var head := HBoxContainer.new()
		var lbl := UI.label("STARTING INFECTION", 11, UI.FAINT, "mono")
		head.add_child(lbl)
		var sp := Control.new()
		sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		head.add_child(sp)
		var t := Infection.tier(value)
		var txt := "%d · %s" % [value, Infection.tier_name(t)]
		head.add_child(UI.mono(txt, 13, UI.TEAL if value > 0 else UI.DIM))
		Tips.term(head, "infection")
		add_child(head)
		var bar := Bar.new()
		bar.value = value
		bar.custom_minimum_size = Vector2(0, 10)
		add_child(bar)


	class Bar:
		extends Control

		var value := 0

		func _draw() -> void:
			var r := Rect2(Vector2.ZERO, size)
			draw_rect(r, Color(1, 1, 1, 0.04))
			if value > 0:
				draw_rect(Rect2(Vector2.ZERO, Vector2(size.x * value / float(Infection.MAX), size.y)), UI.TEAL)
			for th in [Infection.EXPOSED_AT, Infection.MUTATING_AT, Infection.CRITICAL_AT]:
				var x: float = size.x * th / float(Infection.MAX)
				draw_line(Vector2(x, -2), Vector2(x, size.y + 2), UI.BORDER_HI, 1.0)
			draw_rect(r, UI.BORDER, false, 1.0)

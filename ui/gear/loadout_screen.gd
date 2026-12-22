extends Control
## Loadout screen (from the map, or during REWARD): squad bar, the selected soldier's slots in two
## columns (worn gear on the left, guns and what hangs on them on the right; spare guns ride in the
## stash), then a side column with the build at a glance (roles, and what the gear makes and reads),
## the three mutation slots and the pockets, and along the bottom the shared 4-item stash. Every
## tile leads with the item's art. Drag a stash item onto a slot to equip it (the old item swaps
## into the stash), drag a slot onto the stash to store it, or click a stash item. While dragging or
## hovering a stash item, the slot it goes to and the slots sharing its tag light up. Only soldiers
## a local player controls can be changed.

signal closed

const Tips := preload("res://ui/tips/tips.gd")
const UI := preload("res://ui/gear/gear_ui.gd")
const Styles := preload("res://ui/styles.gd")
const W := preload("res://ui/widgets.gd")
const IconArt := preload("res://ui/icon_art.gd")
const Icons := preload("res://ui/icons.gd")
const Backdrop := preload("res://ui/backdrop.gd")

## Tile height of a gear slot, and of the smaller mutation tiles beside them.
const SLOT_H := 82.0
const MUT_H := 64.0

const LEFT_SLOTS: Array[String] = ["head", "body", "offhand", "utility", "utility2"]
const RIGHT_SLOTS: Array[String] = ["gun", "weapon", "ammo", "melee", "keystone"]

var run: RunState
var session
var _sid := -1
var _held := -1          # stash index picked up by click
var _preview_id := ""    # item being previewed in the tag strip
var _dirty := false
## Set when opened mid-fight: a read-only look at the soldiers as they are on the board (charges left,
## nothing to change), without the stash.
var fight: GameState

var _squad_bar: HBoxContainer
var _name: Label
var _sub: Label
var _col_l: VBoxContainer
var _col_r: VBoxContainer
var _portrait: W.Portrait
var _muts: VBoxContainer      # the three mutation slots
var _pockets: HFlowContainer
var _tags: VBoxContainer
var _stash_row: HBoxContainer
var _stash_title: Label
var _toast: Label
var _supplies: Label
var _build_box: VBoxContainer
var _fit: Container
var _stash_box: Control
var _passive_box: VBoxContainer
var _back: Button


func setup(r: RunState, s) -> void:
	run = r
	session = s
	_build()
	run.event.connect(func(ev) -> void:
		if ev.get("type") == "rejected" and str(ev.get("action", {}).get("type", "")).begins_with("gear_"):
			_show_toast(str(ev.get("reason", "")))
		_queue_refresh())
	var mine := _editable_soldiers()
	_sid = mine[0].id if not mine.is_empty() else (run.squad()[0].id if not run.squad().is_empty() else -1)
	_refresh()


## Opens a loadout over `host` (the reward screen or a node screen) without touching what is
## under it, so a half-made pick is still there after Back. Starts on soldier `sid` when it's
## given. Returns the screen; it frees itself when closed.
static func open_over(host: Control, r: RunState, s, sid := -1) -> Control:
	var scr: Control = load("res://ui/gear/loadout_screen.gd").new()
	scr.name = "LoadoutOverlay"
	scr.add_to_group("loadout_overlay")   # the pick under it leaves the keys alone
	# Above everything on the host, lifted reward cards included, on a solid backdrop.
	scr.z_index = 10
	host.add_child(scr)
	scr.setup(r, s)
	if sid != -1 and not r.get_soldier(sid).is_empty():
		scr.focus(sid)
	scr.closed.connect(scr.queue_free)
	return scr


## The same screen over a fight, read-only: slots, pockets with the charges left, mutations, passive
## and build for every soldier in the squad. `state` is the live fight.
static func open_in_fight(host: Control, r: RunState, s, state: GameState, sid := -1) -> Control:
	var scr: Control = load("res://ui/gear/loadout_screen.gd").new()
	scr.name = "FightLoadout"
	scr.fight = state
	scr.z_index = 10
	host.add_child(scr)
	scr.setup(r, s)
	(scr.get_child(0) as ColorRect).color.a = 1.0
	if sid != -1 and not r.get_soldier(sid).is_empty():
		scr.focus(sid)
	scr.closed.connect(scr.queue_free)
	return scr


## Shows soldier `sid`.
func focus(sid: int) -> void:
	_sid = sid
	_held = -1
	_preview_id = ""
	_refresh()


func _local_players() -> Array:
	return session.local_players() if session != null and session.has_method("local_players") else run.players


func _editable_soldiers() -> Array:
	return run.squad().filter(func(r): return _local_players().has(run.controller_of(r)))


func _can_edit(r: Dictionary) -> bool:
	return fight == null and not r.is_empty() and _local_players().has(run.controller_of(r))


func _queue_refresh() -> void:
	if not _dirty:
		_dirty = true
		call_deferred("_refresh")


# --- Layout ----------------------------------------------------------------------------

## A small caption over a group in the side column.
func _heading(text: String) -> Control:
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_top", 8)
	m.add_child(UI.caps(text, 15, UI.DIM))
	return m


func _build() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	theme = preload("res://ui/styles.gd").make_theme()
	add_child(Backdrop.make(UI.AMBER, Vector2(0.3, 0.0), 0.12))
	_fit = W.FitBox.new()
	_fit.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_fit)
	var m := MarginContainer.new()
	for side in ["left", "right"]:
		m.add_theme_constant_override("margin_" + side, 36)
	m.add_theme_constant_override("margin_top", 20)
	m.add_theme_constant_override("margin_bottom", 20)
	_fit.add_child(m)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 14)
	m.add_child(v)
	# Header.
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 20)
	head.add_child(UI.caps("Loadout", 38))
	var where := UI.caps("Act %d" % run.act, 15, UI.FAINT)
	where.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(where)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(sp)
	_supplies = UI.mono("", 16, UI.AMBER)
	_supplies.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(_supplies)
	var back := UI.button("CLOSE" if fight != null else "BACK", true, "Esc")
	_back = back
	back.pressed.connect(_close)
	head.add_child(back)
	v.add_child(head)
	_squad_bar = HBoxContainer.new()
	_squad_bar.add_theme_constant_override("separation", 12)
	v.add_child(_squad_bar)
	# Body: soldier on the left, tags on the right.
	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 30)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(body)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 16)
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_child(left)
	var who := HBoxContainer.new()
	who.add_theme_constant_override("separation", 18)
	_portrait = W.Portrait.new(84)
	who.add_child(_portrait)
	var who_text := VBoxContainer.new()
	who_text.add_theme_constant_override("separation", 0)
	who_text.alignment = BoxContainer.ALIGNMENT_CENTER
	who_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	who.add_child(who_text)
	left.add_child(who)
	var name_row := HBoxContainer.new()
	name_row.add_theme_constant_override("separation", 14)
	_name = UI.caps("", 40)
	name_row.add_child(_name)
	_sub = UI.caps("", 16, UI.DIM)
	_sub.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	name_row.add_child(_sub)
	who_text.add_child(name_row)
	_passive_box = VBoxContainer.new()
	who_text.add_child(_passive_box)
	# Two slot columns: head, body, offhand and utility on the left, the guns and what hangs on
	# them on the right.
	var sil := HBoxContainer.new()
	sil.add_theme_constant_override("separation", 12)
	_col_l = VBoxContainer.new()
	_col_l.add_theme_constant_override("separation", 8)
	_col_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sil.add_child(_col_l)
	_col_r = VBoxContainer.new()
	_col_r.add_theme_constant_override("separation", 8)
	_col_r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sil.add_child(_col_r)
	left.add_child(sil)
	_toast = UI.label("", 15, UI.AMBER, "bold")
	_toast.modulate.a = 0.0
	left.add_child(_toast)
	var tag_panel := PanelContainer.new()
	tag_panel.custom_minimum_size = Vector2(470, 0)
	# A column, not a box: one hairline on its left keeps it apart from the slots.
	var tag_sb := UI.box(Color(0, 0, 0, 0), UI.BORDER, 0, 0, 14)
	tag_sb.border_width_left = 1
	tag_sb.shadow_size = 0
	tag_sb.set_corner_radius_all(0)
	tag_sb.content_margin_left = 24
	tag_panel.add_theme_stylebox_override("panel", tag_sb)
	_tags = VBoxContainer.new()
	_tags.add_theme_constant_override("separation", 2)
	var side_col := VBoxContainer.new()
	side_col.add_theme_constant_override("separation", 10)
	tag_panel.add_child(side_col)
	side_col.add_child(_tags)
	side_col.add_child(_heading("Mutations"))
	_muts = VBoxContainer.new()
	_muts.add_theme_constant_override("separation", 8)
	side_col.add_child(_muts)
	side_col.add_child(_heading("Pockets"))
	_pockets = HFlowContainer.new()
	_pockets.add_theme_constant_override("h_separation", 26)
	_pockets.add_theme_constant_override("v_separation", 8)
	side_col.add_child(_pockets)
	_build_box = VBoxContainer.new()
	_build_box.add_theme_constant_override("separation", 4)
	side_col.add_child(_build_box)
	body.add_child(tag_panel)
	# Stash.
	var st := VBoxContainer.new()
	_stash_box = st
	st.visible = fight == null
	st.add_theme_constant_override("separation", 8)
	var st_head := HBoxContainer.new()
	_stash_title = UI.caps("", 15, UI.DIM)
	st_head.add_child(_stash_title)
	var sp2 := Control.new()
	sp2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	st_head.add_child(sp2)
	st_head.add_child(UI.label("Click to equip, or drag to and from a slot", 15, UI.FAINT))
	st.add_child(st_head)
	_stash_row = HBoxContainer.new()
	_stash_row.add_theme_constant_override("separation", 12)
	st.add_child(_stash_row)
	v.add_child(st)


func _refresh() -> void:
	_dirty = false
	if run == null:
		return
	var r := run.get_soldier(_sid)
	if r.is_empty() or r.status != RunSoldier.ACTIVE:
		var sq := run.squad()
		_sid = sq[0].id if not sq.is_empty() else -1
		r = run.get_soldier(_sid)
	if _held >= Loadout.stash(run).size():
		_held = -1
	_supplies.text = "" if fight != null else "%d Supplies" % run.supplies
	_build_squad_bar()
	# Take the old tiles out now: queued for deletion they still count toward the size, and the
	# FitBox would zoom the next soldier out to fit both. Then fit the new content from full size.
	for n in [_col_l, _col_r, _muts, _pockets, _tags, _stash_row, _build_box]:
		for c in n.get_children():
			n.remove_child(c)
			c.queue_free()
	_fit.refit()
	if r.is_empty():
		return
	if fight != null:
		r = _live(r)
	for c in _passive_box.get_children():
		_passive_box.remove_child(c)
		c.queue_free()
	var pas := Passives.of(str(r.kind))
	if not pas.is_empty():
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 10)
		line.add_child(UI.label(str(pas.name), 16, UI.TEXT, "bold"))
		line.add_child(UI.text(str(pas.desc), 16, UI.DIM, 640))
		_passive_box.add_child(line)
	_name.text = UI.short_name(r).to_upper()
	var rank = r.get("prog", {}).get("rank", null) if r.get("prog") is Dictionary else null
	_sub.text = ("%s%s · %s" % ["Rank %d " % int(rank) if rank != null else "", UI.class_name_of(r), _player_name(r.owner)]).to_upper()
	if fight == null and not _can_edit(r):
		_sub.text += "  ·  VIEW ONLY"
	var feeding := _preview_tags()
	for slot in LEFT_SLOTS:
		_col_l.add_child(_slot_tile(r, slot, feeding))
	for slot in RIGHT_SLOTS:
		_col_r.add_child(_slot_tile(r, slot, feeding))
	for slot in MutationData.SLOTS:
		_muts.add_child(_mutation_tile(r, slot))
	_portrait.setup(str(r.kind), UI.player_color(r.owner), int(r.get("infection", 0)))
	var ps := Loadout.pockets(r)
	for i in ps.size():
		_pockets.add_child(_pocket_tile(ps[i]))
	_build_tags(r)
	_build_stash(r)
	_build_summary(r)


## The record as the fight has it: pockets are what is left in the unit's pouches.
func _live(r: Dictionary) -> Dictionary:
	var out: Dictionary = r.duplicate(true)
	for u in fight.units:
		if u.team == Types.Team.PLAYER and int(u.status.get("sid", -1)) == int(r.id) and u.status.has("pockets"):
			var ps: Array = u.status.pockets.duplicate(true)
			for i in ps.size():
				if ps[i] != null and int(ps[i].charges) <= 0:
					ps[i] = null
			Loadout.of(out).pockets = ps
			break
	return out


## Slot tiles on screen, in no particular order (the tests and the drop checks walk them).
func slot_tiles() -> Array:
	return (_col_l.get_children() + _col_r.get_children()).filter(func(c): return c is DropTile)


func _player_name(p: int) -> String:
	if session != null and "player_names" in session and session.player_names is Dictionary and session.player_names.has(p):
		return str(session.player_names[p])
	return "Player %d" % (p + 1)


func _build_squad_bar() -> void:
	for c in _squad_bar.get_children():
		_squad_bar.remove_child(c)
		c.queue_free()
	for r in run.squad():
		var on: bool = r.id == _sid
		var p := PanelContainer.new()
		p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		p.add_theme_stylebox_override("panel", UI.box(UI.HELD if on else UI.PANEL_SOFT, UI.AMBER if on else UI.BORDER, 2 if on else 1, 0, 10))
		p.modulate.a = 1.0 if _can_edit(r) else 0.75
		p.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 10)
		var stripe := ColorRect.new()
		stripe.color = UI.player_color(r.owner)
		stripe.custom_minimum_size = Vector2(4, 42)
		h.add_child(stripe)
		var col := VBoxContainer.new()
		var nr := HBoxContainer.new()
		nr.add_theme_constant_override("separation", 6)
		nr.add_child(UI.caps(UI.short_name(r), 18))
		nr.add_child(UI.caps(UI.class_name_of(r), 13, UI.FAINT))
		col.add_child(nr)
		var vitals := UI.vitals(r)
		col.add_child(vitals)
		var tags := HBoxContainer.new()
		tags.add_theme_constant_override("separation", 4)
		var counts := GearTags.counts(r)
		var ranked := GearTags.ranked(counts)
		for t in ranked.slice(0, 2):
			tags.add_child(UI.tag_chip(t, "%s %d" % [t, counts[t]]))
		if ranked.is_empty():
			tags.add_child(UI.label("No tags yet", 12, UI.FAINT))
		col.add_child(tags)
		h.add_child(col)
		p.add_child(h)
		var sid: int = r.id
		p.gui_input.connect(func(ev: InputEvent) -> void:
			if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
				_sid = sid
				_held = -1
				_preview_id = ""
				UI.play(self, "ui_click")
				_refresh())
		for n in p.find_children("*", "Control", true, false):
			n.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for n in vitals.get_children():
			if n.has_meta(Tips.META):
				n.mouse_filter = Control.MOUSE_FILTER_PASS
		_squad_bar.add_child(p)


# --- Tiles -----------------------------------------------------------------------------

## Tags the previewed item would change, so the slots feeding them can be outlined.
func _preview_tags() -> Array:
	return GearData.tags_of(_preview_id) if _preview_id != "" else []


func _slot_tile(r: Dictionary, slot: String, feeding: Array) -> Control:
	var it = Loadout.item_at(r, slot)
	var t := DropTile.new()
	t.custom_minimum_size = Vector2(0, SLOT_H)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var target_slot := _preview_id != "" and GearData.slots_for(GearData.slot_of(_preview_id)).has(slot)
	var feeds := it != null and GearData.tags_of(it.id).any(func(x): return feeding.has(x))
	var border := UI.BORDER
	var bg := UI.PANEL_SOFT
	if target_slot:
		border = UI.AMBER
		bg = UI.HELD
	elif feeds:
		border = GearData.tag_color(feeding[0])
	if it == null and not target_slot:   # an open slot is an outline, so what is worn stands out
		bg = Color(UI.PANEL_SOFT, 0.25)
		border = Styles.BORDER_SOFT
	var sb := UI.box(bg, border, 2 if target_slot else 1, 0, 10)
	if it != null and GearData.rarity_of(it.id) == "keystone":
		sb.border_color = UI.AMBER if target_slot else UI.rarity_color("keystone")
		sb.set_border_width_all(2)
	t.add_theme_stylebox_override("panel", sb)
	if _preview_id != "" and not target_slot and not feeds:
		t.modulate.a = 0.55
	if it == null:
		t.add_child(_face("", UI.SLOT_ICONS[slot], UI.FAINT, GearData.SLOT_NAMES[slot], "", "", UI.FAINT, []))
	else:
		var extra: Array = GearData.tags_of(it.id).map(func(tg): return UI.tag_chip(tg))
		if slot == "gun":
			extra.append(UI.mag_row(Weapons.mag_for(it.id, str(r.kind)), 12.0))
			t.tooltip_text = "%s\nMagazine: %d rounds\n%s" % [GearData.item_name(it.id), Weapons.mag_for(it.id, str(r.kind)), GearData.desc(it.id)]
		else:
			t.tooltip_text = "%s\n%s" % [_full_name(it), GearData.desc(it.id, int(it.get("oc", 0)))]
		t.add_child(_item_face(it, slot, extra))
		_tag_terms(t, r, GearData.tags_of(it.id))
	var editable := _can_edit(r)
	var sid: int = r.id
	if editable and it != null and slot != "gun":
		t.drag_data = {"from": "slot", "slot": slot, "soldier": sid, "id": it.id}
		t.drag_label = GearData.item_name(it.id)
		t.drag_sub = GearData.SLOT_NAMES[slot]
	t.can_drop = func(d) -> bool:
		return editable and d is Dictionary and d.get("from") == "stash" and GearData.slots_for(GearData.slot_of(d.id)).has(slot) \
			and _can_hold(r, str(d.id))
	t.dropped = func(d) -> void: _equip_from_stash(int(d.index))
	t.drop_hover = func(d, on: bool) -> void:
		if on and d is Dictionary and d.get("from") == "stash":
			_show_toast(_swap_text(r, str(d.id)))
	t.clicked = func() -> void:
		if editable and _held >= 0 and GearData.slots_for(GearData.slot_of(Loadout.stash(run)[_held].id)).has(slot) \
				and _can_hold(r, str(Loadout.stash(run)[_held].id)):
			_equip_from_stash(_held)
	t.drag_state = func(on: bool, d) -> void: _set_preview(d.get("id", "") if on and d is Dictionary and d.get("from") == "stash" else "")
	return t


## What every tile shows: the art at the left, then the slot (with a note at the far end), the name
## and a row of small parts (tags, a magazine). An open slot has only its glyph and the slot name.
func _face(art: String, glyph: String, col: Color, slot: String, title: String, note: String, note_col: Color, extra: Array, art_w := 92.0) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	var pic := TileArt.new()
	pic.art = art
	pic.glyph = glyph
	pic.color = col
	pic.custom_minimum_size = Vector2(art_w, 0)
	h.add_child(pic)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	if title == "":
		v.add_child(UI.caps(slot, 16, UI.FAINT))
	else:
		var head := HBoxContainer.new()
		var cap := UI.caps(slot, 13, UI.FAINT)
		cap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		head.add_child(cap)
		head.add_child(UI.caps(note, 13, note_col))
		v.add_child(head)
		v.add_child(UI.wrap(UI.caps(title, 20), 150))
	if not extra.is_empty():
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		for e in extra:
			row.add_child(e)
		v.add_child(row)
	for n in h.find_children("*", "Control", true, false):
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return h


func _item_face(it: Dictionary, slot: String, extra: Array) -> Control:
	var rar := UI.rarity_color(GearData.rarity_of(it.id))
	return _face("items/" + str(it.id), UI.SLOT_ICONS.get(slot, "gadget"), rar, GearData.SLOT_NAMES[slot], GearData.item_name(it.id), _rarity_text(it), rar, extra)


## The overclock's name for a tile header, else the item's rarity.
func _rarity_text(it: Dictionary) -> String:
	var oc := Overclock.branch_name(it.id, int(it.get("oc", 0)))
	return oc if oc != "" else GearData.RARITY_NAMES.get(GearData.rarity_of(it.id), "")


func _full_name(it: Dictionary) -> String:
	var oc := Overclock.branch_name(it.id, int(it.get("oc", 0)))
	return GearData.item_name(it.id) + (" · " + oc if oc != "" else "")


## Can this soldier take `id` into their hands? Only melee classes are picky (see Weapons.can_carry).
func _can_hold(r: Dictionary, id: String) -> bool:
	return not Weapons.is_item(id) or Weapons.can_carry(str(r.get("kind", "")), id)


## A pocket: the item's art, its name and how many are left. No box, they are small things.
func _pocket_tile(p) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	var pic := TileArt.new()
	pic.custom_minimum_size = Vector2(40, 44)
	pic.glyph = "consumable"
	pic.color = UI.FAINT
	h.add_child(pic)
	if p == null:
		h.add_child(UI.caps("Open", 16, UI.FAINT))
	else:
		pic.art = "items/" + str(p.id)
		pic.color = UI.TEXT
		h.add_child(UI.caps(GearData.item_name(p.id), 16))
		h.add_child(UI.mono("×%d" % int(p.charges), 16, UI.DIM))
		h.tooltip_text = GearData.desc(p.id)
	for n in h.get_children():
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
		n.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.mouse_filter = Control.MOUSE_FILTER_PASS
	Tips.term(h, "pocket")
	return h


## Hover card for a gear tile: the item text, then its tag with this soldier's count.
func _tag_terms(t: Control, r: Dictionary, tags: Array) -> void:
	if tags.is_empty():
		return
	var tag := str(tags[0])
	Tips.terms(t, tags.map(func(x): return "tag_" + str(x).to_lower()),
		{"count": GearTags.counts(r).get(tag, 0), "color": GearData.tag_color(tag)})


## The build at a glance: what the soldier wears in each role, then the statuses their gear makes and reads.
func _build_tags(r: Dictionary) -> void:
	_tags.add_child(UI.caps("Build", 15, UI.DIM))
	var by := BuildRead.by_role(r)
	var new_role := GearData.role_of(_preview_id)
	for role in GearData.ROLES:
		_tags.add_child(_role_row(role, by[role], _preview_id if role == new_role else ""))
	var have := GearTags.links(r)
	_tags.add_child(_link_line("Makes", have.makes, "makes"))
	_tags.add_child(_link_line("Reads", have.takes, "takes"))


## One role: its glyph and name, then the items doing that job. `preview` is the item being looked at.
func _role_row(role: String, ids: Array, preview: String) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	h.custom_minimum_size.y = 32
	var head := RoleMark.labelled(role, UI.TEXT if not ids.is_empty() or preview != "" else UI.FAINT)
	head.custom_minimum_size.x = 104
	h.add_child(head)
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 12)
	flow.add_theme_constant_override("v_separation", 0)
	flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	flow.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for id in ids:
		if id != preview:
			flow.add_child(UI.caps(GearData.item_name(id), 15, GearData.tag_color(GearData.ITEMS[id].tag)))
	if preview != "":
		flow.add_child(UI.caps(GearData.item_name(preview), 15, UI.AMBER))
	h.add_child(flow)
	return h


func _link_line(title: String, links: Array, side: String) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	var cap := UI.caps(title, 14, UI.FAINT)
	cap.custom_minimum_size.x = 104
	h.add_child(cap)
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 12)
	flow.add_theme_constant_override("v_separation", 0)
	flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var coming: Array = GearData.get_item(_preview_id).get(side, []) if _preview_id != "" else []
	for l in BuildRead.shown(links + coming):
		flow.add_child(UI.caps(BuildRead.link_name(l), 15, BuildRead.link_color(l) if links.has(l) else UI.AMBER))
	if flow.get_child_count() == 0:
		flow.add_child(UI.caps("Nothing yet", 15, UI.FAINT))
	h.add_child(flow)
	return h


func _build_summary(_r: Dictionary) -> void:
	var d: Array = run.modifiers.get("doctrines", [])
	if not d.is_empty():
		var names := d.map(func(id): return GearData.DOCTRINES.get(id, {}).get("name", id))
		_build_box.add_child(UI.caps("Squad Doctrines", 15, UI.DIM))
		_build_box.add_child(UI.label(", ".join(names), 16, UI.TEXT))


## One mutation slot: the tier it wakes at, and what grows (or is bolted on) there. Bright while
## it is awake, dim while it sleeps.
func _mutation_tile(r: Dictionary, slot: String) -> Control:
	var id := str(r.get("prog", {}).get("mutations", {}).get(slot, "")) if r.get("prog") is Dictionary else ""
	var machine := MutationData.is_machine(id)
	var awake := id != "" and Infection.tier(int(r.get("infection", 0))) >= MutationData.awake_at(id)
	var col := UI.FAINT if id == "" else (Styles.STEEL if machine else (UI.TEAL if awake else Styles.TEAL_DIM))
	var t := PanelContainer.new()
	t.custom_minimum_size = Vector2(0, MUT_H)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var worn := id != ""
	t.add_theme_stylebox_override("panel", UI.box(UI.PANEL_SOFT if worn else Color(UI.PANEL_SOFT, 0.25), UI.BORDER if worn else Styles.BORDER_SOFT, 1, 0, 8))
	t.add_child(_face("", MutationBrief.mutation(id).icon if worn else "mutation", col, slot, MutationData.get_def(id).name if worn else "",
		"Machine" if machine else ("Awake" if awake else "Asleep"), col, [], 56.0))
	if id != "":
		t.tooltip_text = "%s\n%s Drawback: %s" % [MutationData.get_def(id).name, MutationData.get_def(id).desc, MutationData.get_def(id).drawback]
	Tips.term(t, "machine_part" if machine else "mutation", {"value": int(r.get("infection", 0))})
	return t


func _build_stash(r: Dictionary) -> void:
	var st := Loadout.stash(run)
	_stash_title.text = "SHARED STASH  %d / %d" % [st.size(), GearData.STASH_SIZE]
	var editable := _can_edit(r)
	for i in GearData.STASH_SIZE:
		var t := DropTile.new()
		t.custom_minimum_size = Vector2(0, SLOT_H)
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if i < st.size():
			var it: Dictionary = st[i]
			var held := i == _held
			t.add_theme_stylebox_override("panel", UI.box(UI.HELD if held else UI.PANEL_SOFT, UI.AMBER if held else UI.BORDER, 2 if held else 1, 0, 10))
			t.add_child(_item_face(it, GearData.slot_of(it.id), GearData.tags_of(it.id).map(func(tg): return UI.tag_chip(tg))))
			t.tooltip_text = "%s\n%s" % [_full_name(it), GearData.desc(it.id, int(it.get("oc", 0)))]
			# The stash is shared: viewing a teammate's soldier you can still pick from it. A click
			# equips straight onto the soldier on screen (the old item swaps into the stash); from a
			# teammate's view it jumps to one of your own soldiers with the item held. A drag also works,
			# on your own soldiers only (switching would rebuild the screen under it).
			var mine := _editable_soldiers()
			if editable or not mine.is_empty():
				var idx := i
				var normal := UI.box(UI.HELD if held else UI.PANEL_SOFT, UI.AMBER if held else UI.BORDER, 2 if held else 1, 0, 10)
				var lit := UI.box(UI.HELD, UI.AMBER, 2, 0, 10)
				if editable:
					t.drag_data = {"from": "stash", "index": i, "id": it.id}
					t.drag_label = GearData.item_name(it.id)
					t.drag_sub = GearData.SLOT_NAMES[GearData.slot_of(it.id)]
				t.clicked = func() -> void:
					UI.play(self, "ui_click")
					if editable:
						_equip_from_stash(idx)
						return
					_sid = mine[0].id
					_held = idx
					_preview_id = st[idx].id
					_refresh()
				t.hovered = func(on: bool) -> void:
					t.add_theme_stylebox_override("panel", lit if on else normal)
					if _held == -1:
						_set_preview(it.id if on else "")
				t.drag_state = func(on: bool, d) -> void: _set_preview(it.id if on else "")
				var who: Dictionary = r if editable else run.get_soldier(mine[0].id)
				var card := {"kind": "gear", "id": it.id, "oc": int(it.get("oc", 0))}
				Tips.compare(t, func() -> Dictionary: return GearCompare.compare(run, who, card), UI.player_color(who.owner),
					"Click to equip on %s." % UI.short_name(who))
		else:
			t.add_theme_stylebox_override("panel", UI.box(Color(UI.PANEL_SOFT, 0.25), Styles.BORDER_SOFT, 1, 0, 10))
		t.can_drop = func(d) -> bool:
			return editable and d is Dictionary and d.get("from") == "slot" and st.size() < GearData.STASH_SIZE
		t.dropped = func(d) -> void: _unequip(str(d.slot))
		t.drop_hover = func(d, on: bool) -> void:
			if on and d is Dictionary and d.get("from") == "slot":
				_show_toast("%s goes to the stash." % GearData.item_name(str(d.id)))
		_stash_row.add_child(t)


# --- Actions ---------------------------------------------------------------------------

func _set_preview(id: String) -> void:
	if id == _preview_id:
		return
	_preview_id = id
	_queue_refresh()


func _submit(a: Dictionary) -> void:
	var err := RunRules.validate(run, a)
	if err != "":
		_show_toast(err)
		UI.play(self, "ui_deny")
		return
	UI.play(self, "ui_confirm")
	session.submit_run(a)


## What dropping stash item `id` on `r` does, for the toast while you hover a slot.
func _swap_text(r: Dictionary, id: String) -> String:
	var pv := Loadout.preview_equip(r, id)
	match pv.mode:
		"replace":
			return "%s replaces %s, which goes to the stash." % [GearData.item_name(id), GearData.item_name(pv.old.id)]
		"stash":
			return "%s already wears one." % UI.short_name(r)
	return "Equip %s on %s." % [GearData.item_name(id), UI.short_name(r)]


func _equip_from_stash(index: int) -> void:
	var r := run.get_soldier(_sid)
	var it: Dictionary = Loadout.stash(run)[index]
	var pv := Loadout.preview_equip(r, it.id)
	var msg := "%s equipped on %s" % [GearData.item_name(it.id), UI.short_name(r)]
	if pv.mode == "replace":
		msg += "; %s went to the stash" % GearData.item_name(pv.old.id)
	elif pv.mode == "stash":
		_show_toast(_swap_text(r, it.id))
		return
	_held = -1
	_preview_id = ""
	_submit({"type": "gear_stash_take", "player": run.controller_of(r), "soldier": _sid, "index": index})
	_show_toast(msg)


func _unequip(slot: String) -> void:
	var r := run.get_soldier(_sid)
	_preview_id = ""
	_submit({"type": "gear_unequip", "player": run.controller_of(r), "soldier": _sid, "slot": slot})


func _show_toast(text: String) -> void:
	if _toast == null:
		return
	_toast.text = text
	_toast.modulate.a = 1.0
	var tw := _toast.create_tween()
	tw.tween_interval(2.5)
	tw.tween_property(_toast, "modulate:a", 0.0, 0.6)


func _close() -> void:
	UI.play(self, "ui_click")
	closed.emit()
	hide()


func _unhandled_key_input(ev: InputEvent) -> void:
	if visible and ev.pressed and not ev.echo and ev.keycode == KEY_ESCAPE:
		_close()
		get_viewport().set_input_as_handled()


## A tile's picture: generated item art tinted in its rarity colour, or a UI glyph.
class TileArt:
	extends Control

	var art := ""
	var glyph := ""
	var color := Color.WHITE

	func _draw() -> void:
		if art != "" and IconArt.draw(self, art, Rect2(Vector2.ZERO, size), color):
			return
		var px := minf(minf(size.x, size.y), 40.0)
		Icons.draw(self, glyph, Rect2((size - Vector2(px, px)) * 0.5, Vector2(px, px)), color, 2.0)


## A panel that can be dragged from and dropped onto, wired with callables.
class DropTile:
	extends PanelContainer

	const UIS := preload("res://ui/gear/gear_ui.gd")

	var drag_data: Variant = null
	var drag_label := ""
	var drag_sub := ""
	var can_drop: Callable
	var dropped: Callable
	var clicked: Callable
	var hovered: Callable
	var drag_state: Callable
	var drop_hover: Callable   # (data, on): what dropping here would do, while something is dragged over it

	var _saved_box: StyleBox
	var _had_box := false
	var _marked := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		if drag_data != null or clicked.is_valid():
			mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		mouse_entered.connect(func() -> void:
			if hovered.is_valid():
				hovered.call(true)
			_drag_hover(true))
		mouse_exited.connect(func() -> void:
			if hovered.is_valid():
				hovered.call(false)
			_drag_hover(false))
		# Tiles rebuilt mid-drag (the tag strip previews while you carry) pick the drag up here.
		if is_inside_tree() and get_viewport().gui_is_dragging():
			_mark_drag(get_viewport().gui_get_drag_data())

	func _gui_input(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and not ev.pressed and clicked.is_valid():
			clicked.call()

	func _get_drag_data(_at: Vector2) -> Variant:
		if drag_data == null:
			return null
		# The card follows the cursor, tilted and lifted.
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", UIS.box(UIS.HELD, UIS.AMBER, 2, 0, 10))
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 2)
		if drag_sub != "":
			v.add_child(UIS.label(drag_sub.to_upper(), 11, UIS.AMBER, "mono"))
		v.add_child(UIS.caps(drag_label, 20))
		p.add_child(v)
		p.custom_minimum_size = Vector2(190, 0)
		p.rotation_degrees = -4
		p.pivot_offset = Vector2(20, 20)
		var holder := Control.new()
		holder.add_child(p)
		p.position = Vector2(-60, -24)
		set_drag_preview(holder)
		modulate.a = 0.4
		if drag_state.is_valid():
			drag_state.call(true, drag_data)
		return drag_data

	func _notification(what: int) -> void:
		if what == NOTIFICATION_DRAG_BEGIN:
			_mark_drag(get_viewport().gui_get_drag_data())
		elif what == NOTIFICATION_DRAG_END:
			_unmark_drag()
			modulate.a = 1.0
			if drag_data != null and drag_state.is_valid() and is_inside_tree():
				drag_state.call(false, drag_data)

	## While something is dragged: the tile it came from is dimmed, tiles it can land on are
	## framed amber, and tiles that can't take it fade back.
	func _mark_drag(data: Variant) -> void:
		if _marked or data == null:
			return
		if drag_data != null and drag_data == data:
			modulate.a = 0.4
			return
		if not can_drop.is_valid():
			return
		_marked = true
		if can_drop.call(data):
			_had_box = has_theme_stylebox_override("panel")
			_saved_box = get_theme_stylebox("panel")
			add_theme_stylebox_override("panel", UIS.box(Color(UIS.AMBER, 0.10), UIS.AMBER, 2, 0, 10))
		else:
			modulate.a = 0.45

	func _unmark_drag() -> void:
		if not _marked:
			return
		_marked = false
		modulate.a = 1.0
		if _saved_box != null:
			if _had_box:
				add_theme_stylebox_override("panel", _saved_box)
			else:
				remove_theme_stylebox_override("panel")
			_saved_box = null

	func _drag_hover(on: bool) -> void:
		if not is_inside_tree() or not get_viewport().gui_is_dragging() or not _marked or _saved_box == null:
			return
		var data = get_viewport().gui_get_drag_data()
		add_theme_stylebox_override("panel", UIS.box(UIS.HELD if on else Color(UIS.AMBER, 0.10), UIS.AMBER, 3 if on else 2, 0, 10))
		if drop_hover.is_valid():
			drop_hover.call(data, on)

	func _can_drop_data(_at: Vector2, data: Variant) -> bool:
		return can_drop.is_valid() and can_drop.call(data)

	func _drop_data(_at: Vector2, data: Variant) -> void:
		if dropped.is_valid():
			dropped.call(data)

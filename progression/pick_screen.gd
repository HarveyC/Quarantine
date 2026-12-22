extends PanelContainer
## Rank-up overclocks and mutation offers, hosted inside the reward screen, the depot (Armorer)
## and the hospital (Train). One soldier at a time: a strip of portraits along the top for every
## local soldier with something waiting (a solo player picks for all four), the chosen soldier's
## rank, stats and Infection on the left, and their cards beside it, the same GearCards the reward
## screen deals. Picking works the same way too: choose a card (1-3), then Take (Enter) or Skip (S).
## Sends prog_* run actions through session.submit_run. Amber = something to click,
## teal = Infection, a player-colour ring marks whose soldier it is.

const Styles := preload("res://ui/styles.gd")
const W := preload("res://ui/widgets.gd")
const Feel := preload("res://ui/ui_feel.gd")
const Tips := preload("res://ui/tips/tips.gd")
const Icons := preload("res://ui/icons.gd")
const UI := preload("res://ui/gear/gear_ui.gd")
const GearCard := preload("res://ui/gear/gear_card.gd")

const HERO_W := 330.0
const MAX_W := 1380.0

var run: RunState
var session
var _list: VBoxContainer
var _fit: W.FitBox
## The soldier whose cards are on screen.
var _sel := -1
var _portrait: W.Portrait
var _inf_bar: W.InfBar
var _inf_num: Label
## The cards on screen, what each one submits, and the chosen one (-1 = none yet).
var _cards: Array = []
var _acts: Array = []
var _card := -1
## The buttons under the cards; a host may add its own (the reward screen puts Loadout there).
var bar: HBoxContainer
var _skip: Button
var _take: Button


func setup(p_run: RunState, p_session) -> void:
	run = p_run
	session = p_session
	theme = Styles.make_theme()
	add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	_fit = W.FitBox.new()   # menus never scroll
	_fit.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(_fit)
	var page := Styles.vbox(18)
	_fit.add_child(page)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_list.alignment = BoxContainer.ALIGNMENT_CENTER
	_list.add_theme_constant_override("separation", 22)
	page.add_child(_list)
	bar = Styles.hbox(16)
	bar.alignment = BoxContainer.ALIGNMENT_CENTER
	_skip = UI.button("SKIP", false, "S")
	_skip.pressed.connect(skip)
	bar.add_child(_skip)
	_take = UI.button("TAKE", true, "Enter")
	_take.custom_minimum_size.x = 300
	_take.pressed.connect(take)
	bar.add_child(_take)
	page.add_child(bar)
	if run.has_signal("event"):
		run.event.connect(func(_ev): rebuild())
	rebuild()


func _players() -> Array:
	if session != null and session.has_method("local_players"):
		return session.local_players()
	return run.players


## [[player, record]] for every local soldier with a pick or offer waiting.
func _waiting() -> Array:
	var out := []
	for p in _players():
		for r in run.soldiers_of(p):
			if Progression.pending_picks(r) > 0 or not r.prog.get("offers", []).is_empty():
				out.append([p, r])
	return out


func rebuild() -> void:
	if _list == null:
		return
	# Out of the tree now, not at the end of the frame, so the old cards don't count toward
	# the reward screen's FitBox size for a frame.
	for c in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	_portrait = null
	_cards.clear()
	_acts.clear()
	_card = -1
	var waiting := _waiting()
	_skip.visible = not waiting.is_empty()
	_take.visible = not waiting.is_empty()
	if waiting.is_empty():
		_list.add_child(Styles.caps("No rank-ups waiting", 18, Styles.MUTED))
		return
	var cur: Array = waiting[0]
	for w in waiting:
		if w[1].id == _sel:
			cur = w
	_sel = cur[1].id
	if waiting.size() > 1:
		_list.add_child(_strip(waiting))
	var intro := Signatures.intro_for(cur[1]) if Progression.pending_picks(cur[1]) > 0 else ""
	if intro != "":
		var rcap := CenterBox.new(MAX_W)
		rcap.add_child(_reveal(intro))
		_list.add_child(rcap)
	var main := Styles.hbox(26)
	main.alignment = BoxContainer.ALIGNMENT_CENTER
	main.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	main.add_child(_hero(cur[0], cur[1]))
	_deal(main, cur[0], cur[1])
	_list.add_child(main)
	_update_take()
	# Each soldier's cards are new content: fit them from full size.
	_fit.refit()
	if is_inside_tree():
		Feel.deal(_cards, 0.06)


# ------------------------------------------------------------------ soldier strip

## Every waiting soldier as a portrait tab; the one on screen is lit.
func _strip(waiting: Array) -> Control:
	var h := Styles.hbox(10)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	for w in waiting:
		var r: Dictionary = w[1]
		var on: bool = r.id == _sel
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.toggle_mode = true
		b.button_pressed = on
		Styles.style_button(b, "ghost", 10)
		if on:   # lit like the reward screen's tabs: the amber fill is kept for the one button to press
			for state in ["normal", "hover", "pressed", "hover_pressed"]:
				b.add_theme_stylebox_override(state, UI.box(UI.HELD, UI.AMBER, 2))
		var row := Styles.hbox(10)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
		var por := W.Portrait.new(52)
		por.setup(r.kind, Styles.player_color(w[0]), int(r.get("infection", 0)), on)
		row.add_child(por)
		var names := Styles.vbox(0)
		names.alignment = BoxContainer.ALIGNMENT_CENTER
		names.add_child(Styles.caps(str(r.get("name", "")), 18, Styles.TEXT))
		var mut := Progression.pending_picks(r) == 0
		names.add_child(Styles.caps("Mutation" if mut else "Rank %d" % int(r.prog.get("rank", 1)), 14,
			Styles.TEAL if mut else Styles.AMBER))
		row.add_child(names)
		b.add_child(row)
		b.custom_minimum_size = Vector2(0, 64)
		row.minimum_size_changed.connect(func() -> void:
			b.custom_minimum_size = Vector2(row.get_combined_minimum_size().x + 26, maxf(64.0, row.get_combined_minimum_size().y + 12)))
		b.custom_minimum_size.x = row.get_combined_minimum_size().x + 26
		var sid: int = r.id
		b.pressed.connect(func() -> void:
			Feel.sound("pick")
			_sel = sid
			rebuild())
		h.add_child(b)
	return h


# ------------------------------------------------------------------ the soldier

## Portrait, name and class, the rank badge and what the promotion gave, stats and Infection.
func _hero(p: int, r: Dictionary) -> Control:
	var pcol := Styles.player_color(p)
	# Straight on the backdrop: the cards are the only boxes on this screen.
	var info := Styles.vbox(26)
	info.custom_minimum_size = Vector2(HERO_W, 0)
	info.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var head := Styles.hbox(14)
	var inf := int(r.get("infection", 0))
	_portrait = W.Portrait.new(116)
	_portrait.setup(r.kind, pcol, inf, true)
	head.add_child(_portrait)
	var names := Styles.vbox(2)
	names.alignment = BoxContainer.ALIGNMENT_CENTER
	names.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var nm := Styles.caps(str(r.get("name", "")), 30)
	Styles.fit_width(nm, HERO_W - 180)
	names.add_child(nm)
	var cls := Styles.caps(UnitData.SOLDIERS.get(r.kind, {}).get("name", r.kind), 18, Styles.DIM)
	Tips.soldier_class(cls, r.kind)
	names.add_child(cls)
	head.add_child(names)
	info.add_child(head)
	var picks := Progression.pending_picks(r)
	if picks > 0:
		info.add_child(_rank_row(r, picks))
	else:
		var g := Styles.hbox(10)
		g.add_child(W.Icon.new("mutation", Styles.TEAL, 52, 2.0))
		var gv := Styles.vbox(0)
		gv.alignment = BoxContainer.ALIGNMENT_CENTER
		gv.add_child(Styles.caps("Graft a mutation", 22, Styles.TEAL))
		g.add_child(gv)
		info.add_child(g)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 20)
	var st := _stats(r)
	for k in ["max_hp", "aim", "mobility", "defense"]:
		var t := StatTile.new(k, st[k])
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		grid.add_child(t)
	info.add_child(grid)
	var ir := Styles.hbox(8)
	ir.add_child(W.Icon.new("infection", Styles.TEAL, 22, 1.9))
	_inf_bar = W.InfBar.new(9.0)
	_inf_bar.set_value(inf)
	_inf_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_inf_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ir.add_child(_inf_bar)
	_inf_num = Styles.mono("%d" % inf, 19, Styles.TEAL)
	ir.add_child(_inf_num)
	Tips.term(ir, "infection")
	info.add_child(ir)
	return info


## The rank badge with pips toward max rank, and what this pick is: a promotion (+1 max HP
## already earned) or a bonus pick from a reward card.
func _rank_row(r: Dictionary, picks: int) -> Control:
	var rank := int(r.prog.get("rank", 1))
	var row := Styles.hbox(12)
	var badge := RankBadge.new(rank)
	Tips.term(badge, "rank")
	row.add_child(badge)
	var v := Styles.vbox(5)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var promoted := int(r.prog.get("picks", 0)) > 0
	v.add_child(Styles.caps("Promoted" if promoted else "Overclock", 22, Styles.AMBER))
	var pips := W.Pips.new(Vector2(22, 8))
	pips.set_values(Progression.MAX_RANK, rank, 0, Styles.AMBER)
	v.add_child(pips)
	var chips := Styles.hbox(14)
	if promoted and rank > 1:
		chips.add_child(Styles.caps("+1 max HP", 15, Styles.HP))
	if picks > 1:
		chips.add_child(Styles.caps("%d picks" % picks, 15, Styles.AMBER))
	v.add_child(chips)
	row.add_child(v)
	return row


## Max HP with rank, aim and mobility, as the soldier spawns.
func _stats(r: Dictionary) -> Dictionary:
	var base: Dictionary = UnitData.SOLDIERS.get(r.kind, {})
	return {"max_hp": Progression.max_hp(r.kind, r.prog), "aim": int(base.get("aim", 0)),
		"mobility": int(base.get("mobility", 0)), "defense": 0}


## Shows where a mutation would leave the soldier's Infection (-1 = back to now).
func _preview_inf(to: int) -> void:
	if _portrait == null or not is_instance_valid(_portrait):
		return
	_portrait.preview = to
	_portrait.queue_redraw()
	_inf_bar.set_value(_portrait.infection, to)
	_inf_num.text = "%d" % (to if to >= 0 else _portrait.infection)


# ------------------------------------------------------------------ new ability

## The soldier's signature ability, shown the first time they reach the unlock rank: its icon,
## name, how fast it recharges (one ready pip, then the dim ones it takes to come back), its
## rules and the gear tags it counts as.
func _reveal(id: String) -> Control:
	var def: Dictionary = ClassAbilities.ABILITIES[id]
	var row := Styles.hbox(22)
	var disc := W.Icon.new(Icons.ABILITY_ICON.get(id, "ability"), Styles.AMBER, 84, 2.4)
	disc.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(disc)
	var body := Styles.vbox(6)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.alignment = BoxContainer.ALIGNMENT_CENTER
	var top := Styles.hbox(14)
	top.add_child(Styles.caps(str(def.name), 30, Styles.AMBER))
	var cd := int(def.cooldown)
	var pips := W.Pips.new(Vector2(22, 8))
	pips.set_values(cd, 1, 0, Styles.AMBER)
	pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(pips)
	var cdl := Styles.caps("Cooldown %d" % cd, 15, Styles.DIM)
	Tips.term(cdl, "cooldown")
	top.add_child(cdl)
	body.add_child(top)
	body.add_child(Tips.text(str(def.desc), 17, Styles.TEXT, MAX_W - 220.0))
	var tags := Styles.hbox(14)
	for tag in Signatures.TAGS[id]:
		var tl := Styles.caps(str(tag), 16, GearData.tag_color(str(tag)))
		Tips.term(tl, "tag_" + str(tag).to_lower())
		tags.add_child(tl)
	body.add_child(tags)
	row.add_child(body)
	return row


# ------------------------------------------------------------------ cards

## Deals the soldier's cards into `row`: overclocks for the gear they carry, or a mutation offer.
func _deal(row: Container, p: int, r: Dictionary) -> void:
	var inf := int(r.get("infection", 0))
	if Progression.pending_picks(r) > 0:
		for key in Progression.overclock_offer(run, r):
			_add_card(row, r, {"kind": "overclock", "item": Overclock.item_of(key), "oc": Overclock.branch_of(key)},
				{"type": "prog_overclock", "player": p, "sid": r.id, "key": key}, -1)
		_skip.set_meta("act", {"type": "prog_skip_pick", "player": p, "sid": r.id})
	else:
		for id in r.prog.offers[0].cards:
			var c := Progression.mutation_card_for(id)
			_add_card(row, r, c, {"type": "prog_graft", "player": p, "sid": r.id, "mutation": id}, mini(100, inf + int(c.graft)))
		_skip.set_meta("act", {"type": "prog_skip_offer", "player": p, "sid": r.id})


## `inf_to` is the Infection taking the card would leave, shown on the soldier while it's hovered
## or chosen (-1 = none).
func _add_card(row: Container, r: Dictionary, card: Dictionary, act: Dictionary, inf_to: int) -> void:
	var c: GearCard = GearCard.new()
	var i := _cards.size()
	c.setup(card, r, i)
	c.set_meta("inf_to", inf_to)
	c.pressed.connect(choose.bind(i))
	c.mouse_entered.connect(_preview_inf.bind(inf_to))
	c.mouse_exited.connect(func() -> void: _preview_inf(_cards[_card].get_meta("inf_to") if _card >= 0 else -1))
	_cards.append(c)
	_acts.append(act)
	c.size_flags_vertical = Control.SIZE_FILL   # all as tall as the tallest
	row.add_child(c)


func choose(i: int) -> void:
	if i < 0 or i >= _cards.size():
		return
	_card = i
	UI.play(self, "ui_click")
	for j in _cards.size():
		_cards[j].set_selected(j == i)
	_preview_inf(_cards[i].get_meta("inf_to"))
	_update_take()


func take() -> void:
	if _card < 0 or _take.disabled:
		return
	Feel.sound("pick")
	_submit(_acts[_card])


func skip() -> void:
	if _skip.visible:
		_submit(_skip.get_meta("act"))


func _update_take() -> void:
	if _card < 0:
		UI.set_button(_take, "PICK A CARD", "1-%d" % maxi(1, _cards.size()), false)
	else:
		UI.set_button(_take, ("Take %s" % _cards[_card].title()).to_upper(), "Enter")


func _unhandled_key_input(ev: InputEvent) -> void:
	if not ev.pressed or ev.echo or _cards.is_empty() or not is_visible_in_tree() \
			or get_tree().get_first_node_in_group("loadout_overlay") != null:
		return
	match ev.keycode:
		KEY_1, KEY_2, KEY_3, KEY_4:
			choose(ev.keycode - KEY_1)
		KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
			take()
		KEY_S:
			skip()
		KEY_TAB:
			var ids := _waiting().map(func(w): return w[1].id)
			if ids.size() < 2:
				return
			_sel = ids[(ids.find(_sel) + 1) % ids.size()]
			rebuild()
		_:
			return
	get_viewport().set_input_as_handled()


## Lays its one child out centred, as wide as it can be up to `max_w`.
class CenterBox extends Container:
	var max_w := 0.0

	func _init(w: float) -> void:
		max_w = w
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _get_minimum_size() -> Vector2:
		var m := Vector2.ZERO
		for c in get_children():
			if c is Control:
				m = m.max((c as Control).get_combined_minimum_size())
		return m

	func _notification(what: int) -> void:
		if what == NOTIFICATION_SORT_CHILDREN:
			for c in get_children():
				if c is Control:
					var w := maxf(minf(size.x, max_w), (c as Control).get_combined_minimum_size().x)
					fit_child_in_rect(c, Rect2((size.x - w) * 0.5, 0, w, size.y))


## The rank as a big numeral in a glowing amber disc.
class RankBadge extends PanelContainer:
	const Styles := preload("res://ui/styles.gd")

	func _init(rank: int) -> void:
		var sb := Styles.glow_box(Color(Styles.AMBER, 0.14), Styles.AMBER, Color(Styles.AMBER, 0.35), 10, 46)
		sb.content_margin_left = 6
		sb.content_margin_right = 6
		add_theme_stylebox_override("panel", sb)
		custom_minimum_size = Vector2(92, 92)
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mouse_filter = Control.MOUSE_FILTER_PASS
		var v := VBoxContainer.new()
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		v.add_theme_constant_override("separation", -2)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var cap := Styles.caps("Rank", 12, Styles.AMBER_LIGHT)
		cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(cap)
		var n := Styles.display(str(rank), 40, Styles.AMBER)
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(n)
		add_child(v)


## One soldier stat: icon, big value, label.
class StatTile extends HBoxContainer:
	const Styles := preload("res://ui/styles.gd")
	const W := preload("res://ui/widgets.gd")
	const INFO := {"max_hp": ["health", "Max HP", Styles.HP], "aim": ["shoot", "Aim", Styles.TEXT],
		"mobility": ["move", "Move", Styles.TEXT], "defense": ["armor", "Defense", Styles.TEXT]}

	func _init(key: String, v: int) -> void:
		add_theme_constant_override("separation", 10)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var info: Array = INFO[key]
		var ic := W.Icon.new(info[0], info[2], 30, 2.0)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		add_child(ic)
		var col := Styles.vbox(-3)
		var top := Styles.hbox(4)
		top.add_child(Styles.mono(str(v), 28, Styles.TEXT))
		col.add_child(top)
		col.add_child(Styles.caps(info[1], 13, Styles.DIM))
		add_child(col)



func _submit(action: Dictionary) -> void:
	if session != null and session.has_method("submit_run"):
		session.submit_run(action)
	else:
		RunRules.apply(run, action)
	rebuild()

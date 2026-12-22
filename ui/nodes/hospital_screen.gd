extends "res://ui/nodes/node_screen.gd"
## Field hospital: one card per soldier with their HP pips, Infection bar, mutations and gear,
## and the treatments as icon tiles (cost on each tile, details on hover): the four basics,
## plus Refit and Amputate when grafts are open to that soldier. Hovering a
## treatment previews it on the card. Each player treats their own soldiers; one treatment each.

const Icons := preload("res://ui/icons.gd")
const SoldierCard := preload("res://ui/nodes/soldier_card.gd")
const GraftFigure := preload("res://ui/graft_figure.gd")
## The glossary card each treatment tile opens.
const TERMS := {"patch": "patch_up", "purge": "purge", "train": "train", "cure": "full_cure", "refit": "refit", "amputate": "amputate"}
const ICON_COLORS := {"patch": NodeUi.HEALTH, "purge": NodeUi.TEAL, "train": NodeUi.AMBER, "cure": NodeUi.TEAL,
	"refit": GraftFigure.STEEL, "amputate": GraftFigure.STEEL}


## Trained soldiers of ours whose overclock is still waiting: the pick opens at once, here.
func _training_pending() -> bool:
	if not RunHooks.has("Progression", "pending_picks") or not RunHooks.has("Progression", "pick_screen"):
		return false
	for rec in RunAccess.active_soldiers(run):
		if ns().treated.get(rec.id, "") == "train" and rec.owner in local_players() \
				and RunHooks.call_static("Progression", "pending_picks", [rec], 0) > 0:
			return true
	return false


func _build(into: VBoxContainer) -> void:
	set_scene("hospital", NodeUi.HEALTH, Vector2(0.75, 0.45), 0.16)
	if _training_pending():
		into.add_child(header("Field hospital · Act %d" % run.act, "Training: pick an overclock", NodeUi.AMBER, wallet(), "train"))
		var ctl: Control = RunHooks.call_static("Progression", "pick_screen").new()
		ctl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ctl.size_flags_vertical = Control.SIZE_EXPAND_FILL
		ctl.custom_minimum_size = Vector2(0, 560)
		into.add_child(ctl)
		ctl.setup(run, session)
		if is_inside_tree():
			Feel.sound("open")
		return
	into.add_child(header("Field hospital · Act %d" % run.act, "The Ward", NodeUi.HEALTH, wallet(), "hospital"))
	var each := NodeUi.label("One treatment per soldier", 16, NodeUi.TEXT)
	var rule := NodeUi.hbox(10)
	var paid: bool = ns().outbreak_paid
	rule.add_child(NodeUi.chip("outbreak", "+1", NodeUi.TEAL, 14))
	rule.add_child(NodeUi.label("Paid this visit" if paid else "The first heal or purge this visit", 14, NodeUi.DIM))
	rule.tooltip_text = "Healing or purging anyone raises Outbreak by 1, once per visit. Training doesn't."
	Tips.term(rule, "outbreak", {"value": run.outbreak})
	var top := NodeUi.hbox(10)
	top.add_theme_constant_override("separation", 26)
	top.add_child(each)
	top.add_child(rule)
	top.add_child(Styles.spacer())
	top.add_child(loadout_button())
	into.add_child(top)
	var squad: Array = RunAccess.active_soldiers(run)
	var grid := GridContainer.new()
	grid.columns = maxi(1, mini(4, squad.size()))
	grid.add_theme_constant_override("h_separation", 18)
	grid.add_theme_constant_override("v_separation", 18)
	for rec in squad:
		grid.add_child(_card(rec))
	# The cards take the height; the ward shows beside them until the squad fills the row.
	var row := NodeUi.hbox(18)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	row.add_child(grid)
	if squad.size() < 4:
		row.add_child(art_window())
	else:
		grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	into.add_child(row)
	into.add_child(footer("", true, "Leave hospital"))


func _card(rec: Dictionary) -> Control:
	var pcol := NodeUi.player_color(rec.owner)
	var card := NodeUi.panel(pcol)
	card.custom_minimum_size = Vector2(350, 0)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var v := NodeUi.vbox(12)
	card.add_child(v)
	var sc := SoldierCard.new()
	sc.setup(run, session, rec)
	v.add_child(sc)
	var done: String = ns().treated.get(rec.id, "")
	if done != "":
		var d := NodeUi.hbox(10)
		d.add_child(W.Icon.new(done, ICON_COLORS[done], 26, 1.9))
		var treated := NodeUi.caption("Treated: " + FieldHospital.TREATMENTS[done].name, ICON_COLORS[done], 16)
		Tips.term(treated, TERMS[done])
		d.add_child(treated)
		d.add_child(Styles.spacer())
		d.add_child(W.Icon.new("check", NodeUi.HEALTH, 20, 2.0))
		v.add_child(d)
		# Serum treatments are free of the one-treatment limit, so Full cure stays on offer.
		var cure := {"type": "node_treat", "player": rec.owner, "soldier": rec.id, "treatment": "cure"}
		if rec.owner in local_players() and NodeRules.validate(run, cure) == "":
			var tiles := GridContainer.new()
			tiles.columns = 2
			tiles.add_child(_tile(rec, "cure", sc))
			v.add_child(tiles)
		return card
	if not rec.owner in local_players():
		# Cards share a row height, so pin the waiting line to the card bottom: it then sits at
		# the same height on every card instead of following each card's own content.
		var gap := Control.new()
		gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
		gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(gap)
		var w := NodeUi.hbox(8)
		w.add_child(W.Icon.new("waiting", pcol, 18, 1.8))
		w.add_child(NodeUi.caption("%s is deciding" % NodeUi.player_name(session, rec.owner), pcol, 14))
		v.add_child(w)
		return card
	var tiles := GridContainer.new()
	tiles.columns = 2
	tiles.add_theme_constant_override("h_separation", 8)
	tiles.add_theme_constant_override("v_separation", 8)
	tiles.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for t in FieldHospital.options(ns(), rec):
		tiles.add_child(_tile(rec, t, sc))
	v.add_child(tiles)
	return card


func _tile(rec: Dictionary, t: String, sc: SoldierCard) -> Control:
	var info: Dictionary = FieldHospital.TREATMENTS[t]
	var action := {"type": "node_treat", "player": rec.owner, "soldier": rec.id, "treatment": t}
	var why := NodeRules.validate(run, action)
	var tip: String = "\n".join([_tip(rec, t), why].filter(func(s: String) -> bool: return s != ""))
	var b := NodeUi.tile_button(t, info.name, ICON_COLORS[t], NodeUi.cost_chip(FieldHospital.cost_text(rec, t)), why == "", tip, 44.0, 17)
	Tips.term(b, TERMS[t])
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.size_flags_vertical = Control.SIZE_EXPAND_FILL
	b.pressed.connect(submit.bind(action))
	_hook(b, sc, FieldHospital.preview_in(ns(), rec, t))
	return b


## The line over a tile's treatment card (which explains the treatment itself): Refit and
## Amputate name the part.
func _tip(rec: Dictionary, t: String) -> String:
	var id: String = FieldHospital.preview_in(ns(), rec, t).get("graft", "")
	if id == "":
		return ""
	var lead := "%s: %s" % [GraftData.SLOT_NAMES[GraftData.slot_of(id)], GraftData.name_of(id)]
	if t == "amputate":
		lead = "Cuts out the %s for a %s, costs %d HP" % [GraftData.name_of(Grafts.of(rec)[GraftData.slot_of(id)]), GraftData.name_of(id), GraftData.AMPUTATE_HP]
	return "%s. %s" % [lead, GraftData.get_def(id).desc]


## Hovering or focusing a treatment tile shows `delta` on the soldier's card.
func _hook(b: Control, card, delta: Dictionary) -> void:
	var on := func() -> void: card.show_delta(delta)
	var off := func() -> void: card.show_delta({})
	b.mouse_entered.connect(on)
	b.focus_entered.connect(on)
	b.mouse_exited.connect(off)
	b.focus_exited.connect(off)

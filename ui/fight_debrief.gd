extends Control
## End-of-fight debrief in a run. A short beat on the last thing that happened (the final kill or
## the objective; longer after a loss, while the camera shows what lost it), then a "Mission
## complete" / "Mission failed" / "Squad lost" banner over the battlefield that names the cause of a
## loss, with each soldier's kills, wounds and Infection, then `finished` so the app fades into the
## rewards.
##
## Skippable: a key or click during the beat shows the summary at once, the next one continues;
## it also continues on its own after AUTO_CONTINUE seconds. It is local presentation only: every
## peer builds it from its own copy of the (checksummed, identical) GameState, the run has
## already moved on with the host's fight_end, and skipping only moves this player along.

signal finished

const NodeUi := preload("res://ui/nodes/node_ui.gd")
const W := preload("res://ui/widgets.gd")
const Styles := preload("res://ui/styles.gd")

## Seconds the camera stays on the final beat before the banner comes in.
const HOLD := 0.9
## The same after a loss: long enough to see the overrun beacon or the last soldier fall.
const LOSS_HOLD := 2.0
const AUTO_CONTINUE := 8.0
const DIM := 0.72

var shown := false
var done := false
var summary := {}
var _t := 0.0
var _left := 0.0
var _autoplay := false
var _dim: ColorRect
var _banner: Control
var _card: Control
var _hint: Label
var _continue: Button


func _init() -> void:
	name = "FightDebrief"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


## Kills, wounds and Infection for every run soldier in `s`, plus the fight's headline numbers.
static func summarize(s: GameState) -> Dictionary:
	var soldiers: Array = []
	var by_unit := {}
	for u in s.units:
		if u.status.has("sid"):
			var start_hp := int(u.status.get("start_hp", u.max_hp))
			var start_inf := int(u.status.get("start_infection", 0))
			var fate := "fit"
			if u.status.get("turned", false):
				fate = "turned"
			elif u.status.get("left_behind", false):
				fate = "left_behind"
			elif not u.is_alive():
				fate = "kia"
			elif u.hp < start_hp:
				fate = "wounded"
			var row := {"sid": u.status.sid, "unit": u.id, "name": u.display_name, "kind": u.kind,
				"player": u.owner_player, "kills": int(u.status.get("kills", 0)),
				"wounds": maxi(0, start_hp - u.hp) if u.is_alive() else start_hp,
				"hp": u.hp, "max_hp": u.max_hp, "infection": u.infection,
				"infection_gained": u.infection - start_inf, "fate": fate}
			soldiers.append(row)
			by_unit[u.id] = row
	# Turrets and decoys score for the soldier who placed them.
	for u in s.units:
		var owner := int(u.status.get("owner_unit", -1))
		if u.status.has("deployable") and by_unit.has(owner):
			by_unit[owner].kills += int(u.status.get("kills", 0))
	var kills := 0
	var infection := 0
	var turned := 0
	for r in soldiers:
		kills += r.kills
		infection += maxi(0, r.infection_gained)
		turned += 1 if r.fate == "turned" else 0
	var bonus: bool = s.result == Types.Result.VICTORY and Objectives.bonus_met(s)
	# Run fights only (their encounter names the node): what the fight did to Outbreak.
	var outbreak: Array = []
	if s.encounter.has("node"):
		outbreak = RunRules.fight_outbreak(str(s.encounter.node), str(s.encounter.get("objective", "")),
			s.result == Types.Result.VICTORY, turned)
	return {"result": s.result, "turns": s.turn, "objective": Objectives.kind(s), "cause": Objectives.loss_cause(s),
		"bonus": bonus, "kills": kills, "infection": infection, "soldiers": soldiers, "outbreak": outbreak}


## Starts the debrief for the fight that just ended in `s`. Rows go to every soldier (online too,
## so the whole squad's fight is on screen); the local players' own soldiers sort first.
func play(s: GameState, session = null, autoplay := false) -> void:
	summary = summarize(s)
	_autoplay = autoplay
	_build(session)
	shown = false
	done = false
	_t = 0.0
	_left = AUTO_CONTINUE
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	if autoplay:
		_reveal(true)


## Skip: the first press shows the summary, the next continues.
func skip() -> void:
	if done:
		return
	if not shown:
		_reveal(true)
	elif _t > 0.25:
		finish()


func finish() -> void:
	if done:
		return
	done = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	finished.emit()


func _process(delta: float) -> void:
	if not visible or done:
		return
	_t += delta
	if not shown:
		if _t >= (HOLD if summary.result == Types.Result.VICTORY else LOSS_HOLD):
			_reveal(false)
		return
	_left -= delta
	if _autoplay and _t > 0.3:
		finish()
		return
	_hint.text = "SPACE TO CONTINUE  ·  %d" % ceili(maxf(0.0, _left))
	if _left <= 0.0:
		finish()


func _input(ev: InputEvent) -> void:
	if not visible or done:
		return
	var press: bool = (ev is InputEventKey and ev.pressed and not ev.echo) or (ev is InputEventMouseButton and ev.pressed)
	if press:
		get_viewport().set_input_as_handled()
		skip()


func _reveal(instant: bool) -> void:
	shown = true
	_t = 0.0
	if instant or not is_inside_tree():
		_dim.color.a = DIM
		_banner.modulate.a = 1.0
		_card.modulate.a = 1.0
		return
	var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(_dim, "color:a", DIM, 0.35)
	_banner.modulate.a = 0.0
	_banner.pivot_offset = _banner.size * 0.5
	_banner.scale = Vector2(1.08, 1.08)
	tw.tween_property(_banner, "modulate:a", 1.0, 0.3)
	tw.tween_property(_banner, "scale", Vector2.ONE, 0.35)
	_card.modulate.a = 0.0
	tw.tween_property(_card, "modulate:a", 1.0, 0.35).set_delay(0.3)


func _build(session) -> void:
	NodeUi.clear(self)
	var win: bool = summary.result == Types.Result.VICTORY
	_dim = ColorRect.new()
	_dim.color = Color(0.017, 0.025, 0.043, 0.0)
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_dim)
	# Straight on the dimmed battlefield: the headline, a card per soldier, then the totals.
	var fit := W.FitBox.new()
	fit.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fit)
	var margin := MarginContainer.new()
	margin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 48)
	fit.add_child(margin)
	var col := NodeUi.vbox(40)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	margin.add_child(col)

	var head := NodeUi.vbox(4)
	_banner = head
	var title := Styles.caps(headline(summary), 84, NodeUi.TEXT if win else NodeUi.BAD)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	head.add_child(title)
	var sub := NodeUi.caption(_subtitle(win), NodeUi.HEALTH if win else NodeUi.DIM, 19)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	head.add_child(sub)
	if not win and Objectives.LOSS.has(summary.cause):
		head.add_child(_cause_row(Objectives.LOSS[summary.cause]))
	col.add_child(head)

	var body := NodeUi.vbox(34)
	_card = body
	var local: Array = session.local_players() if session != null and session.has_method("local_players") else []
	var rows: Array = summary.soldiers.duplicate()
	rows.sort_custom(func(a, b) -> bool:
		var am := local.has(a.player)
		var bm := local.has(b.player)
		return am and not bm if am != bm else a.unit < b.unit)
	var cards := NodeUi.hbox(20)
	cards.alignment = BoxContainer.ALIGNMENT_CENTER
	for r in rows:
		cards.add_child(_soldier_card(r, session))
	body.add_child(cards)
	var totals := NodeUi.hbox(36)
	totals.alignment = BoxContainer.ALIGNMENT_CENTER
	for t in _totals():
		totals.add_child(NodeUi.chip(t[0], t[1].to_upper(), t[2], 18))
	var ob := _outbreak_chip()
	if ob != null:
		totals.add_child(ob)
	body.add_child(totals)
	var foot := NodeUi.vbox(10)
	_continue = Styles.icon_button("Continue", "arrow_right", "primary", 20, 56)
	_continue.custom_minimum_size.x = 260
	_continue.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_continue.pressed.connect(finish)
	foot.add_child(_continue)
	_hint = NodeUi.caption(" ", NodeUi.DIM, 13)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	foot.add_child(_hint)
	body.add_child(foot)
	col.add_child(body)
	_banner.modulate.a = 0.0
	_card.modulate.a = 0.0


## "Mission complete", "Squad lost" when nobody is left, or "Mission failed" when soldiers
## survived a lost objective.
static func headline(sum: Dictionary) -> String:
	if sum.result == Types.Result.VICTORY:
		return "Mission complete"
	return "Mission failed" if sum.get("cause", "") == "beacon" else "Squad lost"


func _subtitle(win: bool) -> String:
	var obj: String = Objectives.TEXT.get(summary.objective, "Clear the zone")
	var turns := "%d turn%s" % [summary.turns, "" if summary.turns == 1 else "s"]
	if not win:
		return "%s  ·  lost on turn %d" % [obj, summary.turns]
	return "%s  ·  %s" % [obj, turns]


## The cause of a loss: icon and headline in red, the detail line under it.
func _cause_row(loss: Dictionary) -> Control:
	var col := NodeUi.vbox(4)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	var pill := NodeUi.chip(str(loss.icon), str(loss.title).to_upper(), NodeUi.BAD, 24)
	pill.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var gap := Control.new()
	gap.custom_minimum_size.y = 6
	col.add_child(gap)
	col.add_child(pill)
	var line := NodeUi.caption(str(loss.line), NodeUi.DIM, 16)
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(line)
	return col


## The squad's totals: [icon, words, colour] each.
func _totals() -> Array:
	var parts := [["skull", "%d kill%s" % [summary.kills, "" if summary.kills == 1 else "s"], NodeUi.TEXT]]
	if summary.infection > 0:
		parts.append(["infection", "+%d Infection" % summary.infection, NodeUi.TEAL])
	if summary.bonus:
		parts.append(["trophy", "Bonus objective met", NodeUi.AMBER])
	return parts


## The fight's net Outbreak change as one chip; the causes are in its tooltip.
func _outbreak_chip() -> Control:
	var changes: Array = summary.get("outbreak", [])
	if changes.is_empty():
		return null
	var net := 0
	var why: Array[String] = []
	for c in changes:
		net += int(c[0])
		var reason := str(c[1])
		why.append("%s%s %+d" % [reason.left(1).to_upper(), reason.substr(1), int(c[0])])
	var chip := NodeUi.chip("outbreak", "OUTBREAK %+d" % net, NodeUi.TEAL if net <= 0 else NodeUi.BAD, 18, "\n".join(why))
	chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return chip


## One soldier's fight: who, how they came out of it, then kills, wounds and Infection.
func _soldier_card(r: Dictionary, session) -> Control:
	var pcol := NodeUi.player_color(r.player)
	var lost: bool = r.fate in ["kia", "turned", "left_behind"]
	var f := W.Frame.new(Vector4(24, 20, 24, 20))
	f.set_look(Color(NodeUi.PANEL, 0.94), Color(Styles.DANGER, 0.45) if lost else NodeUi.BORDER)
	f.stripe = pcol
	f.custom_minimum_size.x = 288
	var v := NodeUi.vbox(16)
	f.add_child(v)
	var top := NodeUi.hbox(14)
	var face := W.Portrait.new(60.0)
	face.setup(r.kind, pcol, r.infection, false, lost)
	face.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(face)
	var who := NodeUi.vbox(2)
	who.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	who.add_child(NodeUi.label(str(r.name), 18))
	if _multiplayer():
		who.add_child(NodeUi.caption(NodeUi.player_name(session, r.player), pcol, 12))
	var fcol := NodeUi.BAD if lost else (NodeUi.SUPPLY if r.fate == "wounded" else NodeUi.HEALTH)
	var icon := "turned" if r.fate == "turned" else ("skull" if lost else ("wound" if r.fate == "wounded" else "check"))
	var fate := NodeUi.hbox(6)
	fate.add_child(W.Icon.new(icon, fcol, 16, 1.7))
	fate.add_child(NodeUi.caption(_fate(r.fate), fcol, 13))
	who.add_child(fate)
	top.add_child(who)
	v.add_child(top)
	var stats := NodeUi.hbox(10)
	for c in [["Kills", str(r.kills), NodeUi.TEXT if r.kills > 0 else NodeUi.DIM],
			["Wounds", "0" if r.wounds == 0 else "-%d HP" % r.wounds, NodeUi.DIM if r.wounds == 0 else NodeUi.BAD],
			["Infection", _infection(r), NodeUi.TEAL if r.infection_gained != 0 else NodeUi.DIM]]:
		var cell := NodeUi.vbox(0)
		cell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cell.add_child(Styles.mono(c[1], 22, c[2]))
		cell.add_child(NodeUi.caption(c[0], NodeUi.FAINT, 11))
		stats.add_child(cell)
	v.add_child(stats)
	return f


func _multiplayer() -> bool:
	return summary.soldiers.any(func(r: Dictionary) -> bool: return r.player != summary.soldiers[0].player)


func _infection(r: Dictionary) -> String:
	var g: int = r.infection_gained
	if g == 0:
		return "%d" % r.infection
	return "%s%d" % ["+" if g > 0 else "", g]


func _fate(f: String) -> String:
	return {"fit": "Fit", "wounded": "Wounded", "kia": "KIA", "turned": "Turned", "left_behind": "Left behind"}.get(f, f)

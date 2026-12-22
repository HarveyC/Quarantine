extends Control
## Settings screen: Graphics, Audio, Gameplay, Accessibility and Controls tabs. Every change
## applies and saves at once (GameSettings, or the Soundscape autoload for volumes).
## Opened by SettingsHost (F10 anywhere, gamepad Back, or GameSettings.open_menu()).
## Fully usable on a gamepad: d-pad / stick moves focus, A changes, LB/RB switch tabs, B closes.

signal closed

const Styles := preload("res://ui/styles.gd")
const W := preload("res://ui/widgets.gd")
const TABS := [["graphics", "Graphics"], ["audio", "Audio"], ["gameplay", "Gameplay"],
	["accessibility", "Accessibility"], ["controls", "Controls"], ["credits", "Credits"]]
const VOLUME_LABELS := {"Master": "Master", "Music": "Music", "Ambience": "Ambience", "SFX": "Effects", "UI": "Interface"}
const CONTROL_W := 290.0
const CONTROL_BLOCKS := 3
const MODIFIER_KEYS := [KEY_SHIFT, KEY_CTRL, KEY_ALT, KEY_META]

var tab := "graphics"
var _tab_buttons := {}
var _content: VBoxContainer
## The columns the sections sit in, side by side, and the section rows go to now.
var _cols: HBoxContainer
var _sec: VBoxContainer
var _fit: W.FitBox
var _reset: Button
var _capture: Array = []        # [action, slot, Button] while waiting for a key
var _tick_at := 0
## How many actions the Controls tab lists.
var key_rows := 0


## The game theme plus a visible amber focus frame, so gamepad focus is always clear.
static func make_theme() -> Theme:
	var t := Styles.make_theme()
	var focus := Styles.panel_box(Color(0, 0, 0, 0), Styles.AMBER)
	focus.draw_center = false
	focus.set_border_width_all(2)
	for cls in ["Button", "CheckBox", "OptionButton", "HSlider", "CheckButton"]:
		t.set_stylebox("focus", cls, focus)
	t.set_font("font", "OptionButton", Styles.FONT_COND)
	t.set_font_size("font_size", "OptionButton", Styles.fs(16))
	t.set_font_size("font_size", "CheckBox", Styles.fs(15))
	t.set_font_size("font_size", "PopupMenu", Styles.fs(15))
	return t


func _ready() -> void:
	add_to_group("pad_focus")
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build()


func _build() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	_tab_buttons.clear()
	theme = make_theme()
	var shade := ColorRect.new()
	shade.color = Color(Styles.GROUND, 0.985)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	# Menus never scroll: the rows run in columns, and at big text sizes the page zooms to fit.
	_fit = W.FitBox.new()
	_fit.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_fit)
	var margin := MarginContainer.new()
	for side in ["left", "right"]:
		margin.add_theme_constant_override("margin_" + side, 64)
	margin.add_theme_constant_override("margin_top", 36)
	margin.add_theme_constant_override("margin_bottom", 32)
	_fit.add_child(margin)
	var box := Styles.vbox(22)
	margin.add_child(box)
	var head := Styles.hbox(14)
	head.add_child(Styles.caps("Settings", 44, Styles.TEXT))
	head.add_child(Styles.spacer())
	if GameSettings.is_steam_deck():
		head.add_child(Styles.label("Steam Deck detected: defaults tuned for it", 14, Styles.MUTED))
	box.add_child(head)
	var tabs := Styles.hbox(8)
	box.add_child(tabs)
	for t in TABS:
		var b := Button.new()
		b.text = t[1]
		b.toggle_mode = true
		b.custom_minimum_size = Vector2(150, 42)
		var id: String = t[0]
		b.pressed.connect(func() -> void: show_tab(id))
		tabs.add_child(b)
		_tab_buttons[id] = b
	_content = Styles.vbox(20)
	_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(_content)
	var foot := Styles.hbox(12)
	box.add_child(foot)
	for k in [["F10", "Open anywhere"], ["LB", ""], ["RB", "Switch tabs"]]:
		foot.add_child(W.keycap(k[0]))
		if k[1] != "":
			foot.add_child(Styles.label(k[1], 14, Styles.MUTED))
	foot.add_child(Styles.spacer())
	_reset = Styles.icon_button("Restore defaults", "reroll", "secondary", 16, 46)
	_reset.focus_mode = Control.FOCUS_ALL
	_reset.pressed.connect(_reset_tab)
	foot.add_child(_reset)
	var done := Styles.icon_button("Done", "check", "primary", 17, 46)
	done.focus_mode = Control.FOCUS_ALL
	done.pressed.connect(func() -> void: closed.emit())
	foot.add_child(done)
	show_tab(tab)


func show_tab(id: String) -> void:
	tab = id
	_capture = []
	for k in _tab_buttons:
		_tab_buttons[k].button_pressed = k == id
	for c in _content.get_children():
		_content.remove_child(c)
		c.queue_free()
	_cols = Styles.hbox(72)
	_content.add_child(_cols)
	_sec = null
	_reset.visible = id != "credits"
	match id:
		"graphics": _graphics()
		"audio": _audio()
		"gameplay": _gameplay()
		"accessibility": _accessibility()
		"controls": _controls()
		"credits": _credits()
	_fit.refit()
	if _tab_buttons.has(id) and is_inside_tree():
		_tab_buttons[id].grab_focus.call_deferred()


func _reset_tab() -> void:
	if tab == "audio":
		var ss := _soundscape()
		if ss != null:
			for bus in ss.VOLUME_BUSES:
				ss.set_volume(bus, ss.VOLUME_BUSES[bus])
			ss.set_muted(false)
	else:
		GameSettings.reset_section(tab)
	if tab == "accessibility":
		_build()   # text size may have changed
	else:
		show_tab(tab)


# --- tabs -----------------------------------------------------------------------------------

func _graphics() -> void:
	_section("Display")
	_option("Window", "graphics", "window_mode", [["windowed", "Windowed"], ["borderless", "Borderless fullscreen"], ["fullscreen", "Fullscreen"]])
	var res: Array = []
	for r in GameSettings.RESOLUTIONS:
		res.append([r, r.replace("x", " × ")])
	_option("Window size", "graphics", "resolution", res, "Used in windowed mode.")
	_toggle("V-sync", "graphics", "vsync")
	var caps: Array = []
	for f in GameSettings.FPS_CAPS:
		caps.append([f, "Unlimited" if f == 0 else "%d FPS" % f])
	_option("Frame rate cap", "graphics", "fps_cap", caps, "30 or 60 saves battery on a Steam Deck or laptop.")
	_toggle("Show FPS", "graphics", "show_fps")
	_section("Quality", true)
	_option("Preset", "graphics", "quality", [["low", "Low"], ["medium", "Medium"], ["high", "High"], ["ultra", "Ultra"]],
		"Low: no ambient occlusion, volumetric fog or floodlight shadows, coarser models in the distance. Steam Deck: Medium.")
	_slider("3D resolution", "graphics", "render_scale", 0.5, 1.0, 0.05, "%d%%", 100.0,
		"Below 100% renders the 3D view smaller and upscales it (FSR). The interface stays sharp.")


func _audio() -> void:
	var ss := _soundscape()
	_section("Volume")
	if ss == null:
		_sec.add_child(Styles.label("Sound is not available.", 15, Styles.MUTED))
		return
	for bus in VOLUME_LABELS:
		var s := _slider_row(VOLUME_LABELS[bus], 0.0, 1.0, 0.05, float(ss.volumes.get(bus, 1.0)), "%d%%", 100.0)
		s.value_changed.connect(func(v: float) -> void:
			ss.set_volume(bus, v)
			if Time.get_ticks_msec() - _tick_at > 60:
				_tick_at = Time.get_ticks_msec()
				ss.ui("tick"))
	var mute := CheckBox.new()
	mute.button_pressed = ss.is_muted()
	mute.toggled.connect(func(on: bool) -> void: ss.set_muted(on))
	_section("Output", true)
	_row("Mute all", mute, "M in a fight.")


func _gameplay() -> void:
	_section("Pace")
	_option("Game speed", "gameplay", "game_speed", [[1.0, "Normal"], [1.5, "Fast (1.5×)"], [2.0, "Faster (2×)"], [3.0, "Fastest (3×)"]],
		"How fast moves, shots and enemy turns play out. Shot cameras still play, a little faster.")
	_toggle("Shot cameras", "gameplay", "shot_cams", "Over-the-shoulder camera for epic shots: kills, crits, boss hits, long shots (C in a fight).")
	_toggle("Confirm moves", "gameplay", "confirm_move", "The first click on a tile shows the path and what the move risks, a second click on the same tile moves. Right click or Esc cancels.")
	_section("Turns and camera", true)
	_toggle("Auto ready", "gameplay", "auto_ready", "Marks you Ready as soon as every one of your soldiers is out of actions. Press Ready again to take it back while the others plan.")
	_toggle("Edge scrolling", "gameplay", "edge_pan", "Pan when the mouse touches the screen edge.")
	_toggle("Lock mouse to window", "gameplay", "confine_mouse", "Keeps the pointer inside the game window so edge scrolling never loses it to another monitor. Released while this menu is open or the window is not in focus.")
	_slider("Camera pan speed", "gameplay", "camera_speed", 0.25, 3.0, 0.25, "%d%%", 100.0)


func _accessibility() -> void:
	_section("Colour")
	_option("Colour vision", "accessibility", "colorblind", [["off", "Standard"], ["protanopia", "Protanopia (red-weak)"],
		["deuteranopia", "Deuteranopia (green-weak)"], ["tritanopia", "Tritanopia (blue-weak)"]],
		"Shifts colours the game relies on (amber orders, teal Infection, red danger, player colours) into ones you can tell apart.")
	_slider("Colour filter strength", "accessibility", "colorblind_strength", 0.0, 1.0, 0.1, "%d%%", 100.0)
	_section("Size", true)
	_option("Interface scale", "accessibility", "ui_scale", [[0.75, "75%"], [0.9, "90%"], [1.0, "100%"], [1.1, "110%"], [1.25, "125%"]])
	_option("Text size", "accessibility", "text_scale", [[0.85, "Small"], [1.0, "Normal"], [1.15, "Large"], [1.3, "Larger"], [1.5, "Largest"]],
		"Applies to each screen as it opens.", true)
	_section("Motion")
	_slider("Screen shake", "accessibility", "screen_shake", 0.0, 1.0, 0.1, "%d%%", 100.0, "Also scales the recoil punch on shots. 0% turns both off.")


## Models and animation we did not make. Free to use with credit (CC BY) or public domain (CC0).
const CREDITS := [
	["Stalker", "Alien Ninja Creature by Jungle Jim (CC BY 4.0, Sketchfab)"],
	["Brute", "Chainsaw Brute (FPS Creator) by Yopp (CC BY 4.0, Sketchfab)"],
	["Cutter", "Axe Brute (FPS Creator) by Yopp (CC BY 4.0, Sketchfab)"],
	["Hush", "Numen Drone Rig by DM-913 (CC BY 4.0, Sketchfab)"],
	["Loader frame", "Mech Drone by Willy Decarpentrie (CC BY 4.0, Sketchfab)"],
	["Sterilizer", "Zombie Hazmat by LxNazarov (CC BY 4.0, Sketchfab)"],
	["Humans, clips, Hound, Hooker, Broodling, Lurker", "Quaternius (CC0): Universal Base Characters, Animation Libraries, Animated Animals and Enemies"],
]


func _credits() -> void:
	_section("Models and animation")
	for i in CREDITS.size():
		if i == ceili(CREDITS.size() / 2.0):
			_section("", true)
		var who := Styles.vbox(2)
		who.add_child(_wrapped(CREDITS[i][0], 18, Styles.TEXT))
		who.add_child(_wrapped(CREDITS[i][1], 15, Styles.DIM))
		_sec.add_child(who)


## The actions run down side-by-side blocks, so the whole list shows at once.
func _controls() -> void:
	key_rows = 0
	var per := ceili(GameSettings.ACTIONS.size() / float(CONTROL_BLOCKS))
	for g in CONTROL_BLOCKS:
		_section("Keyboard" if g == 0 else "", true)
		var grid := GridContainer.new()
		grid.columns = 4
		grid.add_theme_constant_override("h_separation", 8)
		grid.add_theme_constant_override("v_separation", 5)
		_sec.add_child(grid)
		for h in ["Action", "Key", "Second key", "Gamepad"]:
			grid.add_child(Styles.caps(h, 12, Styles.MUTED))
		for a in GameSettings.ACTIONS.slice(g * per, (g + 1) * per):
			_key_row(grid, a)
	_cols.add_theme_constant_override("separation", 40)
	var pad := Styles.vbox(8)
	pad.add_child(Styles.caps("Gamepad", 17, Styles.AMBER))
	var lines := GridContainer.new()
	lines.columns = 2
	lines.add_theme_constant_override("h_separation", 40)
	lines.add_theme_constant_override("v_separation", 4)
	pad.add_child(lines)
	for line in ["Left stick moves the pointer · D-pad steps it one cell · A clicks / moves / fires · B cancels",
			"X shoots · Y quick action menu · LB/RB cycle soldiers or targets · Start = Ready",
			"Right stick pans · LT/RT rotate · tap R3 to zoom · Back opens Settings",
			"L3 pings what the pointer is on (hold for the ping wheel) · hold R3 and move the pointer to draw"]:
		lines.add_child(_wrapped(line, 14, Styles.DIM))
	_content.add_child(pad)
	_content.add_child(Styles.label("Click a key, then press the new one. Delete clears it, Esc keeps it.", 14, Styles.MUTED))


func _key_row(grid: GridContainer, a: Array) -> void:
	key_rows += 1
	var name_l := _wrapped(a[1], 15, Styles.TEXT, 130.0)
	name_l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	grid.add_child(name_l)
	for slot in 2:
		var b := Button.new()
		b.custom_minimum_size = Vector2(92, 32)
		_set_key_text(b, a[0], slot)
		var action: String = a[0]
		var s: int = slot
		b.pressed.connect(func() -> void: _start_capture(action, s, b))
		grid.add_child(b)
	var on_pad := _wrapped(GameSettings.pad_label(a[0]), 13, Styles.MUTED, 64.0)
	on_pad.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	on_pad.size_flags_horizontal = Control.SIZE_FILL
	grid.add_child(on_pad)


# --- row builders ---------------------------------------------------------------------------

## Starts a section; `column` puts it in the next column instead of under the last one.
func _section(text: String, column := false) -> void:
	if _sec == null or column:
		var col := Styles.vbox(18)
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.size_flags_stretch_ratio = 1.0
		_cols.add_child(col)
		_sec = col
	elif _sec.get_child_count() > 0:
		var gap := Control.new()
		gap.custom_minimum_size.y = 6
		_sec.add_child(gap)
	_sec.add_child(Styles.caps(text if text != "" else " ", 17, Styles.AMBER))


func _wrapped(text: String, size: int, col: Color, min_w := 200.0) -> Label:
	var l := Styles.label(text, size, col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = min_w
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


## A setting: its name with the hint under it on the left, the control on the right.
func _row(label: String, control: Control, hint := "") -> void:
	var row := Styles.hbox(24)
	var words := Styles.vbox(2)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	words.add_child(_wrapped(label, 17, Styles.TEXT))
	if hint != "":
		words.add_child(_wrapped(hint, 14, Styles.DIM))
	row.add_child(words)
	control.custom_minimum_size.x = CONTROL_W
	control.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(control)
	_sec.add_child(row)


func _option(label: String, section: String, key: String, choices: Array, hint := "", rebuild := false) -> OptionButton:
	var ob := OptionButton.new()
	var cur: Variant = GameSettings.get_value(section, key)
	for i in choices.size():
		ob.add_item(str(choices[i][1]), i)
		if _same(choices[i][0], cur):
			ob.select(i)
	ob.custom_minimum_size = Vector2(0, 40)
	ob.item_selected.connect(func(i: int) -> void:
		GameSettings.set_value(section, key, choices[i][0])
		if rebuild:
			_build.call_deferred())
	_row(label, ob, hint)
	return ob


func _toggle(label: String, section: String, key: String, hint := "") -> CheckBox:
	var cb := CheckBox.new()
	cb.button_pressed = bool(GameSettings.get_value(section, key))
	cb.toggled.connect(func(on: bool) -> void:
		GameSettings.set_value(section, key, on))
	_row(label, cb, hint)
	return cb


func _slider(label: String, section: String, key: String, lo: float, hi: float, step: float, fmt: String, mul: float, hint := "") -> HSlider:
	var s := _slider_row(label, lo, hi, step, float(GameSettings.get_value(section, key)), fmt, mul, hint)
	s.value_changed.connect(func(v: float) -> void: GameSettings.set_value(section, key, v))
	return s


func _slider_row(label: String, lo: float, hi: float, step: float, value: float, fmt: String, mul: float, hint := "") -> HSlider:
	var wrap := Styles.hbox(10)
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.value = value
	s.custom_minimum_size = Vector2(120, 28)
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var pct := Styles.mono(fmt % roundi(value * mul), 14, Styles.DIM)
	pct.custom_minimum_size.x = 56
	s.value_changed.connect(func(v: float) -> void: pct.text = fmt % roundi(v * mul))
	wrap.add_child(s)
	wrap.add_child(pct)
	_row(label, wrap, hint)
	return s


static func _same(a: Variant, b: Variant) -> bool:
	if typeof(a) in [TYPE_INT, TYPE_FLOAT] and typeof(b) in [TYPE_INT, TYPE_FLOAT]:
		return absf(float(a) - float(b)) < 0.001
	return str(a) == str(b)


# --- key capture ----------------------------------------------------------------------------

func _set_key_text(b: Button, action: String, slot: int) -> void:
	var keys: Array = GameSettings.keys_for(action)
	var k: int = keys[slot] if slot < keys.size() else 0
	b.text = GameSettings.key_name(k) if k != 0 else "Unbound"


func _start_capture(action: String, slot: int, b: Button) -> void:
	if not _capture.is_empty():
		_set_key_text(_capture[2], _capture[0], _capture[1])
	_capture = [action, slot, b]
	b.text = "Press a key…"


func _input(e: InputEvent) -> void:
	if not visible:
		return
	var k := e as InputEventKey
	if not _capture.is_empty():
		if k == null or not k.pressed or k.echo or MODIFIER_KEYS.has(k.keycode):
			if k != null:
				get_viewport().set_input_as_handled()
			return
		var action: String = _capture[0]
		var slot: int = _capture[1]
		var b: Button = _capture[2]
		_capture = []
		get_viewport().set_input_as_handled()
		if k.keycode == KEY_ESCAPE:
			_set_key_text(b, action, slot)
			return
		GameSettings.bind_key(action, slot, 0 if k.keycode in [KEY_DELETE, KEY_BACKSPACE] else int(k.get_keycode_with_modifiers()))
		show_tab("controls")   # a key may have moved off another action
		return
	var settings_key := e.is_action_pressed("settings") if InputMap.has_action("settings") else (k != null and k.pressed and not k.echo and k.keycode == KEY_F10)
	if e.is_action_pressed("ui_cancel") or settings_key:
		closed.emit()
		get_viewport().set_input_as_handled()
		return
	if InputMap.has_action("next_soldier") and (e.is_action_pressed("next_soldier") or e.is_action_pressed("prev_soldier")):
		var back := e.is_action_pressed("prev_soldier") or (k != null and k.shift_pressed)
		var i := 0
		for j in TABS.size():
			if TABS[j][0] == tab:
				i = j
		show_tab(TABS[posmod(i + (-1 if back else 1), TABS.size())][0])
		get_viewport().set_input_as_handled()
		return
	if (k != null or e is InputEventJoypadButton) and not _gui_nav(e):
		# Swallow fight hotkeys and the like while the screen is up.
		get_viewport().set_input_as_handled()


static func _gui_nav(e: InputEvent) -> bool:
	for a in ["ui_accept", "ui_select", "ui_up", "ui_down", "ui_left", "ui_right", "ui_focus_next", "ui_focus_prev", "ui_page_up", "ui_page_down"]:
		if e.is_action(a):
			return true
	return false


func _soundscape() -> Node:
	return get_node_or_null("/root/Soundscape")

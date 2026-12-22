extends RefCounted
## Shared look for the gear screens (loadout, rewards) in the Bloom style: rounded glass
## panels, pill chips and buttons, amber only for actionable things, teal only for Infection,
## tag colours from GearData.TAG_INFO. Colours and fonts come from ui/styles.gd.

const Styles := preload("res://ui/styles.gd")
const Tips := preload("res://ui/tips/tips.gd")
const Widgets := preload("res://ui/widgets.gd")
const TermText := preload("res://ui/tips/term_text.gd")

const PANEL := Color(0.05, 0.07, 0.11, 0.92)
const PANEL_SOFT := Color(0.06, 0.082, 0.125, 0.94)
const BORDER := Styles.BORDER
const BORDER_HI := Styles.BORDER_STRONG
const BG := Styles.GROUND
const TEXT := Styles.TEXT
const DIM := Styles.DIM
const FAINT := Styles.MUTED
const AMBER := Styles.AMBER
const TEAL := Styles.TEAL
const DANGER := Styles.DANGER_TEXT
const GOOD := Styles.HP
const PLAYER_COLORS: Array[Color] = Styles.PLAYERS
## Body copy on cards, a touch dimmer than TEXT.
const COPY := Color("c9d8d8")
## Fill of a held / selected tile.
const HELD := Color(1.0, 0.7, 0.28, 0.1)
## The glyph for each gear slot, where there is no item art to show.
const SLOT_ICONS := {"head": "trooper", "body": "armor", "offhand": "guard", "utility": "gadget", "utility2": "gadget",
	"gun": "shoot", "weapon": "weapon", "ammo": "ammo", "melee": "lunge", "keystone": "perk"}
## Corner radius used when a caller asks for radius 0 (the old square look).
const RADIUS := 14


## kind: "cond" (headings), "body", "bold", "mono".
static func font(kind: String) -> Font:
	match kind:
		"cond":
			return Styles.FONT_COND_BOLD
		"bold":
			return Styles.FONT_BODY_BOLD
		"mono":
			return Styles.FONT_MONO
		"display":
			return Styles.FONT_DISPLAY
	return Styles.FONT_BODY


static func player_color(p: int) -> Color:
	return PLAYER_COLORS[posmod(p, PLAYER_COLORS.size())]


static func rarity_color(r: String) -> Color:
	return GearData.RARITY_COLORS.get(r, DIM)


static func box(bg := PANEL, border := BORDER, width := 1, radius := 0, pad := 12) -> StyleBoxFlat:
	var sb := Styles.panel_box(bg, border, radius if radius > 0 else RADIUS)
	sb.set_border_width_all(width)
	if width >= 2 and border == AMBER:
		sb.shadow_color = Color(AMBER, 0.25)
		sb.shadow_size = 10
	sb.content_margin_left = pad
	sb.content_margin_right = pad
	sb.content_margin_top = pad
	sb.content_margin_bottom = pad
	return sb


static func label(text: String, size := 15, color := TEXT, kind := "body") -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(kind))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	return l


## Rules text on a card: wraps at `width` and sets every game term in bold with its hover
## card (TermText). `kind` picks the face like label().
static func text(s: String, size := 15, color := TEXT, width := 0, kind := "body") -> RichTextLabel:
	return TermText.make(s, size, color, width, font(kind))


## Uppercase heading (Unbounded from 22 px up, spaced Outfit below).
static func caps(text: String, size := 15, color := TEXT) -> Label:
	return Styles.caps(text, size, color)


static func mono(text: String, size := 14, color := TEXT) -> Label:
	return label(text, size, color, "mono")


## A soldier's current HP pips and Infection bar on one line, each hoverable (Healing, Infection).
## Mouse filters are left PASS so it still works inside a clickable tab.
static func vitals(r: Dictionary) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var hp := HBoxContainer.new()
	hp.add_theme_constant_override("separation", 5)
	hp.add_child(Widgets.Icon.new("health", Styles.HP, 13, 1.7))
	var pips := Widgets.HpPips.new(Vector2(7, 5), 2.0)
	var hp_now := int(r.get("hp", 0))
	var hp_max := int(r.get("max_hp", 1))
	pips.set_values(hp_max, hp_now, 0, Styles.DANGER if hp_now * 3 <= hp_max else Styles.HP)
	pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hp.add_child(pips)
	Tips.term(hp, "healing")
	row.add_child(hp)
	var inf := int(r.get("infection", 0))
	var ih := HBoxContainer.new()
	ih.add_theme_constant_override("separation", 5)
	ih.add_child(Widgets.Icon.new("infection", Styles.TEAL, 13, 1.7))
	var bar := Widgets.InfBar.new(5.0)
	bar.custom_minimum_size.x = 54
	bar.set_value(inf)
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ih.add_child(bar)
	Tips.term(ih, "infection", {"value": inf})
	row.add_child(ih)
	return row


## A gun's magazine: one round pip per round and the count, hoverable as Ammo.
static func mag_row(rounds: int, round_h := 14.0) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var pips := Widgets.AmmoPips.new(round_h)
	pips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pips.set_values(rounds, rounds)
	row.add_child(pips)
	row.add_child(mono("%d" % rounds, 13, DIM))
	for n in row.get_children():
		n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	Tips.term(row, "ammo")
	return row


static func wrap(l: Label, width := 0) -> Label:
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Styles.keep_words(l)
	if width > 0:
		l.custom_minimum_size.x = width
	return l


## A tag: a dot and the name in the tag's colour, straight on the card (no pill round it).
## `dim` = dormant / preview look.
static func tag_chip(tag: String, text := "", dim := false) -> PanelContainer:
	var c := GearData.tag_color(tag)
	if dim:
		c = c.darkened(0.45)
	var p := PanelContainer.new()
	var gap := StyleBoxEmpty.new()
	gap.content_margin_right = 8   # without a pill, a little air keeps neighbours apart
	p.add_theme_stylebox_override("panel", gap)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 5)
	var dot := Panel.new()
	dot.add_theme_stylebox_override("panel", box(c, c, 0, Styles.PILL, 0))
	dot.custom_minimum_size = Vector2(7, 7)
	dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(dot)
	row.add_child(caps(text if text != "" else tag, 13, c))
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(row)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Tips.term(p, "tag_" + tag.to_lower())
	return p


## The glowing amber pill (the one thing to press), or a quiet glass one.
static func button(text: String, primary := false, key := "") -> Button:
	var b := Button.new()
	b.text = text
	b.add_theme_font_override("font", Styles.FONT_DISPLAY if primary else Styles.FONT_DISPLAY_MEDIUM)
	b.add_theme_font_size_override("font_size", 15 if primary else 13)
	b.custom_minimum_size = Vector2(0, 46)
	b.focus_mode = Control.FOCUS_NONE
	Styles.style_button(b, "primary" if primary else "secondary", 22)
	if key != "":
		_key_hint(b, key, primary)
	return b


## The button's key as a small keycap after its words.
static func _key_hint(b: Button, key: String, primary: bool) -> void:
	var cap := Widgets.keycap(key, 12, Styles.AMBER_DARK if primary else DIM,
		Color(Styles.AMBER_DARK, 0.1) if primary else Color("141c2a"),
		Color(Styles.AMBER_DARK, 0.45) if primary else BORDER_HI)
	b.add_child(cap)
	b.set_meta("keycap", cap)
	var fit := func() -> void:
		var sz := cap.get_combined_minimum_size()
		cap.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
		cap.offset_left = -18.0 - sz.x
		cap.offset_right = -18.0
		cap.offset_top = -sz.y * 0.5
		cap.offset_bottom = sz.y * 0.5
		for state in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
			b.get_theme_stylebox(state).content_margin_right = 18.0 + sz.x + 12.0
		b.update_minimum_size()
	fit.call()
	cap.minimum_size_changed.connect(fit)


## Changes the words and key of a primary button made with a key, keeping the keycap's look in step.
static func set_button(b: Button, text: String, key: String, enabled := true) -> void:
	b.text = text
	b.disabled = not enabled
	var cap: Control = b.get_meta("keycap")
	var word: Label = cap.get_child(0)
	word.text = key
	word.add_theme_color_override("font_color", Styles.AMBER_DARK if enabled else Color(AMBER, 0.6))
	(cap.get_theme_stylebox("panel") as StyleBoxFlat).border_color = Color(Styles.AMBER_DARK if enabled else AMBER, 0.4)


## Short "+Mark −Guard" diff text between two items' tags.
static func tag_diff(new_id: String, old_id: String) -> String:
	var a := GearData.tags_of(new_id)
	var b := GearData.tags_of(old_id)
	var parts: PackedStringArray = []
	for t in a:
		if not b.has(t):
			parts.append("+" + t)
	for t in b:
		if not a.has(t):
			parts.append("−" + t)
	return " ".join(parts) if not parts.is_empty() else "same tag"


static func soldier_name(r: Dictionary) -> String:
	var cls: String = UnitData.SOLDIERS.get(r.get("kind", ""), {}).get("name", str(r.get("kind", "")).capitalize())
	var nm: String = r.get("name", "")
	return ("%s %s" % [cls, nm]) if nm != "" else cls


static func short_name(r: Dictionary) -> String:
	var nm: String = r.get("name", "")
	return nm if nm != "" else UnitData.SOLDIERS.get(r.get("kind", ""), {}).get("name", "Soldier")


static func class_name_of(r: Dictionary) -> String:
	return UnitData.SOLDIERS.get(r.get("kind", ""), {}).get("name", str(r.get("kind", "")).capitalize())


static func play(node: Node, sound: String) -> void:
	var path := "res://audio/%s.wav" % sound
	if not ResourceLoader.exists(path) or not node.is_inside_tree():
		return
	var p := AudioStreamPlayer.new()
	p.stream = load(path)
	p.volume_db = -8.0
	node.add_child(p)
	p.play()
	p.finished.connect(p.queue_free)

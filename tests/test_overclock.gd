extends TestCase
## Overclocks (progression/overclock.gd): the branch table, every branch doing something in the
## rules, once a turn, the pick offers, and old saves.

const EventPlayer := preload("res://view/event_player.gd")
const Sfx := preload("res://view/sfx.gd")
const OPEN := [
	"............",
	"............",
	"............",
	"............",
	"............",
	"............",
	"............",
]
const U_AT := Vector2i(4, 3)


func _add(s: GameState, kind: String, team: int, at: Vector2i) -> Unit:
	var u := s.add_unit(UnitData.make(kind, team), at)
	u.actions_left = Types.ACTIONS_PER_TURN
	u.max_hp = 60
	u.hp = 60
	if team == Types.Team.PLAYER:
		u.owner_player = 0
	return u


func _state() -> GameState:
	var s := make_blank(PackedStringArray(OPEN))
	s.turn = 1
	s.phase = Types.Phase.TEAM
	return s


func _wear(u: Unit, id: String, oc: int) -> void:
	GearTags.set_progression(null)
	var rec := {"id": u.id, "kind": u.kind}
	Loadout.equip({"supplies": 0, "soldiers": [rec]}, rec, id)
	Loadout.overclock(rec, id, oc)
	GearRun.apply_to_unit(u, rec)


## Every [item, branch number, branch].
func _all() -> Array:
	var out: Array = []
	for id in Overclock.BRANCHES:
		for oc in [1, 2]:
			out.append([id, oc, Overclock.branch(id, oc)])
	return out


# ---------------------------------------------------------------- the table

func test_every_item_has_two_branches_of_one_shape() -> void:
	assert_eq(Overclock.BRANCHES.size(), GearData.ITEMS.size(), "one entry per item")
	var names := {}
	var kit := FileAccess.get_file_as_string("res://progression/kit.gd") + FileAccess.get_file_as_string("res://progression/class_abilities.gd") \
		+ FileAccess.get_file_as_string("res://combat/combat.gd")
	var rules := ""
	for f in ["gear_fx", "gear_links", "gear_tricks"]:
		rules += FileAccess.get_file_as_string("res://gear/%s.gd" % f)
	rules += FileAccess.get_file_as_string("res://progression/kit.gd") + FileAccess.get_file_as_string("res://progression/class_abilities.gd")
	for id in GearData.ITEMS:
		assert_eq((Overclock.BRANCHES.get(id, []) as Array).size(), 2, "%s has two branches" % id)
	for row in _all():
		var b: Dictionary = row[2]
		var who := "%s:%d" % [row[0], row[1]]
		assert_true(not names.has(b.name), "%s name %s is its own" % [who, b.name])
		names[b.name] = true
		assert_true(b.desc != "" and not str(b.desc).ends_with("."), "%s text" % who)
		var shapes := int(b.has("rule")) + int(b.has("perks")) + int(b.has("on"))
		assert_eq(shapes, 1, "%s is one of rule, perks or a link" % who)
		if b.has("rule"):
			assert_true(rules.contains('"%s"' % row[0]), "%s rule is read somewhere" % who)
		for p in b.get("perks", []):
			assert_true(kit.contains('"%s"' % p), "%s perk %s is read by the kit" % [who, p])
		if b.has("on"):
			assert_true(Overclock.TRIGGERS.has(b.on), "%s trigger" % who)
			assert_true(Overclock.CONDITIONS.has(b.get("if", "")), "%s condition" % who)
			assert_eq(b.on == "ability", b.has("ability"), "%s names its ability" % who)
			for d in b["do"]:
				assert_true(Overclock.VERBS.has(d[0]) and Overclock.TARGETS.has(d[1]), "%s does %s" % [who, d])


func test_every_verb_has_a_look_and_a_sound() -> void:
	for v in Overclock.VERBS:
		assert_true(EventPlayer.OVERCLOCK_LOOK.has(v), "%s has a look" % v)
		assert_true(Sfx.SOUNDS.has(EventPlayer.OVERCLOCK_LOOK[v][1]), "%s sound exists" % v)


# ---------------------------------------------------------------- in a fight

## A fight where everything the branch asks for is true, and nothing it does is done yet.
func _ready_fight(id: String, oc: int, b: Dictionary) -> Dictionary:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, U_AT)
	var t := _add(s, "spitter", Types.Team.ENEMY, U_AT + Vector2i(1, 0))
	var near := _add(s, "spitter", Types.Team.ENEMY, U_AT + Vector2i(2, 1))
	var other := _add(s, "spitter", Types.Team.ENEMY, U_AT + Vector2i(5, 2))
	_wear(u, id, oc)
	Vision.refresh(s)
	u.infection = 40
	u.status["ammo"] = 1
	u.status["plate_hits"] = 1
	u.cooldowns["lockdown"] = 3
	var cond := str(b.get("if", ""))
	var found := {"marked": cond == "found_marked", "burning": cond == "found_burning", "suppressed": cond == "found_suppressed"}
	var until := Combat.phase_index(s) + 3
	var verbs: Array = b["do"].map(func(d): return d[0])
	if cond in ["marked", "found_marked"] and not b["do"].has(["mark", "t"]):
		t.status["tagged"] = until
	if cond in ["burning", "found_burning", "status"] or verbs.has("spread"):
		t.status["burning"] = 2
	if cond in ["suppressed", "found_suppressed"]:
		t.status["suppressed"] = until
	if cond in ["moved", "long"]:
		u.status["gear_moved_turn"] = s.turn
		u.status["gear_move_len"] = Overclock.LONG_MOVE
	if cond == "repeat":
		u.status["tight"] = {"turn": s.turn, "target": t.id, "again": true}
	for d in b["do"]:
		if d[1] in ["marked", "all_marked"]:
			other.status["tagged"] = until
		elif d[1] == "burning":
			other.status["burning"] = 2
	var ctx := {"t": t, "found": found, "units": [near], "ability": "lockdown" if b.get("ability", "") == "signature" else b.get("ability", "")}
	return {"s": s, "u": u, "t": t, "ctx": ctx}


func _beats(s: GameState) -> Array:
	return s.log.filter(func(e): return e.type == "gear" and e.has("oc"))


func test_every_link_fires_and_only_once_a_turn() -> void:
	for row in _all():
		var b: Dictionary = row[2]
		if not b.has("on"):
			continue
		var who := "%s:%d %s" % [row[0], row[1], b.name]
		var x := _ready_fight(row[0], row[1], b)
		var before := (x.s as GameState).checksum()
		Overclock._run(x.s, x.u, b.on, x.ctx)
		var own := _beats(x.s).filter(func(e): return e.item == row[0])
		assert_eq(own.size(), 1, "%s fires" % who)
		assert_true(x.s.checksum() != before, "%s changes the fight" % who)
		Overclock._run(x.s, x.u, b.on, x.ctx)
		assert_eq(_beats(x.s).filter(func(e): return e.item == row[0]).size(), 1, "%s once a turn" % who)
	GearTags.set_progression(false)


func test_an_item_as_found_has_no_link() -> void:
	var b := Overclock.branch("laser_sight", 1)
	var x := _ready_fight("laser_sight", 0, b)
	Overclock._run(x.s, x.u, b.on, x.ctx)
	assert_eq(_beats(x.s).size(), 0, "nothing without the overclock")
	GearTags.set_progression(false)


## The whole path: a real shot, the item's own Mark, then the overclock on the next hit.
func test_a_real_hit_runs_the_overclock() -> void:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(1, 3))
	var t := _add(s, "spitter", Types.Team.ENEMY, Vector2i(6, 3))
	var near := _add(s, "spitter", Types.Team.ENEMY, Vector2i(7, 3))
	_wear(u, "laser_sight", 1)
	for i in 2:
		GearFx.before_shot(s, u, t)
		GearFx.after_shot(s, u, t, true, false, 3)
	assert_true(GearFx.is_marked(s, near), "Scatter beam passed the Mark on")
	GearTags.set_progression(false)


## Gear works off melee strikes the way it does off shots, or a blade would switch it all off.
func test_a_melee_strike_feeds_the_gear() -> void:
	var s := _state()
	var u := _add(s, "reaper", Types.Team.PLAYER, Vector2i(3, 3))
	var t := _add(s, "spitter", Types.Team.ENEMY, Vector2i(4, 3))
	t.defense = 0
	u.aim = 200
	_wear(u, "incendiary_rounds", 0)
	Vision.refresh(s)
	assert_true(Rules.apply(s, {"type": Types.ABILITY, "unit": u.id, "ability": "lunge", "target": t.id}), "lunge")
	assert_true(GearFx.is_burning(s, t), "the strike set it Burning")
	GearTags.set_progression(false)


# ---------------------------------------------------------------- picking

func _run(ids: Array) -> Array:
	var run := RunRules.new_run(1, 77)
	RunRules.start_run(run)
	var r: Dictionary = run.squad()[0]
	for slot in GearData.SLOTS:
		Loadout.unequip(run, r, slot)
	Loadout.stash(run).clear()
	for id in ids:
		Loadout.equip(run, r, id)
	return [run, r]


func test_offer_is_three_worn_items_and_the_pick_sticks() -> void:
	var f := _run(["laser_sight", "kevlar_vest", "incendiary_rounds", "ks_aegis"])
	var run: RunState = f[0]
	var r: Dictionary = f[1]
	var offer := Progression.overclock_offer(run, r)
	assert_eq(offer.size(), 3, "three cards")
	assert_eq(offer, Progression.overclock_offer(run, r), "deterministic")
	var items := {}
	for k in offer:
		items[Overclock.item_of(k)] = true
	assert_eq(items.size(), 3, "three different items")
	assert_true(not items.has("ks_aegis"), "never the Keystone")
	var act := {"type": "prog_overclock", "player": 0, "sid": r.id, "key": offer[0]}
	assert_true(not RunRules.apply(run, act), "no pick waiting")
	Progression.grant_pick(run, r)
	assert_true(Progression.has_pending(run), "pending holds rewards")
	var bogus := act.duplicate()
	bogus.key = "bogus:1"
	assert_true(not RunRules.apply(run, bogus), "not on offer")
	assert_true(RunRules.apply(run, act), "pick")
	assert_eq(Loadout.oc_of(r, Overclock.item_of(offer[0])), Overclock.branch_of(offer[0]), "the item took the branch")
	assert_eq(r.prog.rank, 1, "a bonus pick doesn't raise rank")
	for k in Progression.overclock_offer(run, r):
		assert_true(Overclock.item_of(k) != Overclock.item_of(offer[0]), "an item takes one")


func test_one_item_offers_both_ways_and_none_waits() -> void:
	var f := _run(["laser_sight"])
	assert_eq(Progression.overclock_offer(f[0], f[1]).size(), 2, "both branches of the only item")
	f = _run([])
	f[1].prog.picks = 1
	assert_eq(Progression.pending_picks(f[1]), 0, "nothing to rewrite: the pick waits")
	Loadout.equip(f[0], f[1], "kevlar_vest")
	assert_eq(Progression.pending_picks(f[1]), 1, "until there is an item")


func test_card_text_joins_the_item_and_its_overclock() -> void:
	for row in _all():
		var text := GearData.desc(row[0], row[1])
		assert_true(text.begins_with(GearData.desc(row[0]).trim_suffix(".")) and text.contains(row[2].desc), "%s:%d" % [row[0], row[1]])


func test_old_saves_turn_mk_ii_into_a_branch() -> void:
	var f := _run(["laser_sight", "kevlar_vest"])
	var r: Dictionary = f[1]
	for slot in ["weapon", "body"]:
		Loadout.of(r).slots[slot].erase("oc")
		Loadout.of(r).slots[slot]["mk"] = 2 if slot == "weapon" else 1
	Loadout._migrate(r.gear)
	assert_eq(Loadout.oc_of(r, "laser_sight"), 1, "Mk II")
	assert_eq(Loadout.oc_of(r, "kevlar_vest"), 0, "Mk I")


func test_old_saves_trade_perks_for_overclocks() -> void:
	var f := _run(["laser_sight"])
	f[1].prog["perks"] = ["steadfast", "lockdown"]
	var back := RunState.from_dict(f[0].to_dict())
	var r: Dictionary = back.squad()[0]
	assert_eq(Progression.raw_picks(r), 2, "one pick each")
	assert_true(not r.prog.has("perks"), "and the perks are gone")

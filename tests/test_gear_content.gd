extends TestCase
## Content pack 2 gear (acts 2 and 3): the new items through the GearFx hooks.

const OPEN := [
	"............",
	"............",
	"............",
	"............",
	"............",
	"............",
]


func _add(s: GameState, kind: String, team: int, at: Vector2i) -> Unit:
	var u := s.add_unit(UnitData.make(kind, team), at)
	u.actions_left = Types.ACTIONS_PER_TURN
	if team == Types.Team.PLAYER:
		u.owner_player = 0
	return u


## Gives `u` gear: items is an Array of ids or [id, overclock branch] pairs.
func _gear(u: Unit, items: Array) -> void:
	GearTags.set_progression(null)
	var rec := {"id": u.id, "kind": u.kind}
	var run := {"supplies": 0, "soldiers": [rec]}
	for it in items:
		var id: String = it if it is String else it[0]
		Loadout.equip(run, rec, id)
		if it is Array and it[1] > 0:
			Loadout.overclock(rec, id, it[1])
	GearRun.apply_to_unit(u, rec)


## A hit the way Combat.fire runs it: gear reads the target before the shot lands.
func _hit(s: GameState, u: Unit, t: Unit, dmg: int, reaction := false) -> void:
	GearFx.before_shot(s, u, t)
	GearFx.after_shot(s, u, t, true, reaction, dmg)


func _state() -> GameState:
	var s := make_blank(PackedStringArray(OPEN))
	s.turn = 1
	return s


func _term(odds: Dictionary, label: String) -> int:
	for t in odds.breakdown:
		if t[0] == label:
			return t[1]
	return 0


func test_damage_items() -> void:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(2, 2))
	var t := _add(s, "runner", Types.Team.ENEMY, Vector2i(4, 2))
	t.max_hp = 40
	t.hp = 40
	_gear(u, ["pilot_light"])
	GearFx.after_shot(s, u, t, true, false, 3)
	assert_eq(Hazards.cells_of(s, "fire").size(), 0, "no Wick on a target that isn't Burning")
	t.status["burning"] = 2
	GearFx.after_shot(s, u, t, true, false, 3)
	assert_eq(Hazards.cells_of(s, "fire").size(), 2, "Wick lights the tiles behind a Burning target")
	_gear(u, ["hollow_points"])
	_hit(s, u, t, 3)
	assert_true(not t.status.has("k_skip_turn"), "Pin shot needs a Suppressed target")
	t.status["suppressed"] = Combat.phase_index(s) + 2
	_hit(s, u, t, 3)
	assert_true(t.status.get("k_skip_turn", false), "Pin shot stuns a Suppressed target")
	assert_true(not GearFx.is_suppressed(s, t), "and uses the Suppress up")
	t.status.erase("k_skip_turn")
	_gear(u, ["shock_rounds"])
	_hit(s, u, t, 3)
	assert_true(not t.status.has("k_skip_turn"), "without it a Suppress is only a Suppress")


func test_aim_items() -> void:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(2, 2))
	var near := _add(s, "runner", Types.Team.ENEMY, Vector2i(4, 2))
	var far := _add(s, "runner", Types.Team.ENEMY, Vector2i(10, 2))
	far.max_hp = 40
	far.hp = 40
	_gear(u, ["spotter_scope", "match_rounds"])
	assert_eq(_term(Combat.hit_chance(s, u, far, u.pos, false), "Dead reckoning"), 0, "not unless Marked")
	far.status["tagged"] = Combat.phase_index(s) + 2
	assert_eq(_term(Combat.hit_chance(s, u, far, u.pos, false), "Dead reckoning"), 100, "a Marked enemy can't be missed")
	GearFx.after_shot(s, u, far, true, false, 3)
	assert_true(Combat.has_status(s, near, "tagged") == false, "the second Mark only reaches enemies within 3 tiles")
	var friend := _add(s, "runner", Types.Team.ENEMY, Vector2i(11, 3))
	GearFx.after_shot(s, u, far, true, false, 3)
	assert_true(Combat.has_status(s, friend, "tagged"), "Dead reckoning Marks the nearest other enemy")
	var first := far.hp
	GearFx.after_shot(s, u, far, true, false, 4)
	GearFx.after_shot(s, u, far, true, false, 4)
	assert_eq(far.hp, first - 2 * (3 + Combat.MARK_DAMAGE), "Tight group repeats the first hit's damage on later hits")


func test_status_plating_halves_the_right_attacker() -> void:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(2, 2))
	var e := _add(s, "spitter", Types.Team.ENEMY, Vector2i(8, 2))
	_gear(u, ["plated_rig"])
	assert_eq(GearFx.damage_taken(s, u, 6, e), 6, "an ordinary enemy hits in full")
	e.status["suppressed"] = Combat.phase_index(s) + 2
	assert_eq(GearFx.damage_taken(s, u, 6, e), 3, "a Suppressed one for half")
	_gear(u, ["flame_coat"])
	assert_eq(GearFx.damage_taken(s, u, 6, e), 6, "the coat reads fire, not Suppress")
	e.status["burning"] = 2
	assert_eq(GearFx.damage_taken(s, u, 6, e), 3, "a Burning enemy for half")


func test_choke_passes_every_status_on() -> void:
	var s := _state()
	var u := _add(s, "breacher", Types.Team.PLAYER, Vector2i(2, 2))
	var t := _add(s, "brute", Types.Team.ENEMY, Vector2i(4, 2))
	var o := _add(s, "brute", Types.Team.ENEMY, Vector2i(5, 2))
	_gear(u, ["choke"])
	t.status["tagged"] = Combat.phase_index(s) + 2
	t.status["burning"] = 2
	t.status["suppressed"] = Combat.phase_index(s) + 2
	_hit(s, u, t, 2)
	assert_eq(GearFx.status_count(s, o), 3, "Mark, Burning and Suppress all carried")


## A payoff reads what the shot found and what the same hit puts on, so a pair of linked items pays at once.
func test_a_status_pays_out_on_the_hit_that_makes_it() -> void:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(2, 2))
	var t := _add(s, "brute", Types.Team.ENEMY, Vector2i(6, 2))
	t.max_hp = 50
	t.hp = 50
	_gear(u, ["laser_sight", ["headhunter", 1]])
	_hit(s, u, t, 3)
	assert_eq(t.hp, 47 - Combat.MARK_DAMAGE, "the hit that Marks lands twice")
	assert_true(GearFx.is_marked(s, t), "and Open contract keeps the Mark")


func test_a_second_landing_goes_on_when_the_first_one_killed() -> void:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(2, 2))
	var t := _add(s, "runner", Types.Team.ENEMY, Vector2i(6, 2))
	var near := _add(s, "brute", Types.Team.ENEMY, Vector2i(8, 2))
	var far := _add(s, "brute", Types.Team.ENEMY, Vector2i(11, 5))
	_gear(u, ["headhunter"])
	GearFx._mark(s, t, 2, u)
	GearFx.before_shot(s, u, t)
	t.hp = 0
	GearFx.after_shot(s, u, t, true, false, 3)
	assert_eq(near.hp, near.max_hp - 3, "the nearest enemy takes the second landing")
	assert_eq(far.hp, far.max_hp, "and nobody else")


## A status made by this turn's shot is still there for the next turn's.
func test_soldier_statuses_last_until_their_next_turn() -> void:
	var s := _state()
	s.phase = Types.Phase.TEAM
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(2, 2))
	var t := _add(s, "brute", Types.Team.ENEMY, Vector2i(6, 2))
	GearFx._mark(s, t, 1, u)
	GearFx._suppress(s, u, t)
	GearFx.ignite(s, u, t, 1)
	s.turn += 1
	GearFx.on_team_phase_start(s)
	assert_eq(GearFx.status_count(s, t), 3, "Marked, Burning and Suppressed on the next turn")


func test_ember_plating_ignites_attackers() -> void:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(2, 2))
	var e := _add(s, "runner", Types.Team.ENEMY, Vector2i(3, 2))
	_gear(u, ["ember_plating"])
	Rules.deal_damage(s, u, 2, e)
	assert_true(GearFx.is_burning(s, e), "attacker Burning")


func test_leech_rounds_mark_for_infection() -> void:
	var s := _state()
	var u := _add(s, "vector", Types.Team.PLAYER, Vector2i(2, 2))
	var t := _add(s, "brute", Types.Team.ENEMY, Vector2i(6, 2))
	t.max_hp = 50
	t.hp = 50
	_gear(u, ["leech_rounds"])
	u.infection = 30
	u.hp = u.max_hp - 2
	GearFx.after_shot(s, u, t, true, false, 3)
	assert_eq(u.hp, u.max_hp - 2, "no heal")
	assert_true(Combat.has_status(s, t, "tagged"), "the hit Marks the target")
	assert_true(u.infection > 30, "and took Infection")


func test_overclocked_melee() -> void:
	var s := _state()
	var u := _add(s, "trooper", Types.Team.PLAYER, Vector2i(2, 2))
	_gear(u, ["trench_maul"])
	assert_eq(Kit.ability_cooldown(u, "bash", 1), 1, "the maul as found keeps the cooldown")
	_gear(u, [["trench_maul", 1]])
	assert_eq(Kit.ability_cooldown(u, "bash", 1), 0, "Back swing bashes every turn")
	_gear(u, [["reaper_blade", 1]])
	assert_true(Kit.has_perk(u, "cleave"), "Full circle")

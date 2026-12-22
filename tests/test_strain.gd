extends TestCase
## The Strain layer: every mutation's role and effect, Machine mutations, and the body parts the
## model wears (progression/mutation_data.gd, kit.gd, mutations.gd, grafts.gd).

const OPEN := ["..........", "..........", "..........", "........##", "........#."]
const TIER_AT := {"exposed": 30, "mutating": 55, "critical": 80}


## A 1-player run in Act 2, in the NODE phase.
func _run(kind := "trooper", act := 2) -> RunState:
	var run := RunRules.new_run(1, 41, {}, {0: kind})
	GearRun.init_run(run)
	run.act = act
	run.phase = RunState.Phase.NODE
	run.supplies = 200
	return run


func _rec(run: RunState) -> Dictionary:
	return run.squad()[0]


## Blank open map, team phase on turn 1, one soldier at (0, 0) with `ids` mutated and awake.
func _state(ids: Array, infection := -1) -> GameState:
	var s := make_blank(PackedStringArray(OPEN))
	s.turn = 1
	s.phase = Types.Phase.TEAM
	var u := s.add_unit(UnitData.make("trooper", Types.Team.PLAYER), Vector2i(0, 0))
	u.owner_player = 0
	u.actions_left = Types.ACTIONS_PER_TURN
	var p := Progression.new_record("trooper")
	var need := 0
	for id in ids:
		p.mutations[MutationData.get_def(id).slot] = id
		if not MutationData.is_machine(id):
			need = maxi(need, TIER_AT[MutationData.get_def(id).slot])
	Progression.apply_record(u, p)
	u.infection = need if infection < 0 else infection
	Infection.sync_passives(u)
	Kit.refresh_stats(s, u)
	s.add_unit(UnitData.make("runner", Types.Team.ENEMY), Vector2i(9, 4))
	return s


func _me(s: GameState) -> Unit:
	return s.living(Types.Team.PLAYER)[0]


func _foe(s: GameState, at: Vector2i, kind := "runner") -> Unit:
	var f := s.add_unit(UnitData.make(kind, Types.Team.ENEMY), at)
	f.max_hp = 30
	f.hp = 30
	return f


func _wear(u: Unit, slot: String, id: String) -> void:
	u.status["grafts"] = {slot: id}


func test_table_has_six_a_slot_and_every_role() -> void:
	var by_role := {}
	for slot in MutationData.SLOTS:
		assert_eq(MutationData.MUTATIONS.values().filter(func(m): return m.slot == slot).size(), 6, "%s size" % slot)
	for id in MutationData.MUTATIONS:
		var m := MutationData.get_def(id)
		by_role[m.role] = int(by_role.get(m.role, 0)) + 1
		assert_true(m.name != "" and m.desc != "" and m.drawback != "", "%s has text" % id)
		assert_true(Progression.TAGS.has(m.tag), "%s tag" % id)
		assert_true(GearData.ROLES.has(m.role), "%s role" % id)
		for l in m.takes + m.makes:
			assert_true(GearData.LINKS.has(l), "%s link %s" % [id, l])
		if m.role == "payoff":
			assert_true(not m.takes.is_empty(), "%s pays off something" % id)
	for role in GearData.ROLES:
		assert_true(int(by_role.get(role, 0)) >= 2, "two or more of role %s" % role)


func test_machine_works_clean_and_costs_no_infection() -> void:
	var run := _run()
	var r := _rec(run)
	Progression.graft(r, "servo_arm")
	assert_eq(r.infection, 0, "adds no Infection")
	Progression.graft(r, "acid_spit")
	assert_eq(r.infection, 15, "a Bloom one does")
	Progression.full_cure(r)
	assert_eq(r.prog.mutations, {"exposed": "servo_arm"}, "a cure burns out the Bloom, hardware stays")
	var s := _state(["servo_arm"])
	assert_true(Kit.awake(_me(s), "servo_arm"), "works at 0 Infection")
	assert_eq(Grafts.of_unit(_me(s)), {"arm": "servo_arm"}, "the model wears it")


func test_scream_jams_machine_parts() -> void:
	var s := _state(["servo_arm"])
	var u := _me(s)
	var shrieker := s.add_unit(UnitData.make("shrieker", Types.Team.ENEMY), Vector2i(3, 0))
	s.phase = Types.Phase.ENEMY
	Grafts.jam(s, shrieker, 6.0)
	assert_true(not Grafts.gadget_free(s, u), "jammed")
	assert_true(s.log.any(func(e): return e.type == "jammed"), "jam event")


func test_spore_sense_marks_the_nearest_enemy() -> void:
	var s := _state(["spore_sense"])
	var near := _foe(s, Vector2i(3, 0))
	var far := _foe(s, Vector2i(6, 0))
	Kit.on_team_phase_start(s)
	assert_true(GearFx.is_marked(s, near), "nearest is Marked")
	assert_true(not GearFx.is_marked(s, far), "only one")


func test_barbed_hide_hurts_and_suppresses() -> void:
	var s := _state(["barbed_hide"])
	var foe := _foe(s, Vector2i(1, 0))
	Kit.after_melee(s, foe, _me(s), 3)
	assert_eq(foe.hp, 30 - MutationData.BARB_DAMAGE, "3 back")
	assert_true(GearFx.is_suppressed(s, foe), "and Suppressed")


func test_bone_magazine_shots_hit_harder() -> void:
	var s := _state(["bone_magazine"])
	var u := _me(s)
	Ammo.setup(u)
	u.status["ammo"] = 0
	Ammo.bone_shot(s, u)
	assert_eq(Kit.shot_damage(s, u, null, 4), 6, "+2 on an empty magazine")
	u.status["ammo"] = 1
	Ammo.bone_shot(s, u)
	assert_eq(Kit.shot_damage(s, u, null, 4), 4, "not on a loaded one")


func test_leech_bite_pays_per_status() -> void:
	var s := _state(["leech_bite"])
	var u := _me(s)
	var foe := _foe(s, Vector2i(1, 0), "guard" if UnitData.ENEMIES.has("guard") else "runner")
	GearFx._mark(s, foe, 3, u)
	GearFx.suppress_from(s, u, foe)
	var before := u.infection
	for i in 20:   # until a full hit lands
		foe.hp = 30
		u.actions_left = 2
		u.infection = 60
		assert_eq(Rules.validate(s, {"type": Types.MUTATION, "unit": u.id, "mutation": "leech_bite", "target": foe.id}), "", "usable")
		Rules.apply(s, {"type": Types.MUTATION, "unit": u.id, "mutation": "leech_bite", "target": foe.id})
		var strike: Dictionary = s.log.filter(func(e): return e.type == "ability" and e.ability == "bloom_claw")[-1]
		if strike.hit and not strike.graze:
			assert_true(30 - foe.hp >= GraftData.CLAW_DAMAGE.x + 2 * MutationData.LEECH_PER_STATUS, "2 more for each status: %d" % (30 - foe.hp))
			assert_true(u.infection < 60, "Infection drops: %d" % u.infection)
			return
	assert_true(false, "never hit (from %d)" % before)


func test_hydraulic_legs_land_on_an_enemy_once_a_turn() -> void:
	var s := _state(["hydraulic_legs"])
	var u := _me(s)
	var foe := _foe(s, Vector2i(5, 0))
	assert_true(Rules.apply(s, {"type": Types.MOVE, "unit": u.id, "to": Vector2i(4, 0)}), "run up")
	assert_eq(foe.hp, 30 - MutationData.DROP_DAMAGE, "4 damage")
	assert_true(foe.status.get("k_skip_turn", false) and GearFx.is_suppressed(s, foe), "stunned and Suppressed")
	Grafts.after_move(s, u, 5)
	assert_eq(foe.hp, 30 - MutationData.DROP_DAMAGE, "once a turn")
	assert_true(Grafts.climbs(u), "ladders are a normal step")


func test_rampage_claws_everything_on_the_way() -> void:
	var s := _state(["rampage"])
	var u := _me(s)
	u.aim = 200
	var a := _foe(s, Vector2i(2, 1))
	var b := _foe(s, Vector2i(4, 1))
	assert_true(Rules.apply(s, {"type": Types.MUTATION, "unit": u.id, "mutation": "rampage", "cell": Vector2i(5, 0)}), "rampage")
	assert_true(a.hp < 30 and b.hp < 30, "both clawed")
	assert_eq(u.pos, Vector2i(5, 0), "at the end of the run")


func test_bloom_splashes_and_passes_statuses_on() -> void:
	var s := _state(["bloom"])
	var u := _me(s)
	var biter := _foe(s, Vector2i(1, 0))
	var other := _foe(s, Vector2i(0, 1))
	GearFx._mark(s, biter, 3, u)
	Rules.deal_damage(s, u, 2, biter)
	assert_eq(other.hp, 30 - MutationData.BLOOM_SPLASH - Combat.MARK_DAMAGE, "3 to everyone adjacent, 2 more for the Mark it just got")
	assert_true(GearFx.is_marked(s, other), "and the attacker's Mark")


func test_flies_hit_marked_harder_and_move_on() -> void:
	var s := _state(["flies"])
	var u := _me(s)
	var a := _foe(s, Vector2i(3, 0))
	var b := _foe(s, Vector2i(5, 0))
	Rules.deal_damage(s, a, 3, u)
	assert_eq(a.hp, 27, "plain hit")
	GearFx._mark(s, a, 3, u)
	Rules.deal_damage(s, a, 3, u)
	assert_eq(a.hp, 27 - 3 - Combat.MARK_DAMAGE - MutationData.FLIES_BONUS, "the Mark, and 2 more")
	Rules.deal_damage(s, a, 50, u)
	assert_true(GearFx.is_marked(s, b), "the Mark moves on")


func test_patient_zero_first_mutation_is_free() -> void:
	var s := _state(["acid_spit", "patient_zero"])
	var u := _me(s)
	var foe := _foe(s, Vector2i(3, 0))
	var a := {"type": Types.MUTATION, "unit": u.id, "mutation": "acid_spit", "target": foe.id}
	assert_true(Rules.apply(s, a), "spit")
	assert_eq(u.actions_left, 2, "no action")
	assert_eq(u.infection, 80, "no Infection")
	assert_true(Rules.apply(s, a), "again")
	assert_eq(u.actions_left, 1, "the second costs one")


func test_plated_ribs_halve_spitter_infection() -> void:
	var s := _state([])
	var u := _me(s)
	_wear(u, "chest", "plated_ribs")
	var spitter := s.add_unit(UnitData.make("spitter", Types.Team.ENEMY), Vector2i(2, 2))
	var plain := _state([])
	var pu := _me(plain)
	var ps := plain.add_unit(UnitData.make("spitter", Types.Team.ENEMY), Vector2i(2, 2))
	Infection.on_damaged(s, u, spitter, 2)
	Infection.on_damaged(plain, pu, ps, 2)
	assert_true(u.infection > 0 and u.infection < pu.infection, "halved: %d vs %d" % [u.infection, pu.infection])


func test_targeting_optic_marks_a_second_enemy() -> void:
	var s := _state([])
	var u := _me(s)
	_wear(u, "head", "targeting_optic")
	var a: Unit = s.add_unit(UnitData.make("runner", Types.Team.ENEMY), Vector2i(4, 0))
	var b: Unit = s.add_unit(UnitData.make("runner", Types.Team.ENEMY), Vector2i(5, 1))
	Grafts.after_shot(s, u, a)
	assert_true(Combat.has_status(s, b, "tagged"), "the neighbour is painted")
	assert_true(not Combat.has_status(s, a, "tagged"), "the target itself is left to the shot")


func test_plated_ribs_cap_a_hit_and_vent_the_rest() -> void:
	var s := _state([])
	var u := _me(s)
	_wear(u, "chest", "plated_ribs")
	var foe: Unit = s.add_unit(UnitData.make("runner", Types.Team.ENEMY), Vector2i(1, 0))
	foe.max_hp = 20
	foe.hp = 20
	var hp := u.hp
	Rules.deal_damage(s, u, 7, foe)
	assert_eq(u.hp, hp - GraftData.RIBS_CAP, "one hit takes at most 3")
	assert_eq(foe.hp, 20 - 4, "the excess vents at the attacker")


func test_servo_arm_first_gadget_is_free() -> void:
	var s := _state(["servo_arm"])
	var u := _me(s)
	assert_true(Grafts.gadget_free(s, u), "first one is free")
	assert_true(not Grafts.gadget_free(s, u), "then it costs")


func test_hydraulic_legs_climb_ladders_for_one() -> void:
	var g := Grid.from_rows(PackedStringArray(["....", "...."]))
	g.levels.resize(g.width * g.height)
	g.levels[1] = 1
	g.ladders[Vector2i(0, 0)] = true
	assert_eq(g.step_cost(Vector2i(0, 0), Vector2i(1, 0)), Grid.LADDER_COST, "ladder")
	assert_eq(g.step_cost(Vector2i(0, 0), Vector2i(1, 0), {}, false, true), 1, "free climb")


func test_mutations_link_into_the_build() -> void:
	var r := _rec(_run())
	Progression.graft(r, "kindled_spores")
	assert_true(GearTags.links(r).makes.has("Burn"), "rewards read what a mutation makes")


func test_depot_sells_a_machine_mutation() -> void:
	var run := _run()
	var ns := NodeRules.enter(run, "depot")
	var i: int = ns.stock.find_custom(func(e): return e.type == "mutation")
	assert_true(i >= 0, "one in stock")
	var id: String = ns.stock[i].id
	assert_true(MutationData.is_machine(id), "a Machine one")
	assert_true(NodeRules.apply(run, {"type": "node_buy", "player": 0, "index": i, "soldier": _rec(run).id}), "bought")
	assert_true(Progression.mutations_of(_rec(run)).has(id), "fitted")
	assert_eq(run.supplies, 200 - Depot.price_of(run, ns.stock[i]), "paid")
	assert_true(not MutationData.regular_pool("exposed").has("servo_arm"), "never in the reward pool")


func test_choir_stall_roots_a_critical_mutation() -> void:
	var run := _run()
	NodeRules.enter(run, "event", "choir_stall")
	var r := _rec(run)
	assert_true(NodeRules.apply(run, {"type": "node_choose", "player": 0, "option": "root", "soldier": r.id}), "chosen")
	assert_true(r.prog.mutations.has("critical"), "took root")


func test_old_save_grafts_become_mutations() -> void:
	var r := _rec(_run())
	r.prog.mutations = {"exposed": "lure_scent", "strain": "flies"}
	r.prog["grafts"] = {"arm": "servo_arm", "legs": "runner_legs"}
	r.prog["bond"] = {}
	Progression.migrate(r)
	assert_eq(r.prog.mutations, {"critical": "flies", "exposed": "servo_arm"}, "kept what still exists, first come first served")
	assert_true(not r.prog.has("grafts") and not r.prog.has("bond"), "old keys gone")


func test_echo_wears_its_grafts() -> void:
	var s := _state([])
	var plain := Story.setup_echo(s, {"key": "a", "kind": "trooper", "name": "Reyes"})
	var dressed := Story.setup_echo(s, {"key": "b", "kind": "trooper", "name": "Okafor",
		"grafts": {"arm": "bloom_limb", "chest": "plated_ribs", "legs": "hydraulic_legs"}})
	assert_eq(Grafts.of_unit(dressed).size(), 3, "wears them")
	assert_eq(dressed.max_hp, plain.max_hp + Story.ECHO_BLOOM_HP, "Bloom parts make it tougher")
	assert_eq(dressed.mobility, plain.mobility - 2, "Machine parts slow it")

extends TestCase
## Equipment system: data, loadout rules, tags, reward offers, actions, mission stamping.


func make_run(seed: int = 7) -> Dictionary:
	GearTags.set_progression(null)  # gear alone unless a test installs a fake
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var run := {"supplies": 60, "act": 1, "rng": rng, "soldiers": [
		{"id": 1, "kind": "trooper", "player": 0}, {"id": 2, "kind": "hazmat", "player": 0},
		{"id": 3, "kind": "medic", "player": 1}, {"id": 4, "kind": "breacher", "player": 1},
	]}
	GearRun.init_run(run)
	return run


func test_item_tables_are_consistent() -> void:
	assert_eq(GearData.ITEMS.size(), 66, "items")
	assert_eq(GearData.KEYSTONES.size(), 10, "keystones")
	for id in GearData.ITEMS:
		var d: Dictionary = GearData.ITEMS[id]
		assert_true(GearData.TAGS.has(d.tag), "%s tag" % id)
		assert_true(GearData.SLOTS.has(d.slot), "%s slot" % id)
		assert_true(["common", "uncommon", "rare"].has(d.rarity), "%s rarity" % id)
		assert_true(d.desc != "" and d.desc_mk2 != "", "%s text" % id)
		assert_true(d.desc != d.desc_mk2 or GearData.CONSUMABLES.has(id), "%s Mk II must change something" % id)
	for t in GearData.TAGS:
		assert_true(GearData.items_with(t).size() >= 4, "%s has 4+ items" % t)
	for id in GearData.KEYSTONES:
		assert_true(GearData.TAGS.has(GearData.KEYSTONES[id].tag), "%s tag" % id)
		assert_eq(GearData.slot_of(id), "keystone", "%s slot" % id)
	assert_eq(GearData.price("laser_sight"), 35, "common price")
	assert_eq(GearData.price("ks_warrant"), -1, "keystones not sold")
	assert_eq(GearData.upgrade_price("echo_array"), 50, "rare upgrade")


func test_equip_duplicate_upgrades_and_replace_goes_to_stash() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[1]
	assert_eq(Loadout.equip(run, r, "laser_sight").mode, "equip", "empty slot")
	assert_eq(Loadout.equip(run, r, "laser_sight").mode, "upgrade", "duplicate")
	assert_eq(Loadout.mk_of(r, "laser_sight"), 2, "now Mk II")
	var res := Loadout.equip(run, r, "echo_array")
	assert_eq(res.mode, "replace", "same slot")
	assert_eq(Loadout.stash(run), [{"id": "laser_sight", "mk": 2}], "old item kept at Mk II in stash")
	# Another soldier takes it from the stash.
	Loadout.take_from_stash(run, run.soldiers[0], 0)
	assert_eq(Loadout.mk_of(run.soldiers[0], "laser_sight"), 2, "teammate gets the Mk II")
	assert_true(Loadout.stash(run).is_empty(), "stash emptied")


func test_full_stash_scraps_for_supplies() -> void:
	var run := make_run()
	for i in GearData.STASH_SIZE:
		assert_true(Loadout.stash_add(run, "bipod"), "stash slot %d" % i)
	var before: int = run.supplies
	var r: Dictionary = run.soldiers[0]
	Loadout.equip(run, r, "kevlar_vest")
	var res := Loadout.equip(run, r, "plated_rig")
	assert_true(res.scrapped, "scrapped")
	assert_eq(run.supplies, before + Loadout.SCRAP_SUPPLIES, "scrap value")


func test_take_from_full_stash_swaps_without_loss() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[0]
	Loadout.equip(run, r, "kevlar_vest")
	for i in GearData.STASH_SIZE:
		Loadout.stash_add(run, "bipod" if i < 3 else "plated_rig")
	var res := Loadout.take_from_stash(run, r, 3)
	assert_true(not res.scrapped, "swap fits in the freed slot")
	assert_eq(Loadout.item_at(r, "body").id, "plated_rig", "equipped")
	assert_true(Loadout.stash(run).has({"id": "kevlar_vest", "mk": 1}), "vest in stash")


func test_tag_counts_and_a_single_keystone() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[1]
	Loadout.equip(run, r, "laser_sight")
	Loadout.equip(run, r, "signal_drum")
	assert_eq(GearTags.counts(r).get("Mark"), 2, "two Mark")
	Loadout.equip(run, r, "kevlar_vest")
	Loadout.equip(run, r, "plated_rig")  # replaces vest; still one Guard
	assert_eq(GearTags.counts(r).get("Guard"), 1, "replace keeps count")
	Loadout.equip(run, r, "ks_warrant")
	Loadout.equip(run, r, "ks_aegis")
	assert_eq(Loadout.item_at(r, "keystone").id, "ks_aegis", "one Keystone at a time")
	Loadout.equip(run, r, "ks_aegis")
	assert_eq(Loadout.mk_of(r, "ks_aegis"), 1, "and it has no Mk II")


func test_progression_tags_add_on_top() -> void:
	var run := make_run()
	var fake := FakeProgression.new()
	GearTags.set_progression(fake)
	var r: Dictionary = run.soldiers[1]
	Loadout.equip(run, r, "laser_sight")
	Loadout.equip(run, r, "bipod")  # replaces laser sight (same slot)
	Loadout.equip(run, r, "signal_drum")
	var c := GearTags.counts(r)
	assert_eq(c.get("Mark"), 2, "gear 1 + perk 1")
	assert_eq(c.get("Overwatch"), 2, "gear 1 + perk 1")
	GearTags.set_progression(null)


func test_starting_kit_offers_deployment_orders() -> void:
	var run := make_run()
	GearRun.starting_kit_offers(run)
	assert_eq(GearRun.reward_source(run), "kit", "source is the kit")
	for r in run.soldiers:
		var cards: Array = GearRun.offer_for(run, r.id).cards
		assert_eq(cards.size(), 3, "three orders")
		assert_true(cards.all(func(c): return c.kind == "order" and not c.contents.is_empty()), "filled orders")
		var ids := cards.map(func(c): return c.id)
		assert_eq(ids.size(), 3, "ids")
		assert_true(ids[0] != ids[1] and ids[1] != ids[2] and ids[0] != ids[2], "different orders")
		assert_true(not DeployOrders.is_risky(ids[0]), "first is clean")
		assert_true(DeployOrders.is_risky(ids[1]), "second deploys infected")
		for c in cards:
			for item in c.contents:
				if item.kind == "gear":
					assert_true(item.rarity != "common" or c.id == "quartermaster", "kit beats a post-fight Common")


func test_deployment_orders_grant_bundle_and_infection() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[0]
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var qm := DeployOrders.build(rng, r, "quartermaster")
	assert_eq(qm.contents.size(), 2, "two items")
	assert_true(GearData.slot_of(qm.contents[0].id) != GearData.slot_of(qm.contents[1].id), "different slots")
	assert_true(GearData.CLASS_LANES[r.kind].has(qm.contents[0].tags[0]), "first in a class lane")
	var cache := DeployOrders.build(rng, r, "bloom_cache")
	assert_eq(cache.contents[0].rarity, "rare", "a Rare")
	GearRun.offers(run)[int(r.id)] = {"source": "kit", "cards": [qm, cache]}
	assert_eq(GearRun.validate(run, {"type": "gear_pick", "player": 0, "soldier": r.id, "card": -1}), "Pick a deployment order", "no skipping orders")
	assert_true(GearRun.apply(run, {"type": "gear_pick", "player": 0, "soldier": r.id, "card": 1}), "take the cache")
	assert_true(Loadout.has_item(r, cache.contents[0].id), "Rare equipped")
	assert_eq(int(r.infection), DeployOrders.ORDERS.bloom_cache.infection, "deploys infected")
	var r2: Dictionary = run.soldiers[1]
	GearRun.offers(run)[int(r2.id)] = {"source": "kit", "cards": [DeployOrders.build(rng, r2, "quartermaster")]}
	assert_true(GearRun.apply(run, {"type": "gear_pick", "player": 0, "soldier": r2.id, "card": 0}), "take the pair")
	assert_eq(Loadout.equipped(r2).size(), 2, "both items equipped")
	assert_eq(int(r2.get("infection", 0)), 0, "clean")


func test_field_kit_adds_a_fourth_order() -> void:
	var run := make_run()
	run.meta = {"packs": ["field_kit"]}
	GearRun.starting_kit_offers(run)
	assert_eq(GearRun.offer_for(run, run.soldiers[0].id).cards.size(), 4, "four orders")


func test_reward_pick_skip_and_ownership() -> void:
	var run := make_run()
	GearRun.on_fight_won(run, "skirmish")
	assert_eq(GearRun.offers(run).size(), 4, "one offer per soldier")
	assert_eq(GearRun.validate(run, {"type": "gear_pick", "player": 1, "soldier": 1, "card": 0}), "Not your soldier", "ownership")
	var before: int = run.supplies
	assert_true(GearRun.apply(run, {"type": "gear_pick", "player": 0, "soldier": 1, "card": -1}), "skip")
	assert_eq(run.supplies, before + GearRun.SKIP_SUPPLIES, "skip gives +10")
	assert_true(not GearRun.apply(run, {"type": "gear_pick", "player": 0, "soldier": 1, "card": 0}), "already picked")
	for id in [2, 3, 4]:
		var cards: Array = GearRun.offer_for(run, id).cards
		var pick := cards.find_custom(func(c): return c.kind != "consumable")
		var p: int = run.soldiers[id - 1].player
		assert_true(GearRun.apply(run, {"type": "gear_pick", "player": p, "soldier": id, "card": maxi(pick, 0)}), "pick %d" % id)
	assert_true(GearRun.all_picked(run), "all done")


func test_boss_offers_are_rare_and_nest_has_one_rare() -> void:
	var run := make_run()
	GearRun.on_fight_won(run, "boss")
	for r in run.soldiers:
		for c in GearRun.offer_for(run, r.id).cards:
			assert_eq(c.rarity, "rare", "boss card rare")
	run.gear.offers.clear()
	GearRun.on_fight_won(run, "nest")
	for r in run.soldiers:
		var c: Dictionary = GearRun.offer_for(run, r.id).cards[0]
		assert_true(c.kind == "gear" and c.rarity == "rare", "nest rare")


func test_offers_lean_on_build_and_keep_a_pivot() -> void:
	var run := make_run(99)
	var r: Dictionary = run.soldiers[1]
	Loadout.equip(run, r, "laser_sight")
	Loadout.equip(run, r, "flare_launcher")
	run.gear.fights_won = 3
	var on_build := 0
	var total := 0
	for i in 60:
		var cards := GearRun.roll_offer(run, r, "skirmish")
		var have := GearTags.links(r)
		var gear := cards.filter(func(c): return c.kind == "gear")
		assert_true(gear.any(func(c): return GearTags.connects(c.id, have)), "a card that plugs in")
		assert_true(cards.any(func(c): return c.kind != "gear" or not GearTags.connects(c.id, have)), "a card that doesn't")
		total += gear.size()
		on_build += gear.filter(func(c): return GearTags.connects(c.id, have)).size()
		var ids := cards.map(func(c): return c.get("id", ""))
		for id in ids:
			if id != "":
				assert_eq(ids.count(id), 1, "no duplicate card")
	assert_true(on_build * 100 / total >= 35, "gear leans on what the soldier makes (%d of %d)" % [on_build, total])


func test_act_two_boss_offers_keystones() -> void:
	var run := make_run(5)
	run.act = 2
	GearRun.on_fight_won(run, "boss")
	for r in run.soldiers:
		var cards: Array = GearRun.offer_for(run, r.id).cards.filter(func(c): return c.rarity == "keystone")
		assert_eq(cards.size(), 3, "three Keystones")
		assert_true(cards.any(func(c): return c.id != cards[0].id), "different ones")


## A save from before the item cut: gone items leave their slots empty, and the rest stays.
func test_old_saves_drop_cut_items() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[0]
	Loadout.equip(run, r, "laser_sight")
	Loadout.of(r).slots["ammo"] = {"id": "tracer_rounds", "mk": 1}
	Loadout._migrate(Loadout.of(r))
	assert_eq(Loadout.item_at(r, "ammo"), null, "the cut item is gone")
	assert_eq(Loadout.item_at(r, "weapon").id, "laser_sight", "the rest stays")


func test_pity_raises_rare_odds() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var rares_base := 0
	var rares_pity := 0
	for i in 2000:
		if GearDraw.roll_rarity(rng, 1, 0) == "rare":
			rares_base += 1
		if GearDraw.roll_rarity(rng, 1, 20) == "rare":
			rares_pity += 1
	assert_true(rares_base > 50 and rares_base < 160, "about 5%% rare (%d)" % rares_base)
	assert_true(rares_pity > rares_base * 3, "pity helps (%d vs %d)" % [rares_pity, rares_base])


func test_offers_are_deterministic_for_peers() -> void:
	var a := make_run(42)
	var b := make_run(42)
	GearRun.on_fight_won(a, "skirmish")
	GearRun.on_fight_won(b, "skirmish")
	assert_eq(var_to_str(a.gear.offers), var_to_str(b.gear.offers), "same seed, same cards")


func test_consumable_pockets_stack_and_fill() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[2]
	Loadout.of(r).pockets = [null, null]  # drop the starting medkit
	assert_true(Loadout.add_consumable(r, "medkit", 2), "first pocket")
	assert_true(Loadout.add_consumable(r, "medkit", 1), "stacks")
	assert_true(Loadout.add_consumable(r, "frag_grenade", 2), "second pocket")
	assert_true(not Loadout.can_add_consumable(r, "flashbang"), "pockets full")
	Loadout.equip(run, r, "exo_frame")
	assert_eq(Loadout.pockets(r).size(), 3, "exo frame gives a third pocket")
	assert_true(Loadout.add_consumable(r, "flashbang"), "third pocket")
	assert_true(Loadout.use_consumable(r, "medkit"), "use")
	assert_eq(Loadout.pockets(r)[0].charges, 2, "charge spent")


func test_apply_to_unit_stamps_stats_and_tags() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[0]
	Loadout.equip(run, r, "laser_sight")
	Loadout.equip(run, r, "laser_sight")
	Loadout.equip(run, r, "exo_frame")
	var u := UnitData.make("trooper", Types.Team.PLAYER)
	var mob := u.mobility
	var def := u.defense
	GearRun.apply_to_unit(u, r)
	assert_eq(u.mobility, mob, "exo frame adds no flat move")
	assert_eq(u.defense, def, "or defense")
	assert_eq(u.hp, u.max_hp, "full HP")
	assert_eq(u.status.gear_tags, {"Mark": 1, "Close": 1}, "tags stamped")
	assert_eq(GearTags.unit_counts(u).get("Mark"), 1, "live count")
	var v := Unit.from_dict(u.to_dict())
	assert_eq(v.status.gear, u.status.gear, "survives snapshot")


class FakeProgression:
	extends RefCounted

	func tag_counts(_record) -> Dictionary:
		return {"Mark": 1, "Overwatch": 1}

	func unit_tag_counts(_u) -> Dictionary:
		return {}


func test_run_state_kit_rewards_and_doctrine_vote() -> void:
	GearTags.set_progression(null)
	var run := RunRules.new_run(2, 321)
	RunRules.start_run(run)
	assert_eq(run.phase, RunState.Phase.REWARD, "starting kit waits in REWARD")
	assert_true(GearRun.has_pending(run), "pending")
	var r: Dictionary = run.soldiers_of(1)[0]
	assert_eq(RunRules.validate(run, {"type": "gear_pick", "player": 0, "soldier": r.id, "card": 0}), "Not your soldier", "owner key")
	for sid in run.gear.offers.keys():
		var rec := run.get_soldier(sid)
		assert_true(RunRules.apply(run, {"type": "gear_pick", "player": rec.owner, "soldier": sid, "card": 0}), "kit pick")
	assert_eq(run.phase, RunState.Phase.MAP, "run moves on once all picked")
	assert_true(run.squad().all(func(x): return Loadout.equipped(x).size() >= 1 or Loadout.gun_id(x) != Weapons.id_for(x.kind)), "everyone deployed with their order")
	assert_eq(GearRun.reward_source(run), "kit", "the kit is still the last source")
	assert_eq(RunRules.validate(run, {"type": "gear_pick", "player": 0, "soldier": r.id, "card": 0}).is_empty(), false, "no picks on the map")
	# A boss opens a Doctrine vote; a split goes to the host.
	run.phase = RunState.Phase.REWARD
	GearRun.on_fight_won(run, "boss")
	var v: Dictionary = GearRun.doctrine_vote(run)
	assert_eq(v.options.size(), 3, "three Doctrines")
	var seen: Array = []
	run.event.connect(func(ev: Dictionary) -> void: seen.append(ev))
	RunRules.apply(run, {"type": "gear_doctrine", "player": 1, "doctrine": v.options[1]})
	assert_eq(seen.size(), 1, "a Doctrine vote tells the reward screen to redraw")
	assert_true(GearRun.has_pending(run), "waits for everyone")
	RunRules.apply(run, {"type": "gear_doctrine", "player": 0, "doctrine": v.options[0]})
	assert_eq(run.modifiers.doctrines, [v.options[0]], "host breaks the split")


func test_field_rations_and_hazard_pay() -> void:
	var run := make_run()
	run["modifiers"] = {"doctrines": ["hazard_pay"]}
	var before: int = run.supplies
	GearRun.on_fight_won(run, "skirmish")
	assert_eq(run.supplies, before + GearRun.HAZARD_PAY, "hazard pay")
	run.gear.offers.clear()
	run.gear.doctrine_vote = {"options": ["field_rations"], "votes": {}}
	GearRun.apply(run, {"type": "gear_doctrine", "player": -1, "doctrine": "field_rations"})
	assert_eq(run.modifiers.heal_after_fight, GearRun.FIELD_RATIONS_HEAL, "rations")


func test_autoplay_actions_settle_rewards() -> void:
	GearTags.set_progression(null)
	var run := RunRules.new_run(2, 99)
	RunRules.start_run(run)
	run.phase = RunState.Phase.REWARD
	GearRun.on_fight_won(run, "boss")
	for a in GearRun.autoplay_actions(run):
		assert_true(RunRules.apply(run, a), "autoplay action %s" % str(a))
	assert_true(not GearRun.has_pending(run), "nothing left pending")


func test_no_gear_changes_max_hp() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[2]
	r["max_hp"] = 6
	r["hp"] = 5
	Loadout.equip(run, r, "exo_frame")
	Loadout.equip(run, r, "exo_frame")
	assert_eq([r.max_hp, r.hp], [6, 5], "Mk II adds no flat HP")


func test_gun_cards_pick_and_swap() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[0]
	run.gear.offers[1] = {"source": "skirmish", "cards": [{"kind": "gun", "id": "battle_rifle", "rarity": "uncommon", "tags": ["Suppress"]}]}
	var wrong: Dictionary = run.soldiers[3]
	run.gear.offers[4] = {"source": "skirmish", "cards": [{"kind": "gun", "id": "battle_rifle", "rarity": "uncommon", "tags": ["Suppress"]}]}
	assert_eq(GearRun.validate(run, {"type": "gear_pick", "player": 1, "soldier": 4, "card": 0}), "", "guns are universal")
	assert_true(GearRun.apply(run, {"type": "gear_pick", "player": 0, "soldier": 1, "card": 0}), "take the gun")
	assert_eq(Loadout.gun(r), "battle_rifle", "carried at once")
	assert_eq(Loadout.gun_id(r), "battle_rifle", "fires it")
	assert_eq(GearTags.counts(r).get("Suppress"), 1, "its tag counts")
	assert_eq(Loadout.gun_pool(r).has("battle_rifle"), false, "not offered again")
	var old_idx := Loadout.stash(run).find_custom(func(it): return it.id == Weapons.id_for("trooper"))
	assert_true(old_idx >= 0, "the gun it replaced waits in the stash")
	assert_true(GearRun.apply(run, {"type": "gear_stash_take", "player": 0, "soldier": 1, "index": old_idx}), "back to the signature rifle")
	assert_eq(Loadout.gun(r), "", "signature")
	assert_eq(GearTags.counts(r).get("Suppress", 0), 0, "tag off with the gun")
	assert_true(Loadout.stash(run).any(func(it): return it.id == "battle_rifle"), "the battle rifle is the spare now")
	assert_eq(GearRun.validate(run, {"type": "gear_unequip", "player": 0, "soldier": 1, "slot": "gun"}), "Nothing equipped there", "a soldier always holds a gun")
	assert_eq(Loadout.gun_id(wrong), Weapons.id_for(wrong.kind), "untouched")


func test_gun_stamps_onto_the_unit_and_survives_a_save() -> void:
	var run := make_run()
	var r: Dictionary = run.soldiers[1]
	Loadout.add_gun(r, "anti_materiel")
	var u := UnitData.make("trooper", Types.Team.PLAYER)
	var dmg := u.damage
	GearRun.apply_to_unit(u, r)
	assert_eq(u.status.weapon, "anti_materiel", "weapon on the unit")
	assert_eq(u.damage, dmg + Vector2i(2, 2), "gun damage")
	assert_eq(u.status.gear_tags, {"Mark": 1}, "gun tag stamped")
	assert_eq(Weapons.id_of(Unit.from_dict(u.to_dict())), "anti_materiel", "survives a snapshot (online sync)")
	var rs := RunRules.new_run(1, 5)
	RunRules.start_run(rs)
	var rec: Dictionary = rs.squad()[0]
	var alt: String = Weapons.alternates_for(rec.kind)[0]
	Loadout.add_gun(rec, alt)
	var back := RunState.from_save_string(rs.save_string())
	assert_eq(Loadout.gun(back.get_soldier(rec.id)), alt, "carried gun saved")
	assert_eq(Loadout.gun_id(back.get_soldier(rec.id)), alt, "gun saved in its slot")


func test_bosses_drop_a_gun() -> void:
	var run := make_run()
	GearRun.on_fight_won(run, "boss")
	for r in run.soldiers:
		var guns: Array = GearRun.offer_for(run, r.id).cards.filter(func(c): return c.kind == "gun")
		assert_eq(guns.size(), 1, "%s gets a gun card" % r.kind)
		assert_true(Weapons.can_carry(r.kind, guns[0].id), "for their class")
	# A gun offer never repeats the gun already in hand.
	run.gear.offers.clear()
	Loadout.take_gun(run.soldiers[0], "battle_rifle")
	assert_true(not Loadout.gun_pool(run.soldiers[0]).has("battle_rifle"), "not offered again")


func test_everyone_starts_with_a_consumable() -> void:
	var run := make_run()
	var want := {"trooper": "frag_grenade", "hazmat": "suppressant_shot", "medic": "triage_dose", "breacher": "demo_charge"}
	for r in run.soldiers:
		assert_eq(Loadout.pockets(r)[0], {"id": want[r.kind], "charges": 3 if r.kind == "medic" else 1}, "%s starter" % r.kind)
		assert_eq(Loadout.pockets(r)[1], null, "one pocket used")
	var odd := {"id": 9, "kind": "mystery", "player": 0}
	run.soldiers.append(odd)
	GearRun.on_recruit(run, odd)
	assert_true(GearData.STARTER_FALLBACK.has(Loadout.pockets(odd)[0].id), "random fallback for other classes")


func test_run_recruits_get_a_starter() -> void:
	var run := RunRules.new_run(1, 3)
	RunRules.start_run(run)
	for r in run.soldiers:
		assert_true(Loadout.pockets(r)[0] != null, "%s (%s) has a starter" % [r.kind, r.status])
	var rec := RunRules.add_recruit(run, 0, "medic")
	assert_eq(Loadout.pockets(rec)[0].id, "triage_dose", "mid-run recruit too")

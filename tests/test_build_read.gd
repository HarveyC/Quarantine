extends TestCase
## Build readability: worn items sorted by role, and what they make and read, on the Loadout screen.


func _record() -> Dictionary:
	var r := {"id": 1, "kind": "trooper", "player": 0}
	var run := {"supplies": 0, "soldiers": [r]}
	for id in ["laser_sight", "chain_link", "headhunter", "steady_hands", "ks_warrant"]:
		Loadout.equip(run, r, id)
	return r


func test_items_sort_by_role() -> void:
	var by := BuildRead.by_role(_record())
	assert_eq(by.source, ["laser_sight"], "source")
	assert_eq(by.relay, ["chain_link"], "relay")
	assert_eq(by.payoff, ["headhunter"], "payoff")
	assert_eq(by.bend, ["steady_hands"], "bend; the Keystone has a slot of its own")


func test_every_role_has_a_line_and_a_glossary_card() -> void:
	for r in GearData.ROLES:
		assert_true(BuildRead.ROLE_LINES.has(r), "%s line" % r)
		assert_true(Glossary.has("role_" + r), "%s card" % r)


func test_links_list_statuses_and_leave_plain_words_out() -> void:
	assert_eq(BuildRead.shown(["Kill", "Mark", "Hurt", "Burn"]), ["Mark", "Burn"], "Kill and Hurt aren't statuses")
	var links := GearTags.links(_record())
	assert_true(links.makes.has("Mark") and links.takes.has("Mark"), "makes and reads Mark")


func test_loadout_build_panel_names_the_roles_worn() -> void:
	var Demo := preload("res://ui/gear/gear_demo.gd")
	var scr: Control = load("res://ui/gear/loadout_screen.gd").new()
	scr.setup(Demo.make_run("reward"), null)
	assert_true(scr._tags.get_child_count() >= 4, "a row per role")
	scr.free()

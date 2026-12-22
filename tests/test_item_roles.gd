extends TestCase
## The item table's shape: one role each, links that add up, and no status, payoff or Keystone left without a partner.


func test_every_item_has_a_role_and_known_links() -> void:
	for id in GearData.ITEMS:
		var d: Dictionary = GearData.ITEMS[id]
		assert_true(GearData.ROLES.has(d.role), "%s role" % id)
		for l in d.takes + d.makes:
			assert_true(GearData.LINKS.has(l), "%s: %s is not a link" % [id, l])
		match d.role:
			"source":
				assert_true(not d.makes.is_empty(), "%s is a source and makes nothing" % id)
			"relay":
				assert_true(not d.takes.is_empty() and not d.makes.is_empty(), "%s is a relay: it takes and makes" % id)
			"payoff":
				assert_true(not d.takes.is_empty(), "%s is a payoff and reads nothing" % id)
	for id in GearData.KEYSTONES:
		var d: Dictionary = GearData.KEYSTONES[id]
		for l in d.takes + d.makes:
			assert_true(GearData.LINKS.has(l), "%s: %s is not a link" % [id, l])


func test_every_role_has_enough_items() -> void:
	for r in GearData.ROLES:
		var n := GearData.ITEMS.keys().filter(func(id): return GearData.ITEMS[id].role == r).size()
		assert_true(n >= 8, "%d %s items" % [n, r])


## Nothing dead-ends: whatever an item makes, another reads; whatever one reads, another makes.
func test_every_link_has_makers_and_readers() -> void:
	for l in GearData.LINKS:
		var makers := _with("makes", l)
		var readers := _with("takes", l)
		if l not in ["Kill", "Hurt", "Reload"]:   # a gun, or an enemy, makes these
			assert_true(makers.size() >= 2, "%s has %d makers" % [l, makers.size()])
		if l not in ["Signature", "Shot"]:   # a shorter cooldown or an extra shot feeds everything
			assert_true(readers.size() >= 2, "%s has %d readers" % [l, readers.size()])


## Every build works for one soldier: what a payoff, relay or Keystone reads can be made from another slot.
func test_one_soldier_can_feed_every_payoff_and_keystone() -> void:
	for id in GearData.ITEMS.keys() + GearData.KEYSTONES.keys():
		var d := GearData.get_item(id)
		if d.get("role", "payoff") in ["source", "bend"] and not GearData.is_keystone(id):
			continue
		for l in d.takes:
			if l in ["Kill", "Hurt", "Reload", "Shot"]:
				continue
			var from := _with("makes", l).filter(func(o): return o != id and GearData.slot_of(o) != GearData.slot_of(id))
			assert_true(not from.is_empty(), "%s reads %s, which nothing in another slot makes" % [id, l])


func _with(side: String, link: String) -> Array:
	return (GearData.ITEMS.keys() + GearData.KEYSTONES.keys()).filter(func(id): return GearData.get_item(id)[side].has(link))

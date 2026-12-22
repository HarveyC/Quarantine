class_name GearDraw
extends RefCounted
## Weighted draws for reward cards and depot stock. All randomness comes from the rng passed
## in (the run's), so every peer draws the same cards.

## Rarity odds [common, uncommon, rare] for a skirmish in each act ("Post-fight rewards").
const ACT_ODDS := {1: [65, 30, 5], 2: [55, 33, 12], 3: [45, 35, 20]}
const PITY_STEP := 2           # each Common seen adds +2% to the next Rare chance
const KEYSTONE_CHANCE := 15    # from Act 2, a Rare card for a soldier without a Keystone becomes one
const KEYSTONE_ACT := 2
## How likely each role is per act: Act 1 hands out things that work alone, later acts the pieces that chain.
const ROLE_WEIGHT := {
	1: {"source": 6, "bend": 5, "relay": 2, "payoff": 3},
	2: {"source": 3, "bend": 3, "relay": 5, "payoff": 5},
	3: {"source": 2, "bend": 3, "relay": 5, "payoff": 6},
}
const LINKED := 3              # weight multiplier for an item that plugs into what the soldier carries


## Draw weight of one item for a soldier with links `have` ({} = nothing known) in `act` (0 = any).
static func item_weight(id: String, have: Dictionary, act: int = 0) -> int:
	var w: int = ROLE_WEIGHT.get(clampi(act, 1, 3), {}).get(GearData.role_of(id), 3) if act > 0 else 3
	return w * (LINKED if GearTags.connects(id, have) else 1)


## Picks a key from {key: weight}. Keys are visited in sorted order so draws are deterministic.
static func weighted_pick(rng: RandomNumberGenerator, weights: Dictionary) -> Variant:
	var keys := weights.keys().filter(func(k): return weights[k] > 0)
	if keys.is_empty():
		return null
	keys.sort()
	var total := 0
	for k in keys:
		total += weights[k]
	var roll := rng.randi_range(1, total)
	for k in keys:
		roll -= weights[k]
		if roll <= 0:
			return k
	return keys[-1]


## Rarity for one gear card: "common" | "uncommon" | "rare". `pity` is the bonus Rare % built up.
static func roll_rarity(rng: RandomNumberGenerator, act: int, pity: int = 0) -> String:
	var odds: Array = ACT_ODDS.get(clampi(act, 1, 3))
	var rare: int = mini(100, odds[2] + pity)
	var common: int = maxi(0, odds[0] - (rare - odds[2]))
	return weighted_pick(rng, {"common": common, "uncommon": odds[1], "rare": rare})


## An item of `rarity`, weighted by role for the act and toward pieces that plug into `have`
## (GearTags.links). `only_tags` limits the tags, `exclude` lists item ids not to offer, `fit` can ask for
## pieces that connect ("on") or don't ("off"). Falls back to other rarities if nothing fits, "" if none do.
static func draw_item(rng: RandomNumberGenerator, have: Dictionary, rarity: String,
		exclude: Array = [], only_tags: Array = [], act: int = 0, fit: String = "") -> String:
	var order: Array[String] = [rarity]
	for r in ["common", "uncommon", "rare"]:
		if r != rarity:
			order.append(r)
	for r in order:
		var weights := {}
		for id in GearData.items_with("", r):
			if exclude.has(id) or GearFx.is_pending(id) or MetaUnlocks.is_locked(id) \
					or (not only_tags.is_empty() and not only_tags.has(GearData.ITEMS[id].tag)) \
					or (fit != "" and GearTags.connects(id, have) != (fit == "on")):
				continue
			weights[id] = item_weight(id, have, act)
		if not weights.is_empty():
			return weighted_pick(rng, weights)
	return ""


## A Keystone not in `exclude`, or "".
static func draw_keystone(rng: RandomNumberGenerator, exclude: Array = []) -> String:
	var pool := GearData.KEYSTONES.keys().filter(func(id): return not exclude.has(id) and not GearFx.is_pending(id) and not MetaUnlocks.is_locked(id))
	if pool.is_empty():
		return ""
	pool.sort()
	return pool[rng.randi_range(0, pool.size() - 1)]


static func draw_consumable(rng: RandomNumberGenerator) -> String:
	var ids := GearData.CONSUMABLES.keys().filter(func(id): return not GearFx.is_pending(id))
	ids.sort()
	return ids[rng.randi_range(0, ids.size() - 1)]

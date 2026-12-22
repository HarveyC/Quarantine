class_name BuildRead
extends RefCounted
## How a build reads on screen: a soldier's worn items sorted by role (GearData.ROLES), and the
## statuses their gear makes and reads. It says what each piece does, never which pieces go
## together: players find the combinations. Data only, no UI.

const ROLE_LINES := {
	"source": "Makes a status: a {tag_mark|Mark}, {burning|Burning}, {suppressed|Suppressed} and so on.",
	"relay": "Passes a status on: spreads it, or turns it into another one.",
	"payoff": "Cashes a status in. Does nothing for a soldier who never makes one.",
	"bend": "Changes a rule: reloading, cooldowns, or what ends your turn.",
}
## Order the statuses are listed in on screen; the rest of GearData.LINKS is left off as plain wording.
const SHOWN_LINKS: Array[String] = ["Mark", "Burn", "Suppress", "Overwatch", "Infection", "Purge", "Reload", "Shot"]
const LINK_NAMES := {"Shot": "Extra shots", "Purge": "Infection removed"}


## Worn items by role: {"source": [ids], ...}. Guns and Keystones have no role and are left out.
static func by_role(record) -> Dictionary:
	var out := {}
	for r in GearData.ROLES:
		out[r] = []
	for e in Loadout.equipped(record):
		var r := GearData.role_of(e.id)
		if out.has(r):
			out[r].append(e.id)
	return out


static func shown(links: Array) -> Array:
	return SHOWN_LINKS.filter(func(l): return links.has(l))


static func link_name(l: String) -> String:
	return LINK_NAMES.get(l, l)


static func link_color(l: String) -> Color:
	if l == "Infection":
		return GearData.tag_color("Strain")
	return GearData.tag_color(l) if GearData.TAG_INFO.has(l) else Color("#d8d2c0")

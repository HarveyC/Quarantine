class_name GearTags
extends RefCounted
## What a soldier's build is made of: how many pieces carry each tag (a colour and a word on screen, nothing
## more), and the links their gear makes and takes (GearData.LINKS), which the reward draws read.
## The perk and mutation part comes from Progression (ranks/perks/mutations module), loaded by path so
## this module works with or without it.

const PROGRESSION_PATH := "res://progression/progression.gd"

static var _progression: Variant = false  # false = not looked up yet, null = absent


## The Progression script if it's in the build, else null.
static func progression():
	return _prog()


static func _prog():
	if typeof(_progression) == TYPE_BOOL:
		_progression = load(PROGRESSION_PATH) if ResourceLoader.exists(PROGRESSION_PATH) else null
	return _progression


## Test hook: swap in a fake Progression (any object with tag_counts / unit_tag_counts), or
## null to ignore perks and mutations. Pass false to go back to the real one.
static func set_progression(p: Variant) -> void:
	_progression = p


## Does the Progression script (or a test fake object) provide `method`?
static func provides(p, method: String) -> bool:
	if p == null:
		return false
	if p is Script:
		return (p as Script).get_script_method_list().any(func(m): return m.name == method)
	return p.has_method(method)


## Total tag counts for a run soldier record: {"Mark": 2, ...} (only tags above 0).
static func counts(record) -> Dictionary:
	var out := Loadout.gear_tags(record)
	var p = _prog()
	if provides(p, "tag_counts"):
		_merge(out, p.tag_counts(record))
	return out


## Live tag counts for a soldier in a mission (gear stamped by GearRun.apply_to_unit, plus
## perks and awake mutations right now, so an asleep mutation stops counting).
static func unit_counts(u: Unit) -> Dictionary:
	var out: Dictionary = u.status.get("gear_tags", {}).duplicate()
	var p = _prog()
	if provides(p, "unit_tag_counts"):
		_merge(out, p.unit_tag_counts(u))
	return out


static func _merge(into: Dictionary, extra) -> void:
	if not extra is Dictionary:
		return
	for k in extra:
		var t := normalize(str(k))
		if t != "" and int(extra[k]) > 0:
			into[t] = into.get(t, 0) + int(extra[k])


## "burn" / "BURN" / "Burn" -> "Burn"; "" if it isn't one of the 8 tags.
static func normalize(tag: String) -> String:
	for t in GearData.TAGS:
		if t.to_lower() == tag.to_lower():
			return t
	return ""


## Links a soldier's class trait, equipped gear, gun and mutations make and take: {"makes": [...], "takes": [...]}.
static func links(record) -> Dictionary:
	var out := {"makes": (GearData.CLASS_MAKES.get(str(record.get("kind", "")), []) as Array).duplicate(), "takes": []}
	var ids: Array = Loadout.equipped(record).map(func(e): return e.id)
	ids.append(Loadout.gun_id(record))
	for id in ids:
		var d := GearData.get_item(id)
		for side in out:
			for l in d.get(side, []):
				if not out[side].has(l):
					out[side].append(l)
	var p = _prog()
	if provides(p, "links"):
		var grown: Dictionary = p.links(record)
		for side in out:
			for l in grown[side]:
				if not out[side].has(l):
					out[side].append(l)
	return out


## The squad's links together (depot stock, events).
static func squad_links(records: Array) -> Dictionary:
	var out := {"makes": [], "takes": []}
	for r in records:
		var one := links(r)
		for side in out:
			for l in one[side]:
				if not out[side].has(l):
					out[side].append(l)
	return out


## Links nearly any soldier has without trying: they don't count as a connection.
const LOOSE: Array[String] = ["Kill", "Hurt"]


## True when item `id` plugs into `have` (a links() result): it reads something they make or makes
## something they read.
static func connects(id: String, have: Dictionary) -> bool:
	var d := GearData.get_item(id)
	return _meets(d.get("takes", []), have.get("makes", [])) or _meets(d.get("makes", []), have.get("takes", []))


static func _meets(a: Array, b: Array) -> bool:
	return a.any(func(l): return b.has(l) and not LOOSE.has(l))


## Tags sorted by count, highest first (ties in GearData.TAGS order); only tags above 0.
static func ranked(c: Dictionary) -> Array[String]:
	var out: Array[String] = []
	for t in GearData.TAGS:
		if c.get(t, 0) > 0:
			out.append(t)
	out.sort_custom(func(a, b): return c[a] > c[b] or (c[a] == c[b] and GearData.TAGS.find(a) < GearData.TAGS.find(b)))
	return out


static func lead_tag(c: Dictionary) -> String:
	var r := ranked(c)
	return r[0] if not r.is_empty() else ""


## Tag changes between two counts() results, in GearData.TAGS order.
static func diff(before: Dictionary, after: Dictionary) -> Array[Dictionary]:
	return _diff(before, after)


static func _diff(before: Dictionary, after: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for t in GearData.TAGS:
		var a: int = before.get(t, 0)
		var b: int = after.get(t, 0)
		if a != b:
			out.append({"tag": t, "from": a, "to": b})
	return out

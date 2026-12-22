class_name Progression
extends RefCounted
## A soldier's growth within a run: rank 1-5, overclock picks, grafted mutations, Serum cures.
## OWNER: progression workstream. Called by the run framework (RunSoldier, RunRules) through
## RunHooks, by GearRun for mutation reward cards and tag counts, and by NodeRules for events.
##
## The record ("prog") is a plain Dictionary stored at soldier_record.prog, opaque to other modules:
##   kind, rank (1-5), picks (rank-up overclocks waiting),
##   bonus_picks (extra picks that don't raise rank), picks_taken (counter, seeds the offers),
##   mutations: {slot: id}, inoculated (fights left at half Infection gain),
##   offers: Array of pending mutation offers ({"cards": [ids], "source": "nest"|"event"}).
## Functions that take `record` accept the framework soldier record (Infection lives there as
## record.infection; prog at record.prog) or a bare prog Dictionary.

const TAGS: Array[String] = ["Burn", "Mark", "Suppress", "Overwatch", "Close", "Strain", "Purge", "Guard"]
const MAX_RANK := 5
## Run fight numbers after which a surviving soldier ranks up.
const RANK_FIGHTS: Array[int] = [1, 3, 5, 7]
const OFFER_SIZE := 3
const INOCULATED_FIGHTS := 2
## Serum samples for one full cure (2 doses of 2 samples).
const CURE_SAMPLES := 4
const BASE_CLASSES: Array[String] = ["trooper", "medic", "breacher", "hazmat"]
## Graft Infection never Turns a soldier between fights.
const GRAFT_CAP := 99
const MUTATING_AT := 50

## Starter mutations for a one-off mission (main menu quick play), so the mutation buttons still
## have something to show when a soldier gets infected.
const QUICK_PLAY_MUTATIONS := {
	"trooper": {"exposed": "adrenal_surge", "mutating": "chitin_plates"},
	"medic": {"exposed": "spore_sense", "mutating": "second_heart"},
	"breacher": {"exposed": "hollow_bones", "mutating": "leech_bite"},
	"hazmat": {"exposed": "barbed_hide", "mutating": "acid_spit"},
	"vector": {"exposed": "adrenal_surge", "mutating": "leech_bite", "critical": "flies"},
	"reaper": {"exposed": "hollow_bones", "mutating": "leech_bite"},
}

## How each unlockable class is earned, one short sentence for menus (Field HQ).
const CLASS_UNLOCK_HINTS := {
	"vector": "Win a fight with a soldier at Mutating Infection or higher who didn't Turn.",
	"reaper": "Win a fight where one soldier killed 3 enemies standing next to them.",
}
## Unlock thresholds for the melee classes (Unit status counters kept by Kit).
const REAPER_CLOSE_KILLS := 3
const WARDEN_HITS_TAKEN := 4


# ---------------------------------------------------------------- record

static func new_record(kind: String) -> Dictionary:
	return {"kind": kind, "rank": 1, "picks": 0, "bonus_picks": 0, "picks_taken": 0,
		"mutations": {}, "inoculated": 0, "offers": []}


static func quick_play_record(kind: String) -> Dictionary:
	var p := new_record(kind)
	p.mutations = QUICK_PLAY_MUTATIONS.get(kind, {}).duplicate()
	return p


static func _prog(record: Dictionary) -> Dictionary:
	if record.has("prog"):
		return record.prog
	return record


## Saves from before Overclocks kept class perks: each one becomes a pick to spend.
const GRAFT_TO_MUTATION := {"servo_arm": "servo_arm", "hydraulic_legs": "hydraulic_legs",
	"bloom_limb": "leech_bite", "runner_legs": "rampage"}


static func migrate(record: Dictionary) -> void:
	var p := _prog(record)
	if p.has("perks"):
		p["bonus_picks"] = int(p.get("bonus_picks", 0)) + (p.perks as Array).size()
		p.erase("perks")
	# Arm and leg grafts became mutations; mutations that were cut are dropped.
	var had: Dictionary = p.get("mutations", {})
	var now := {}
	for id in had.values() + (p.get("grafts", {}) as Dictionary).values().map(func(g): return GRAFT_TO_MUTATION.get(g, "")):
		var slot := str(MutationData.get_def(str(id)).get("slot", ""))
		if slot != "" and not now.has(slot):
			now[slot] = id
	p["mutations"] = now
	for key in ["grafts", "bedding", "bond"]:
		p.erase(key)
	for o in p.get("offers", []):
		o.cards = o.cards.filter(func(id): return MutationData.has(id))
	p["offers"] = p.get("offers", []).filter(func(o): return not o.cards.is_empty())


static func is_vector(record: Dictionary) -> bool:
	return _prog(record).get("kind", record.get("kind", "")) == "vector"


static func max_hp(kind: String, prog: Dictionary) -> int:
	return UnitData.SOLDIERS.get(kind, {}).get("max_hp", 1) + int(prog.get("rank", 1)) - 1


## Stamps the record onto a freshly made Unit (before HP and Infection are restored).
static func apply_record(u: Unit, prog: Dictionary) -> void:
	u.status["rank"] = int(prog.get("rank", 1))
	u.status["mutations"] = (prog.get("mutations", {}) as Dictionary).duplicate()
	if int(prog.get("inoculated", 0)) > 0:
		u.status["inoculated"] = true
	u.max_hp = max_hp(u.kind, prog)
	Grafts.apply_to_unit(u, prog)
	u.hp = u.max_hp
	var sig := Signatures.for_class(u.kind)
	if sig != "" and int(prog.get("rank", 1)) >= Signatures.UNLOCK_RANK and not u.abilities.has(sig):
		u.abilities.append(sig)
		u.status["sig_new"] = not prog.get("sig_used", false)
	Infection.sync_passives(u)
	Kit.refresh_stats(null, u)


## After a fight the soldier survived. The framework has already copied HP/Infection back.
## Queues a rank-up pick after fights 1, 3, 5 and 7. Returns true if the soldier ranked up.
static func after_fight(prog: Dictionary, u: Unit, fight_number: int) -> bool:
	if u.status.get("cured", false):
		prog.mutations = MutationData.machines(prog.get("mutations", {}))
		prog.inoculated = INOCULATED_FIGHTS
	elif int(prog.get("inoculated", 0)) > 0:
		prog.inoculated = int(prog.inoculated) - 1
	if u.status.get("k_sig_used", false):
		prog.sig_used = true
	if RANK_FIGHTS.has(fight_number) and int(prog.get("rank", 1)) < MAX_RANK:
		prog.rank = int(prog.get("rank", 1)) + 1
		prog.picks = int(prog.get("picks", 0)) + 1
		return true
	return false


## A reserve recruit replaces a lost soldier: one rank below them (minimum 1), picks made on arrival.
static func on_recruit_deployed(new_prog: Dictionary, lost_prog: Dictionary) -> void:
	var rank := maxi(1, int(lost_prog.get("rank", 1)) - 1)
	new_prog.rank = rank
	new_prog.picks = rank - 1


## Overclocks the soldier has banked, whether or not they carry anything left to spend them on.
static func raw_picks(record: Dictionary) -> int:
	var p := _prog(record)
	return int(p.get("picks", 0)) + int(p.get("bonus_picks", 0))


## Picks that can actually be made now: one per worn item still as it was found, so there is
## never a pick screen with no cards. The rest wait for the next item.
static func pending_picks(record: Dictionary) -> int:
	return mini(raw_picks(record), open_items(record).size())


## True if another banked pick would have an item to rewrite (Train is refused when not).
static func can_take_pick(record: Dictionary) -> bool:
	return open_items(record).size() > raw_picks(record)


## True while any active soldier has an overclock pick or mutation offer waiting (holds the REWARD phase).
static func has_pending(run: RunState) -> bool:
	for r in run.soldiers:
		if r.get("status", "") == RunSoldier.ACTIVE and (pending_picks(r) > 0 or not _prog(r).get("offers", []).is_empty()):
			return true
	return false


const NO_PICK_SUPPLIES := 20


## A bonus overclock; with nothing left to rewrite, it pays Supplies instead.
static func grant_pick(run: RunState, record: Dictionary) -> void:
	if not can_take_pick(record):
		RunRules.add_supplies(run, NO_PICK_SUPPLIES, "nothing to overclock")
		return
	var p := _prog(record)
	p.bonus_picks = int(p.get("bonus_picks", 0)) + 1


# ---------------------------------------------------------------- overclocks

## Worn items that haven't been overclocked yet.
static func open_items(record: Dictionary) -> Array[String]:
	var out: Array[String] = []
	if record.has("prog"):   # a bare prog carries no gear
		for e in Loadout.equipped(record):
			if int(e.oc) == 0 and Overclock.can_take(e.id):
				out.append(e.id)
	return out


## The 1-of-3 offer for this soldier's next pick, as Overclock keys ("item:branch"): three different
## items when they wear that many, else both branches of what they have. Deterministic from the run
## seed, the soldier, their picks so far and what they wear, so every peer agrees without state.
static func overclock_offer(run: RunState, record: Dictionary) -> Array[String]:
	var r := RandomNumberGenerator.new()
	r.seed = hash([run.seed, record.get("id", 0), int(_prog(record).get("picks_taken", 0)), "overclock"])
	var items := _draw(r, open_items(record), 99)
	var first := {}
	var out: Array[String] = []
	for id in items:
		first[id] = 1 + r.randi() % 2
		out.append(Overclock.key(id, first[id]))
	for id in items:
		out.append(Overclock.key(id, 3 - int(first[id])))
	return out.slice(0, OFFER_SIZE)


static func _draw(r: RandomNumberGenerator, pool: Array[String], n: int) -> Array[String]:
	var left := pool.duplicate()
	var out: Array[String] = []
	while out.size() < n and not left.is_empty():
		out.append(left.pop_at(r.randi() % left.size()))
	return out


## Rewrites the worn item `key` names.
static func take_overclock(record: Dictionary, key: String) -> void:
	if Loadout.overclock(record, Overclock.item_of(key), Overclock.branch_of(key)):
		var p := _prog(record)
		p.picks_taken = int(p.get("picks_taken", 0)) + 1


# ---------------------------------------------------------------- mutations

static func mutation_name(id: String) -> String:
	return MutationData.get_def(id).get("name", id)


static func mutations_of(record: Dictionary) -> Array[String]:
	var out: Array[String] = []
	for id in _prog(record).get("mutations", {}).values():
		out.append(id)
	return out


## Infection.Tier the record's carried Infection is at (bare prog records count as Clean).
static func _tier(record: Dictionary) -> int:
	return Infection.tier(int(record.get("infection", 0)))


## Grafts `id` into its slot (replacing what was there) and adds the graft cost to the soldier's
## Infection. Returns "" on success or a reason.
static func graft(record: Dictionary, id: String) -> String:
	var err := graft_error(record, id)
	if err != "":
		return err
	var m := MutationData.get_def(id)
	var p := _prog(record)
	if not p.has("mutations"):
		p.mutations = {}
	p.mutations[m.slot] = id
	if record.has("prog"):
		record.infection = mini(GRAFT_CAP, int(record.get("infection", 0)) + MutationData.graft_cost(id))
	return ""


static func graft_error(record: Dictionary, id: String) -> String:
	var m := MutationData.get_def(id)
	if m.is_empty():
		return "Unknown mutation"
	if mutations_of(record).has(id):
		return "Already grafted"
	return ""


static func remove_mutation(record: Dictionary, id: String) -> void:
	var p := _prog(record)
	for slot in p.get("mutations", {}).keys():
		if p.mutations[slot] == id:
			p.mutations.erase(slot)


## Full cure between fights: Infection to 0, every Bloom mutation wiped (Machine ones are
## hardware and stay), Inoculated for 2 fights.
static func full_cure(record: Dictionary) -> void:
	var p := _prog(record)
	p.mutations = MutationData.machines(p.get("mutations", {}))
	p.inoculated = INOCULATED_FIGHTS
	if record.has("prog"):
		record.infection = 0


## Slot a mutation card should come from: weighted toward the tier the soldier's Infection is
## closest to (3:1:1).
static func _pick_slot(rng: RandomNumberGenerator, record: Dictionary) -> String:
	var inf := int(record.get("infection", 0))
	var near := "exposed" if inf < 37 else ("mutating" if inf < 62 else "critical")
	var weights := {"exposed": 1, "mutating": 1, "critical": 1}
	weights[near] = 3
	var roll := rng.randi() % 5
	for slot in ["exposed", "mutating", "critical"]:
		roll -= weights[slot]
		if roll < 0:
			return slot
	return near


static func _candidates(record: Dictionary, pool: Array[String]) -> Array[String]:
	var have := mutations_of(record)
	return pool.filter(func(id): return not have.has(id))


## One mutation reward card for GearRun's 1-of-3 ({} if none), from `slot` when one is named.
static func mutation_card(rng: RandomNumberGenerator, record: Dictionary, slot := "") -> Dictionary:
	var pool := _candidates(record, MutationData.regular_pool(slot if slot != "" else _pick_slot(rng, record)))
	if pool.is_empty():
		for other in MutationData.SLOTS:
			pool.append_array(_candidates(record, MutationData.regular_pool(other)))
	if pool.is_empty():
		return {}
	return mutation_card_for(pool[rng.randi() % pool.size()])


static func mutation_card_for(id: String) -> Dictionary:
	var m := MutationData.get_def(id)
	return {"kind": "mutation", "id": id, "name": m.name, "desc": "%s Drawback: %s" % [m.desc, m.drawback],
		"tag": m.tag, "tier": MutationData.awake_at(id), "slot": m.slot, "graft": MutationData.graft_cost(id),
		"role": m.role, "path": MutationData.MACHINE if MutationData.is_machine(id) else MutationData.BLOOM}


## Applies a reward card picked in GearRun's screen. Returns "" or a reason.
static func apply_card(record: Dictionary, card: Dictionary) -> String:
	return graft(record, card.id) if card.get("kind", "") == "mutation" else "Unknown card"


## Queues an Infested nest's 1-of-3 mutation pick for this soldier (at least one Mutating or
## Critical). Picked with prog_graft.
static func queue_nest_offer(run: RunState, record: Dictionary) -> void:
	var rng: RandomNumberGenerator = run.rng
	var high := _candidates(record, MutationData.regular_pool("mutating") + MutationData.regular_pool("critical"))
	var cards: Array[String] = []
	if not high.is_empty():
		cards.append(high[rng.randi() % high.size()])
	var guard := 0
	while cards.size() < OFFER_SIZE and guard < 20:
		guard += 1
		var c := mutation_card(rng, record)
		if not c.is_empty() and not cards.has(c.id):
			cards.append(c.id)
	if not cards.is_empty():
		_prog(record).offers.append({"cards": cards, "source": "nest"})


## Event hook: a random mutation the soldier doesn't have (of `slot`, if named), grafted now.
## Returns the id or "".
static func grant_random_mutation(run: RunState, record: Dictionary, slot := "") -> String:
	var c := mutation_card(run.rng, record, slot)
	if c.is_empty() or graft(record, c.id) != "":
		return ""
	return c.id


# ---------------------------------------------------------------- tags

## Tag counts from awake mutations (+1 Strain per awake Bloom one), only tags above 0, e.g.
## {"Guard": 2, "Strain": 1}. GearRun adds gear.
static func tag_counts(record: Dictionary) -> Dictionary:
	return _count(_prog(record).get("mutations", {}), _tier(record))


static func unit_tag_counts(u: Unit) -> Dictionary:
	return _count(u.status.get("mutations", {}), Infection.tier(u.infection))


static func _count(mutations: Dictionary, tier: int) -> Dictionary:
	var out := {}
	for id in mutations.values():
		if tier >= MutationData.awake_at(id) and tier < Infection.Tier.TURNED:
			var tag: String = MutationData.get_def(id).tag
			out[tag] = int(out.get(tag, 0)) + 1
			if not MutationData.is_machine(id):
				out["Strain"] = int(out.get("Strain", 0)) + 1
	return out


## Links the soldier's mutations make and take, like GearData.LINKS on items (GearTags.links).
static func links(record: Dictionary) -> Dictionary:
	var out := {"makes": [], "takes": []}
	for id in mutations_of(record):
		var d := MutationData.get_def(id)
		for side in out:
			out[side].append_array(d.get(side, []))
	return out


# ---------------------------------------------------------------- unlocks

static func unlocked_classes(meta: Dictionary) -> Array[String]:
	var out := BASE_CLASSES.duplicate()
	if meta.get("vector_unlocked", false):
		out.append("vector")
	if meta.get("reaper_unlocked", false):
		out.append("reaper")
	return out


## After every fight (outcome = RunRules.fight_outcome), a won fight unlocks a class when one
## surviving, un-Turned soldier ended it: at Mutating or higher (Vector), with 3 kills on adjacent
## enemies (Reaper), or after taking 4 hits (Warden). See CLASS_UNLOCK_HINTS.
static func on_fight_end(run: RunState, outcome: Dictionary) -> void:
	if outcome.get("result", Types.Result.NONE) != Types.Result.VICTORY:
		return
	for e in outcome.get("soldiers", []):
		var u := Unit.from_dict(e.unit)
		if not u.is_alive() or u.status.get("turned", false):
			continue
		if u.infection >= MUTATING_AT:
			_unlock(run, "vector")
		if int(u.status.get("close_kills", 0)) >= REAPER_CLOSE_KILLS:
			_unlock(run, "reaper")


static func _unlock(run: RunState, kind: String) -> void:
	if run.meta.get(kind + "_unlocked", false):
		return
	run.meta[kind + "_unlocked"] = true
	run.emit({"type": "class_unlocked", "kind": kind})


# ---------------------------------------------------------------- run actions

## prog_overclock {sid, key}, prog_graft {sid, mutation} (from a queued offer),
## prog_skip_offer {sid}, prog_skip_pick {sid}, prog_serum {sid} (full cure for 4 of the player's Serum samples).
static func validate(run: RunState, action: Dictionary) -> String:
	var r := run.get_soldier(int(action.get("sid", -1)))
	if r.is_empty() or r.get("status", "") != RunSoldier.ACTIVE:
		return "No such soldier"
	if run.controller_of(r) != int(action.get("player", -1)):
		return "Not your soldier"
	if run.phase == RunState.Phase.FIGHT or run.phase == RunState.Phase.ENDED:
		return "Not now"
	var p := _prog(r)
	match action.get("type", ""):
		"prog_overclock":
			if pending_picks(r) <= 0:
				return "No overclock waiting"
			if not overclock_offer(run, r).has(str(action.get("key", ""))):
				return "Not on offer"
		"prog_skip_pick":
			if pending_picks(r) <= 0:
				return "No overclock waiting"
		"prog_graft":
			if p.get("offers", []).is_empty():
				return "No mutation offer waiting"
			var id := str(action.get("mutation", ""))
			if not p.offers[0].cards.has(id):
				return "Not on offer"
			return graft_error(r, id)
		"prog_skip_offer":
			if p.get("offers", []).is_empty():
				return "No mutation offer waiting"
		"prog_serum":
			if int(run.serum.get(int(action.player), 0)) < CURE_SAMPLES:
				return "Not enough Serum (%d samples needed)" % CURE_SAMPLES
		_:
			return "Unknown action"
	return ""


static func apply(run: RunState, action: Dictionary) -> void:
	var r := run.get_soldier(int(action.sid))
	var p := _prog(r)
	match action.type:
		"prog_overclock":
			if Signatures.intro_for(r) != "":
				p.sig_seen = true
			take_overclock(r, action.key)
			if int(p.get("picks", 0)) > 0:
				p.picks = int(p.picks) - 1
			else:
				p.bonus_picks = int(p.bonus_picks) - 1
			run.emit({"type": "overclock", "sid": r.id, "key": action.key})
		"prog_skip_pick":
			if int(p.get("bonus_picks", 0)) > 0:
				p.bonus_picks = int(p.bonus_picks) - 1
			else:
				p.picks = int(p.picks) - 1
		"prog_graft":
			p.offers.pop_front()
			var id: String = action.mutation
			graft(r, id)
			run.emit({"type": "graft", "sid": r.id, "mutation": id})
		"prog_skip_offer":
			p.offers.pop_front()
		"prog_serum":
			RunRules.add_serum(run, int(action.player), -CURE_SAMPLES, "full cure")
			full_cure(r)
			run.emit({"type": "cured", "sid": r.id})


static func pick_screen() -> Script:
	return load("res://progression/pick_screen.gd")


## Default choices for headless autoplay (RunAutoplay, net playtest): each waiting overclock takes
## the first card on offer, and mutation offers are skipped.
static func autoplay_actions(run: RunState) -> Array:
	var out: Array = []
	for r in run.squad():
		var player := run.controller_of(r)
		if pending_picks(r) > 0:
			out.append({"type": "prog_overclock", "player": player, "sid": r.id, "key": overclock_offer(run, r)[0]})
		elif not _prog(r).get("offers", []).is_empty():
			out.append({"type": "prog_skip_offer", "player": player, "sid": r.id})
	return out

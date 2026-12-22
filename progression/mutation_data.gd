class_name MutationData
extends RefCounted
## Mutation table: the Strain layer of a build. OWNER: progression workstream. Effects live in
## Mutations (actives), Kit and Grafts (passives).
##
## Every mutation sits in one of three tier slots. A Bloom one is awake while the soldier's
## Infection is at least at its slot's tier (Infection.Tier) and adds Infection when it is taken.
## A Machine one is hardware: it works at any Infection and adds none, comes from the Supply
## depot instead of rewards, and a Shrieker's scream jams it.
## Fields: name, slot, active (bool), tag, role / takes / makes (GearData.ROLES and LINKS, as on
## items), targeting ("none"|"unit"|"cell"), actions, cost (Infection per use, before class
## modifiers), desc, drawback, and optional "path" ("machine"; Bloom when left out) and "part"
## (the body part the model wears it as, see GraftData).

const SLOTS: Array[String] = ["exposed", "mutating", "critical"]
## Infection.Tier needed for each slot to be awake.
const SLOT_TIER := {"exposed": 1, "mutating": 2, "critical": 3}
const GRAFT := {"exposed": 10, "mutating": 15, "critical": 20}
const USE_COST := {"exposed": 5, "mutating": 10, "critical": 15}
const MACHINE := "machine"
const BLOOM := "bloom"
## Supplies a Machine one costs at the depot.
const MACHINE_PRICE := {"exposed": 35, "mutating": 45, "critical": 60}

## Numbers for the effects (Kit, Mutations, Grafts read them).
const BARB_DAMAGE := 3
const EMPTY_SHOT_BONUS := 2
const LEECH_CURE := 3
const LEECH_PER_STATUS := 2
const BLOOM_SPLASH := 3
const FLIES_BONUS := 2
const FLIES_REACH := 4
const DROP_DAMAGE := 4
const DROP_TILES := 4

const MUTATIONS := {
	# --- Exposed (25+)
	"spore_sense": {"name": "Spore Sense", "slot": "exposed", "active": false, "tag": "Mark", "role": "source", "takes": [], "makes": ["Mark"],
		"desc": "See infected enemies through walls within 6 tiles. Each turn starts with the nearest visible enemy Marked.",
		"drawback": "Spore zones give you double Infection."},
	"barbed_hide": {"name": "Barbed Hide", "slot": "exposed", "active": false, "tag": "Suppress", "role": "source", "takes": ["Hurt"], "makes": ["Suppress"],
		"desc": "Melee attackers take 3 damage and are Suppressed.", "drawback": "Allies next to you at the end of your turn gain 2 Infection."},
	"bone_magazine": {"name": "Bone Magazine", "slot": "exposed", "active": false, "tag": "Strain", "role": "relay", "takes": ["Shot"], "makes": ["Infection"],
		"desc": "Shoot on an empty magazine: those shots do 2 more damage.", "drawback": "Every empty shot adds 5 Infection."},
	"adrenal_surge": {"name": "Adrenal Surge", "slot": "exposed", "active": true, "tag": "Strain", "role": "bend", "takes": [], "makes": ["Infection"], "targeting": "none", "actions": 0,
		"desc": "Gain a third action this turn. A shot still ends your turn, so move first.", "drawback": "Next turn you have only 1 action."},
	"hollow_bones": {"name": "Hollow Bones", "slot": "exposed", "active": false, "tag": "Close", "role": "bend", "takes": [], "makes": [],
		"desc": "A move of 5 or more tiles leaves you unseen until you shoot.", "drawback": "Take +1 damage from every hit."},
	"servo_arm": {"name": "Servo Arm", "slot": "exposed", "active": false, "tag": "Suppress", "path": MACHINE, "part": "servo_arm", "role": "bend", "takes": [], "makes": [],
		"desc": "The first gadget or pocket item each turn costs no action. Heavy guns no longer slow you, and melee hits shove the target a tile.",
		"drawback": "A Shrieker's scream jams it."},
	# --- Mutating (50+)
	"acid_spit": {"name": "Acid Spit", "slot": "mutating", "active": true, "tag": "Suppress", "role": "source", "takes": [], "makes": ["Suppress", "Infection"], "targeting": "unit", "actions": 1,
		"desc": "Spit at an enemy within 5 tiles for 3 damage, ignoring cover, and Suppress it.",
		"drawback": "Allies next to the target gain 5 Infection."},
	"kindled_spores": {"name": "Kindled Spores", "slot": "mutating", "active": false, "tag": "Burn", "role": "source", "takes": ["Shot"], "makes": ["Burn", "Infection"],
		"desc": "Your hits set the target Burning, and any spores around it flare into fire.",
		"drawback": "Each ignition adds 2 Infection to you."},
	"leech_bite": {"name": "Leech Bite", "slot": "mutating", "active": true, "tag": "Close", "part": "bloom_limb", "role": "payoff", "takes": ["Mark", "Burn", "Suppress"], "makes": ["Purge"], "targeting": "unit", "actions": 1,
		"desc": "Claw an adjacent enemy: 2 more damage for each of Marked, Burning and Suppressed on it, and 3 Infection off you per damage.",
		"drawback": "+5 Infection if the target is infected."},
	"chitin_plates": {"name": "Chitin Plates", "slot": "mutating", "active": false, "tag": "Guard", "role": "payoff", "takes": ["Hurt"], "makes": [],
		"desc": "The first hit each turn is cut to 1, and the damage it stopped is thrown back at the attacker.", "drawback": "-1 movement, and you can't hunker down."},
	"second_heart": {"name": "Second Heart", "slot": "mutating", "active": false, "tag": "Strain", "role": "bend", "takes": [], "makes": ["Infection"],
		"desc": "The first time you'd go down each fight, you stay up at 1 HP.", "drawback": "You gain 15 Infection when it triggers."},
	"hydraulic_legs": {"name": "Hydraulic Legs", "slot": "mutating", "active": false, "tag": "Close", "path": MACHINE, "part": "hydraulic_legs", "role": "source", "takes": [], "makes": ["Suppress"],
		"desc": "Once a turn, a move of 4 or more tiles that ends next to an enemy lands on it: 4 damage, stunned and Suppressed. Ladders cost a normal step.",
		"drawback": "A Shrieker's scream jams it."},
	# --- Critical (75+)
	"rampage": {"name": "Rampage", "slot": "critical", "active": true, "tag": "Close", "part": "runner_legs", "role": "payoff", "takes": ["Infection"], "makes": ["Kill"], "targeting": "cell", "actions": 1,
		"desc": "Move your full range and claw every enemy you pass next to.", "drawback": "You roll for a Lapse straight after."},
	"bloom": {"name": "Bloom", "slot": "critical", "active": false, "tag": "Strain", "role": "relay", "takes": ["Hurt", "Mark", "Burn", "Suppress"], "makes": ["Mark", "Burn", "Suppress"],
		"desc": "When you're hit, spores do 3 damage to every adjacent enemy and pass on whatever the attacker is Marked, Burning or Suppressed with.", "drawback": "Adjacent allies gain 5 Infection too."},
	"flies": {"name": "Flies", "slot": "critical", "active": false, "tag": "Mark", "role": "payoff", "takes": ["Mark"], "makes": ["Mark", "Infection"],
		"desc": "Every hit on a Marked enemy does 2 more damage. When one dies, its Mark moves to the nearest enemy within 4 tiles.",
		"drawback": "Each move adds 2 Infection to you."},
	"regenerator": {"name": "Regenerator", "slot": "critical", "active": false, "tag": "Guard", "role": "source", "takes": [], "makes": ["Infection"],
		"desc": "Grow a one-hit shield at the start of each team phase if you have none.", "drawback": "Medics can't heal you, and you gain 2 Infection each turn."},
	"hollow_voice": {"name": "Hollow Voice", "slot": "critical", "active": true, "tag": "Suppress", "role": "bend", "takes": [], "makes": ["Infection"], "targeting": "unit", "actions": 1,
		"desc": "Seize a visible non-boss infected enemy: it attacks its nearest ally now and loses its next turn.",
		"drawback": "Your Lapse chance doubles for the rest of the fight."},
	"patient_zero": {"name": "Patient Zero", "slot": "critical", "active": false, "tag": "Strain", "role": "bend", "takes": ["Infection"], "makes": [],
		"desc": "Your active mutations cost no Infection, and the first one each turn costs no action.",
		"drawback": "You also roll for a Lapse at the start of every enemy phase."},
}


static func has(id: String) -> bool:
	return MUTATIONS.has(id)


static func get_def(id: String) -> Dictionary:
	return MUTATIONS.get(id, {})


static func is_machine(id: String) -> bool:
	return str(get_def(id).get("path", BLOOM)) == MACHINE


## Infection.Tier the mutation needs to be awake: its slot's, 0 (always) for a Machine one.
static func awake_at(id: String) -> int:
	return 0 if is_machine(id) else int(SLOT_TIER.get(get_def(id).get("slot", "exposed"), 1))


## Infection added when it is taken.
static func graft_cost(id: String) -> int:
	return 0 if is_machine(id) else int(GRAFT.get(get_def(id).get("slot", "exposed"), 10))


## Base Infection per use, before Sealed Suit / Willing Host / Patient Zero.
static func base_use_cost(id: String) -> int:
	var m := get_def(id)
	if not m.get("active", false):
		return 0
	return int(m.get("cost", USE_COST.get(m.slot, 5)))


## Bloom mutations a reward, nest or event may offer for `slot`.
static func regular_pool(slot: String) -> Array[String]:
	return _pool(BLOOM).filter(func(id: String) -> bool: return MUTATIONS[id].slot == slot)


## Machine ones the depot sells.
static func machine_pool() -> Array[String]:
	return _pool(MACHINE)


static func _pool(path: String) -> Array[String]:
	var out: Array[String] = []
	for id in MUTATIONS:
		if str(MUTATIONS[id].get("path", BLOOM)) == path and not MetaUnlocks.is_locked(id):
			out.append(id)
	return out


## Just the Machine entries of a {slot: id} set (what a cure leaves).
static func machines(mutations: Dictionary) -> Dictionary:
	var out := {}
	for slot in mutations:
		if is_machine(mutations[slot]):
			out[slot] = mutations[slot]
	return out


## The body parts a set of mutations puts on the model: {body slot: part id} (see GraftData).
static func parts(mutations: Dictionary) -> Dictionary:
	var out := {}
	for id in mutations.values():
		var part := str(get_def(id).get("part", ""))
		if part != "":
			out[GraftData.slot_of(part)] = part
	return out

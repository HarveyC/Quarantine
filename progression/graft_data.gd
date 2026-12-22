class_name GraftData
extends RefCounted
## Body parts a soldier can wear on the model: Machine (bare steel) and Bloom (raw growth). The head
## and chest ones are gear (GearData items in the Head and Body slots); the arm and leg ones are
## how a mutation shows (MutationData "part"). Rules live in Grafts; this file is data only.
## OWNER: progression workstream.

const SLOT_NAMES := {"head": "Head", "arm": "Arm", "chest": "Chest", "legs": "Legs"}
const MACHINE := "machine"
const BLOOM := "bloom"

const OPTIC_SPREAD := 3
const SERVO_THROW := 2.0
const RIBS_CAP := 3
const CLAW_DAMAGE := Vector2i(3, 5)

const PARTS := {
	"targeting_optic": {"slot": "head", "path": MACHINE},
	"plated_ribs": {"slot": "chest", "path": MACHINE},
	"servo_arm": {"slot": "arm", "path": MACHINE},
	"hydraulic_legs": {"slot": "legs", "path": MACHINE},
	"bloom_limb": {"slot": "arm", "path": BLOOM},
	"runner_legs": {"slot": "legs", "path": BLOOM},
}


static func slot_of(id: String) -> String:
	return PARTS.get(id, {}).get("slot", "")


static func path_of(id: String) -> String:
	return PARTS.get(id, {}).get("path", "")


## The arm and leg parts of `path`, {slot: id} (model line-ups).
static func limbs(path: String) -> Dictionary:
	return {"arm": "servo_arm", "legs": "hydraulic_legs"} if path == MACHINE else {"arm": "bloom_limb", "legs": "runner_legs"}

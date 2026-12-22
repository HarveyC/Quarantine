class_name MutationBrief
extends RefCounted
## The pick card face for every mutation: an icon, one short line, the numbers as stat chips
## ([value, label]) and a short drawback line. MutationData's "desc" stays the source of truth for
## the rules and is shown on hover. tests/test_progression.gd checks every mutation has an entry.

## Mutations: [icon, short, chips, drawback].
const MUTATIONS := {
	"spore_sense": ["reveal", "Mark the nearest enemy every turn", [["6", "tiles, through walls"]], "Spore zones infect you twice as fast"],
	"barbed_hide": ["attack", "Melee attackers get hurt and Suppressed", [["3", "damage back"]], "Infects allies next to you"],
	"bone_magazine": ["reload", "Shoot on an empty magazine", [["+2", "damage"]], "Every empty shot adds 5 Infection"],
	"adrenal_surge": ["ability", "A third action this turn", [["+1", "action"]], "Only 1 action next turn"],
	"hollow_bones": ["concealed", "A long run leaves you unseen", [["5", "tiles"]], "+1 damage from every hit"],
	"servo_arm": ["refit", "Gadgets and pocket items cost no action", [["1", "per turn"]], "Screams jam it"],
	"acid_spit": ["suppress", "Spit through cover and Suppress", [["3", "damage"], ["5", "tiles"]], "Infects allies near the target"],
	"kindled_spores": ["incinerate", "Hits set the target alight", [["2", "turns Burning"]], "+2 Infection per ignition"],
	"leech_bite": ["attack", "Claw harder the worse off they are", [["+2", "per status"], ["-3", "Infection per damage"]], "More Infection from infected prey"],
	"chitin_plates": ["armor", "First hit each turn thrown back", [["1", "hit"]], "-1 move, no Hunker"],
	"second_heart": ["health", "Stay up at 1 HP once", [["1", "per fight"]], "+15 Infection when it triggers"],
	"hydraulic_legs": ["refit", "Run at an enemy and land on it", [["4", "damage"], ["4+", "tiles"]], "Screams jam it"],
	"rampage": ["lunge", "Run and claw everything you pass", [["1", "action"]], "Roll for a Lapse afterwards"],
	"bloom": ["bloom", "Spores burst when you're hit", [["3", "splash damage"]], "Infects adjacent allies too"],
	"flies": ["tag", "Marks hurt more and never die out", [["+2", "damage"], ["4", "tiles"]], "+2 Infection when they move"],
	"regenerator": ["guard", "A fresh shield every team phase", [["1", "hit"]], "No Medic heals, +2 Infection a turn"],
	"hollow_voice": ["stun", "Turn an infected enemy on its pack", [["1", "action"]], "Your Lapse chance doubles"],
	"patient_zero": ["mutation", "Mutations cost no Infection", [["1", "free action a turn"]], "Lapse roll every enemy phase"],
}


## {"icon", "short", "chips", "drawback"} for a mutation.
static func mutation(id: String) -> Dictionary:
	var b: Array = MUTATIONS.get(id, [])
	if b.is_empty():
		var m := MutationData.get_def(id)
		return {"icon": "mutation", "short": str(m.get("desc", "")), "chips": [], "drawback": str(m.get("drawback", ""))}
	return {"icon": b[0], "short": b[1], "chips": b[2], "drawback": b[3]}

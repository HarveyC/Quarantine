class_name MutationBrief
extends RefCounted
## The pick card face for every mutation: an icon, one short line, the numbers as stat chips
## ([value, label]) and a short drawback line. MutationData's "desc" stays the source of truth for
## the rules and is shown on hover. tests/test_progression.gd checks every mutation has an entry.

## Mutations: [icon, short, chips, drawback].
const MUTATIONS := {
	"spore_sense": ["reveal", "See infected enemies through walls", [["6", "tiles"]], "Spore zones infect you twice as fast"],
	"adrenal_surge": ["ability", "A third action this turn", [["+1", "action"]], "Only 1 action next turn"],
	"barbed_hide": ["attack", "Melee attackers get hurt", [["2", "damage back"]], "Infects allies next to you"],
	"hollow_bones": ["concealed", "A long run leaves you unseen", [["5", "tiles"]], "+1 damage from every hit"],
	"bone_magazine": ["reload", "Shoot on an empty magazine", [["5", "Infection"]], "Every empty shot adds Infection"],
	"lure_scent": ["overwatch", "Draw enemies into overwatch", [["+15", "ally aim"], ["6", "tiles"]], "Enemies go for you, no Hunker"],
	"clotting_blood": ["guard", "Shield up once when badly hurt", [["1", "per fight"]], "Medic heals are halved"],
	"chitin_plates": ["armor", "First hit each turn thrown back", [["1", "hit"]], "-1 move, no Hunker"],
	"leech_bite": ["attack", "Bite and cleanse for the damage", [["1", "action"]], "More Infection from infected prey"],
	"acid_spit": ["suppress", "Spit through cover and Suppress", [["3", "damage"], ["5", "tiles"]], "Infects allies near the target"],
	"second_heart": ["health", "Stay up at 1 HP once", [["1", "per fight"]], "+15 Infection when it triggers"],
	"rally_musk": ["squad", "Nearby allies act again", [["+1", "action"]], "Each of them gains 3 Infection"],
	"kindled_spores": ["incinerate", "Hits set the target alight", [["1", "turn Burning"]], "+2 Infection per ignition"],
	"hive_hush": ["concealed", "Unaware Infected can't spot you far", [["4", "tiles"]], "Purge on you is half as strong"],
	"rampage": ["lunge", "Run and claw everything you pass", [["1", "action"]], "Roll for a Lapse afterwards"],
	"regenerator": ["guard", "A fresh shield every team phase", [["1", "hit"]], "No Medic heals, +2 Infection a turn"],
	"hollow_voice": ["stun", "Turn an infected enemy on its pack", [["1", "action"]], "Your Lapse chance doubles"],
	"bloom": ["bloom", "Spores burst when you're hit", [["2", "splash damage"]], "Infects adjacent allies too"],
	"overgrowth": ["cover_half", "Grow fungal walls", [["3x3", "patch"], ["2", "turns"]], "The patch is a spore zone"],
	"martyr_strain": ["purge", "Cleanse the squad when you fall", [["-20", "squad Infection"]], "Nobody can talk you down"],
	"shared_blood": ["guard", "Split damage with a partner", [], "If one Lapses, both roll"],
	"twin_sight": ["overwatch", "Share overwatch sight with a partner", [], "Lose an action if far apart"],
	"mirror_graft": ["mutation", "Your partner copies your mutations free", [], "Both pay the Infection"],
	"host_body": ["purge", "Take an ally's Infection for them", [["2", "tiles"], ["1", "per turn"]], "All of it lands on you"],
	"spore_burst": ["bloom", "A spore cloud that eats enemies", [["2", "damage a turn"], ["2", "radius"]], "Allies inside gain Infection"],
	"hive_link": ["siphon", "Lend an ally your Exposed mutation", [["1", "per fight"]], "Your Lapse costs them an action"],
	"flies": ["tag", "Marked enemy takes more from every hit", [["+1", "damage"]], "Flies move on when it dies"],
	"ride_the_wave": ["turned", "Hold off Turning at 100", [["2", "team phases"]], "Turn if the squad fails"],
	"patient_zero": ["mutation", "Actives cost no Infection", [["0", "cost"]], "Lapse roll every enemy phase"],
}


## {"icon", "short", "chips", "drawback"} for a mutation.
static func mutation(id: String) -> Dictionary:
	var b: Array = MUTATIONS.get(id, [])
	if b.is_empty():
		var m := MutationData.get_def(id)
		return {"icon": "mutation", "short": str(m.get("desc", "")), "chips": [], "drawback": str(m.get("drawback", ""))}
	return {"icon": b[0], "short": b[1], "chips": b[2], "drawback": b[3]}

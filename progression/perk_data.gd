class_name PerkData
extends RefCounted
## Class passives and perk pools. OWNER: progression workstream.
## Effects are read by Kit (in-mission hooks) and ClassAbilities; this file is only data.
##
## Perk: {"class", "name", "tag" ("" = untagged), "rare": bool, "desc", optional stat
## grants "max_hp" / "defense" / "mobility" (applied when the soldier spawns), optional
## "ability" (a new ability id granted by the perk).

## One passive per class, always on.
const PASSIVES := {
	"trooper": {"id": "covering_fire", "name": "Covering Fire",
		"desc": "Every miss still suppresses the target, whatever gun you fire."},
	"medic": {"id": "containment", "name": "Containment",
		"desc": "Allies adjacent to you at the start of the team phase lose 5 Infection."},
	"breacher": {"id": "door_kicker", "name": "Door Kicker",
		"desc": "Your shots ignore half cover, whatever gun you fire."},
	"hazmat": {"id": "sealed_suit", "name": "Sealed Suit",
		"desc": "You gain half Infection from every source, but mutations cost 5 more to use."},
	"vector": {"id": "willing_host", "name": "Willing Host",
		"desc": "Start every fight at 25 Infection or more. Mutations cost 5 less to use (minimum 5)."},
	"reaper": {"id": "bloodlust", "name": "Bloodlust",
		"desc": "A melee kill gives back 1 action, once per turn."},
}

const PERKS := {
	# Trooper: Guard and Suppress
	"lockdown": {"class": "trooper", "name": "Lockdown", "tag": "Suppress", "rare": false,
		"desc": "Suppress costs 1 action instead of ending your turn."},
	"pinned_down": {"class": "trooper", "name": "Pinned Down", "tag": "Suppress", "rare": false,
		"desc": "Enemies you Suppress also lose 2 mobility."},
	"steadfast": {"class": "trooper", "name": "Steadfast", "tag": "Guard", "rare": false,
		"desc": "A miss from you also cancels the target's overwatch."},
	"return_fire": {"class": "trooper", "name": "Return Fire", "tag": "Overwatch", "rare": false,
		"desc": "Once per enemy phase, shoot back at the first enemy that shoots you."},
	"hold_the_line": {"class": "trooper", "name": "Hold the Line", "tag": "Guard", "rare": false,
		"desc": "Hunker also covers every ally next to you."},
	"last_stand": {"class": "trooper", "name": "Last Stand", "tag": "Guard", "rare": true,
		"desc": "The first time you would die in a fight, drop to 1 HP instead."},
	"squad_leader": {"class": "trooper", "name": "Squad Leader", "tag": "Guard", "rare": true, "ability": "squad_order",
		"desc": "Once per fight, 1 action: an adjacent ally gains +1 action this turn."},
	"battle_hardened": {"class": "trooper", "name": "Battle Hardened", "tag": "Guard", "rare": false,
		"desc": "After a hit leaves you under half HP, your next shot costs no action."},
	"walking_fire": {"class": "trooper", "name": "Walking Fire", "tag": "Overwatch", "rare": false,
		"desc": "Setting Overwatch reloads your weapon for free."},
	"suppressive_volley": {"class": "trooper", "name": "Suppressive Volley", "tag": "Suppress", "rare": true,
		"desc": "Enemies you Suppress also take 1 damage."},
	# Medic: Purge and Guard
	"long_reach": {"class": "medic", "name": "Long Reach", "tag": "Purge", "rare": false,
		"desc": "Stim works on allies up to 3 tiles away."},
	"field_kit": {"class": "medic", "name": "Field Kit", "tag": "Purge", "rare": false,
		"desc": "Your first Stim each fight uses no dose."},
	"transfusion": {"class": "medic", "name": "Transfusion", "tag": "Purge", "rare": false,
		"desc": "The Infection a Stim removes hits the nearest enemy as damage, 1 per 5."},
	"purge": {"class": "medic", "name": "Flush", "tag": "Purge", "rare": false, "ability": "purge",
		"desc": "New ability: remove 30 Infection from an adjacent ally."},
	"calm_voice": {"class": "medic", "name": "Calm Voice", "tag": "Purge", "rare": false,
		"desc": "Talking down a Lapsed ally works from 3 tiles and also removes 10 Infection."},
	"triage_cover": {"class": "medic", "name": "Triage Cover", "tag": "Guard", "rare": false,
		"desc": "Stim hides the patient: nothing farther than 3 tiles can target them for a turn."},
	"overdrive": {"class": "medic", "name": "Overdrive", "tag": "Strain", "rare": true,
		"desc": "Stim also gives the target +1 action this turn, but adds 10 Infection."},
	"steady_hands": {"class": "medic", "name": "Steady Hands", "tag": "Guard", "rare": false,
		"desc": "After a Stim, your next Stim costs no action."},
	"field_surgeon": {"class": "medic", "name": "Field Surgeon", "tag": "Purge", "rare": true,
		"desc": "Stim also clears Burning, Suppressed and stun from the patient and reloads their weapon."},
	# Breacher: Close and Suppress
	"kick_in": {"class": "breacher", "name": "Kick In", "tag": "Close", "rare": false,
		"desc": "After Breach you keep 1 move action instead of ending your turn."},
	"long_fuse": {"class": "breacher", "name": "Long Fuse", "tag": "Close", "rare": false,
		"desc": "Breach range becomes 3."},
	"frag_charge": {"class": "breacher", "name": "Frag Charge", "tag": "Close", "rare": false,
		"desc": "Breach also deals 5 damage to every unit adjacent to the target."},
	"run_and_gun": {"class": "breacher", "name": "Run and Gun", "tag": "Close", "rare": false,
		"desc": "Once per fight, after moving twice in a turn you can still shoot."},
	"shell_game": {"class": "breacher", "name": "Shell Game", "tag": "Close", "rare": false,
		"desc": "Reload costs no action."},
	"brawler": {"class": "breacher", "name": "Brawler", "tag": "Close", "rare": false,
		"desc": "Enemies that hit you in melee take 2 damage."},
	"shrapnel": {"class": "breacher", "name": "Shrapnel", "tag": "Suppress", "rare": true,
		"desc": "Enemies that survive Breach are Suppressed."},
	"juggernaut": {"class": "breacher", "name": "Juggernaut", "tag": "Guard", "rare": true,
		"desc": "A shot at a flanked enemy stuns it, once a turn."},
	"shaped_charge": {"class": "breacher", "name": "Shaped Charge", "tag": "Suppress", "rare": false,
		"desc": "Breach also blows the walls, cover and roofs around the target apart."},
	"adrenaline": {"class": "breacher", "name": "Adrenaline", "tag": "Close", "rare": true,
		"desc": "Once per turn, a kill within 3 tiles removes 10 Infection from you."},
	# Hazmat: Burn and Purge
	"clean_burn": {"class": "hazmat", "name": "Clean Burn", "tag": "Burn", "rare": false,
		"desc": "Incinerate and its fire never hurt allies."},
	"napalm": {"class": "hazmat", "name": "Napalm", "tag": "Burn", "rare": false,
		"desc": "Fire lasts 2 turns."},
	"wide_nozzle": {"class": "hazmat", "name": "Wide Nozzle", "tag": "Burn", "rare": false,
		"desc": "The Incinerate cone reaches 4 tiles."},
	"firewall": {"class": "hazmat", "name": "Firewall", "tag": "Burn", "rare": false,
		"desc": "Incinerate becomes a 4-tile line instead of a cone."},
	"decon_shower": {"class": "hazmat", "name": "Decon Shower", "tag": "Purge", "rare": false, "ability": "decon",
		"desc": "New ability: an adjacent ally loses 10 Infection and gains none until the next team phase."},
	"flashover": {"class": "hazmat", "name": "Flashover", "tag": "Burn", "rare": false,
		"desc": "A Burning enemy that dies explodes for 6 damage on every enemy next to it."},
	"backdraft": {"class": "hazmat", "name": "Backdraft", "tag": "Burn", "rare": true,
		"desc": "Incinerate cooldown drops to 1."},
	"belt_fed": {"class": "hazmat", "name": "Belt Fed", "tag": "Suppress", "rare": false,
		"desc": "+4 rounds in your magazine, and Suppress spends none."},
	"fuel_line": {"class": "hazmat", "name": "Fuel Line", "tag": "Burn", "rare": false,
		"desc": "Every hit on a Burning enemy adds 2 turns to its fire."},
	"decon_protocol": {"class": "hazmat", "name": "Decon Protocol", "tag": "Purge", "rare": true,
		"desc": "Allies adjacent to you at the start of the team phase lose 5 Infection."},
	# Vector: Strain and Purge
	"deep_siphon": {"class": "vector", "name": "Deep Siphon", "tag": "Purge", "rare": false,
		"desc": "Siphon moves up to 25 Infection and reaches 3 tiles."},
	"symbiote": {"class": "vector", "name": "Symbiote", "tag": "Strain", "rare": false,
		"desc": "Each Infection tier you reach for the first time grants one free action."},
	"iron_will": {"class": "vector", "name": "Iron Will", "tag": "Purge", "rare": false,
		"desc": "Your Lapse chance is halved."},
	"open_veins": {"class": "vector", "name": "Open Veins", "tag": "Strain", "rare": false,
		"desc": "At Exposed or higher, every kill Marks the enemies within 2 tiles of the victim."},
	"feed": {"class": "vector", "name": "Feed", "tag": "Strain", "rare": false,
		"desc": "Kills remove 10 Infection from you, and a kill on an Infected enemy removes 10 more."},
	"brink": {"class": "vector", "name": "Brink", "tag": "Strain", "rare": true,
		"desc": "Once per fight, when you would Turn, drop to 74 Infection and take 3 damage instead."},
	"apex": {"class": "vector", "name": "Apex", "tag": "Strain", "rare": true,
		"desc": "Mutations cost a further 5 less to use (minimum 5)."},
	"contagion": {"class": "vector", "name": "Contagion", "tag": "Strain", "rare": false,
		"desc": "A hit on an Infected enemy also hurts every Infected enemy within 2 tiles for half."},
	"spore_veil": {"class": "vector", "name": "Spore Veil", "tag": "Strain", "rare": true,
		"desc": "While Exposed or higher, enemies next to you when your turn ends take 2 damage and are Suppressed."},
	# Reaper: Close and Strain
	"bleed_out": {"class": "reaper", "name": "Bleed Out", "tag": "Close", "rare": false,
		"desc": "Melee hits make the target bleed: 1 damage at the start of each of its next 2 turns."},
	"harvest": {"class": "reaper", "name": "Harvest", "tag": "Strain", "rare": false,
		"desc": "Melee kills remove 10 Infection from you."},
	"long_stride": {"class": "reaper", "name": "Long Stride", "tag": "Close", "rare": false,
		"desc": "Lunge reaches 6 tiles."},
	"riposte": {"class": "reaper", "name": "Riposte", "tag": "Guard", "rare": false,
		"desc": "Once per enemy phase, strike back at the first enemy that hits you in melee."},
	"hamstring": {"class": "reaper", "name": "Hamstring", "tag": "Close", "rare": false,
		"desc": "Melee hits cost the target 2 mobility on its next turn."},
	"red_mist": {"class": "reaper", "name": "Red Mist", "tag": "Strain", "rare": true,
		"desc": "At Critical Infection, your melee strikes never miss."},
	"cleave": {"class": "reaper", "name": "Cleave", "tag": "Close", "rare": true,
		"desc": "Lunge also strikes every other enemy next to where you land."},
}


## Perk ids in a class's pool, in table order.
static func pool(kind: String) -> Array[String]:
	var out: Array[String] = []
	for id in PERKS:
		if PERKS[id]["class"] == kind:
			out.append(id)
	return out


static func passive(kind: String) -> Dictionary:
	return PASSIVES.get(kind, {})

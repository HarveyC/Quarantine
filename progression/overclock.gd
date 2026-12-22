class_name Overclock
extends RefCounted
## Overclocks: a rank-up rewrites one item the soldier carries. Every item has two branches and takes
## one of them; the branch stays with the item through the stash and dies with it if it's scrapped.
##
## A gear slot holds {"id", "oc"}: 0 = as found, 1 or 2 = the branch it took. A branch is one of:
##   "rule": true          GearFx / GearTricks / GearLinks play the item by a looser rule (`GearFx.rule`)
##   "perks": [ids]        class-kit hooks in Kit and ClassAbilities (`Kit.has_perk`), stamped at spawn
##   "on" / "if" / "do"    an extra link run here: when "on" happens and "if" holds, each [verb, who]
##                         in "do" lands. Once a turn per item, so chains across items always end.
## Keystones and guns have no branches. tests/test_overclock.gd holds the table to these shapes.

const BRANCHES := {
	"incendiary_rounds": [
		{"name": "Splash fire", "desc": "Once a turn, a hit also sets every enemy next to the target Burning",
			"on": "hit", "do": [["burn", "near"]]},
		{"name": "Flash burn", "desc": "Once a turn, a hit on an enemy that was already Burning stuns it",
			"on": "hit", "if": "found_burning", "do": [["stun", "t"]]},
	],
	"ember_loader": [
		{"name": "Open breech", "desc": "Reloading sets every enemy within 3 tiles Burning, not only the nearest",
			"rule": true},
		{"name": "Hot start", "desc": "Once a turn, reloading also fires a free shot at the nearest Burning enemy",
			"on": "reload", "do": [["shot", "burning"]]},
	],
	"ember_plating": [
		{"name": "Furnace skin", "desc": "Once a turn, a hit on you sets every enemy next to you Burning",
			"on": "hurt", "do": [["burn", "around"]]},
		{"name": "Blinding heat", "desc": "Once a turn, the enemy that damages you is also Suppressed",
			"on": "hurt", "do": [["suppress", "t"]]},
	],
	"rig_incinerate": [
		{"name": "Cook off", "desc": "A Burning enemy that dies explodes for 6 damage on every enemy next to it",
			"perks": ["flashover"]},
		{"name": "Clean burn", "desc": "Incinerate and its fire never hurt allies, and the fire lasts 2 turns",
			"perks": ["clean_burn", "napalm"]},
	],
	"pilot_light": [
		{"name": "Blowtorch", "desc": "Once a turn, a hit on a Burning enemy sets every enemy next to it Burning",
			"on": "hit", "if": "found_burning", "do": [["burn", "near"]]},
		{"name": "Slow match", "desc": "Once a turn, a hit on a Burning enemy puts the round back in your magazine",
			"on": "hit", "if": "found_burning", "do": [["round", "self"]]},
	],
	"phosphor_rounds": [
		{"name": "Burn notice", "desc": "Once a turn, killing a Burning enemy gives an action back",
			"on": "kill", "if": "burning", "do": [["action", "self"]]},
		{"name": "White glare", "desc": "Once a turn, killing a Burning enemy Marks every enemy within 2 tiles of it",
			"on": "kill", "if": "burning", "do": [["mark", "near2"]]},
	],
	"cinder_lens": [
		{"name": "Heat haze", "desc": "Once a turn, setting an enemy Burning also Marks the enemies next to it",
			"on": "ignite", "do": [["mark", "near"]]},
		{"name": "Firing lens", "desc": "Once a turn, an enemy you set Burning also draws a free shot from you",
			"on": "ignite", "do": [["shot", "t"]]},
	],
	"flame_coat": [
		{"name": "Fire blanket", "desc": "Once a turn, a hit from a Burning enemy gives you a one-hit shield",
			"on": "hurt", "if": "burning", "do": [["shield", "self"]]},
		{"name": "Walking furnace", "desc": "Once a turn, ending a move next to enemies sets them Burning",
			"on": "move", "do": [["burn", "around"]]},
	],
	"sig_flashover": [
		{"name": "Quick fuse", "desc": "Using Flashover gives its action back",
			"on": "ability", "ability": "flashover", "do": [["action", "self"]]},
		{"name": "Afterglow", "desc": "Once a turn, killing a Burning enemy cuts your signature ability's cooldown by 1",
			"on": "kill", "if": "burning", "do": [["sig", "self"]]},
	],
	"laser_sight": [
		{"name": "Scatter beam", "desc": "Once a turn, a hit on a Marked enemy also Marks every enemy next to it",
			"on": "hit", "if": "found_marked", "do": [["mark", "near"]]},
		{"name": "Hot beam", "desc": "Your first hit each turn also sets the target Burning",
			"on": "hit", "do": [["burn", "t"]]},
	],
	"flare_launcher": [
		{"name": "Magnesium flare", "desc": "The flare also sets every enemy it catches Burning",
			"on": "ability", "ability": "gear:flare_launcher", "do": [["burn", "units"]]},
		{"name": "Star shell", "desc": "Firing the flare puts you on overwatch",
			"on": "ability", "ability": "gear:flare_launcher", "do": [["overwatch", "self"]]},
	],
	"signal_drum": [
		{"name": "Rattle", "desc": "Once a turn, reloading also Suppresses the nearest enemy you can see",
			"on": "reload", "do": [["suppress", "nearest"]]},
		{"name": "Quick drum", "desc": "Once a turn, reloading gives an action back",
			"on": "reload", "do": [["action", "self"]]},
	],
	"targeting_optic": [
		{"name": "Threat net", "desc": "The first enemy you Mark each turn is also Suppressed",
			"on": "mark", "do": [["suppress", "t"]]},
		{"name": "Kill order", "desc": "Once a turn, killing a Marked enemy Marks every enemy within 2 tiles of it",
			"on": "kill", "if": "marked", "do": [["mark", "near2"]]},
	],
	"chain_link": [
		{"name": "Hot links", "desc": "The first enemy you Mark each turn also starts Burning",
			"on": "mark", "do": [["burn", "t"]]},
		{"name": "Next link", "desc": "Once a turn, killing a Marked enemy fires a free shot at the nearest Marked enemy",
			"on": "kill", "if": "marked", "do": [["shot", "marked"]]},
	],
	"spotter_scope": [
		{"name": "Pinpoint", "desc": "Once a turn, a hit on a Marked enemy also Suppresses it",
			"on": "hit", "if": "found_marked", "do": [["suppress", "t"]]},
		{"name": "Lying in wait", "desc": "Once a turn, killing a Marked enemy puts you on overwatch",
			"on": "kill", "if": "marked", "do": [["overwatch", "self"]]},
	],
	"echo_array": [
		{"name": "Feedback", "desc": "Once a turn, a hit on a Marked enemy also Suppresses every other Marked enemy you can see",
			"on": "hit", "if": "found_marked", "do": [["suppress", "all_marked"]]},
		{"name": "Resonance", "desc": "Once a turn, a hit on a Marked enemy cuts your signature ability's cooldown by 1",
			"on": "hit", "if": "found_marked", "do": [["sig", "self"]]},
	],
	"headhunter": [
		{"name": "Open contract", "desc": "The hit that lands twice no longer uses up the Mark",
			"rule": true},
		{"name": "Skull ringer", "desc": "Once a turn, a hit on a Marked enemy also stuns it",
			"on": "hit", "if": "found_marked", "do": [["stun", "t"]]},
	],
	"bounty_ledger": [
		{"name": "Paid in rounds", "desc": "Once a turn, a kill on a Marked, Burning or Suppressed enemy reloads your weapon",
			"on": "kill", "if": "status", "do": [["reload", "self"]]},
		{"name": "Advance payment", "desc": "Using your signature ability Marks the two nearest enemies you can see",
			"on": "ability", "ability": "signature", "do": [["mark", "nearest2"]]},
	],
	"shock_rounds": [
		{"name": "Overload", "desc": "Once a turn, a hit on an enemy that was already Suppressed stuns it",
			"on": "hit", "if": "found_suppressed", "do": [["stun", "t"]]},
		{"name": "Arc round", "desc": "Once a turn, a hit also Suppresses every enemy next to the target",
			"on": "hit", "do": [["suppress", "near"]]},
	],
	"rig_suppress": [
		{"name": "Short bursts", "desc": "Suppress no longer ends your turn",
			"perks": ["lockdown"]},
		{"name": "Wide arc", "desc": "Suppress also Suppresses every enemy next to the target",
			"on": "ability", "ability": "suppress", "do": [["suppress", "near"]]},
	],
	"pin_tag_rounds": [
		{"name": "Cross tag", "desc": "Once a turn, Suppress on an enemy Marks every enemy next to it",
			"on": "suppress", "do": [["mark", "near"]]},
		{"name": "Nailed down", "desc": "Once a turn, a hit on a Marked enemy also roots it",
			"on": "hit", "if": "found_marked", "do": [["root", "t"]]},
	],
	"cascade_rounds": [
		{"name": "Raw nerve", "desc": "The first enemy you Suppress each turn is also Marked",
			"on": "suppress", "do": [["mark", "t"]]},
		{"name": "Panic", "desc": "Once a turn, killing a Suppressed enemy Suppresses every enemy within 2 tiles of it",
			"on": "kill", "if": "suppressed", "do": [["suppress", "near2"]]},
	],
	"pressure_nozzle": [
		{"name": "Wide spray", "desc": "Once a turn, Suppress on an enemy also sets every enemy next to it Burning",
			"on": "suppress", "do": [["burn", "near"]]},
		{"name": "Water hammer", "desc": "The first enemy you Suppress each turn is also shoved back a tile and rooted",
			"on": "suppress", "do": [["shove", "t"], ["root", "t"]]},
	],
	"hollow_points": [
		{"name": "Deep pin", "desc": "Stunning a Suppressed enemy no longer uses up the Suppress",
			"rule": true},
		{"name": "Red pin", "desc": "Once a turn, a hit on a Suppressed enemy also Marks it",
			"on": "hit", "if": "found_suppressed", "do": [["mark", "t"]]},
	],
	"double_tap": [
		{"name": "Locked wrist", "desc": "The second shot has no aim penalty",
			"rule": true},
		{"name": "Sighting shot", "desc": "Your first hit each turn also Marks the target, so the second shot finds the Mark",
			"on": "hit", "do": [["mark", "t"]]},
	],
	"breach_and_clear": [
		{"name": "Room clearer", "desc": "Within 3 tiles, every hit on a Suppressed enemy lands twice, not only the first",
			"rule": true},
		{"name": "Next room", "desc": "Once a turn, killing a Suppressed enemy gives an action back",
			"on": "kill", "if": "suppressed", "do": [["action", "self"]]},
	],
	"extended_mag": [
		{"name": "Rolling barrage", "desc": "Once a turn, reloading first Suppresses the nearest enemy you can see",
			"on": "reload", "do": [["suppress", "nearest"]]},
		{"name": "Twin drum", "desc": "A Reload fires at two Suppressed enemies, not one",
			"rule": true},
	],
	"bipod": [
		{"name": "Clear lanes", "desc": "Half cover no longer saves an enemy from the second shot",
			"rule": true},
		{"name": "Beaten zone", "desc": "Once a turn, an Overwatch hit Suppresses the target and every enemy next to it",
			"on": "ow_hit", "do": [["suppress", "t"], ["suppress", "near"]]},
	],
	"expanding_rounds": [
		{"name": "Barbed", "desc": "The wound also roots the target",
			"rule": true},
		{"name": "Tracer burn", "desc": "Once a turn, an Overwatch hit also sets the target Burning",
			"on": "ow_hit", "do": [["burn", "t"]]},
	],
	"hair_trigger": [
		{"name": "Held trigger", "desc": "Shots at newly Marked enemies no longer use up your overwatch",
			"rule": true},
		{"name": "Sympathetic fire", "desc": "Once a turn, an Overwatch hit Marks every enemy next to the target",
			"on": "ow_hit", "do": [["mark", "near"]]},
	],
	"patient_eye": [
		{"name": "Wide stare", "desc": "Overwatch hits also Mark the enemies next to the target",
			"rule": true},
		{"name": "Unblinking", "desc": "Once a turn, an Overwatch hit puts you back on overwatch",
			"on": "ow_hit", "do": [["overwatch", "self"]]},
	],
	"ready_stance": [
		{"name": "Braced", "desc": "Once a turn, reloading gives you a one-hit shield",
			"on": "reload", "do": [["shield", "self"]]},
		{"name": "Self feeder", "desc": "Once a turn, an Overwatch hit reloads your weapon",
			"on": "ow_hit", "do": [["reload", "self"]]},
	],
	"steady_hands": [
		{"name": "Shooting rest", "desc": "Once a turn, a hit made without moving Suppresses the target",
			"on": "hit", "if": "still", "do": [["suppress", "t"]]},
		{"name": "Long watch", "desc": "Once a turn, a kill made without moving puts you on overwatch",
			"on": "kill", "if": "still", "do": [["overwatch", "self"]]},
	],
	"match_rounds": [
		{"name": "All hours", "desc": "Overwatch hits count as further hits too",
			"rule": true},
		{"name": "Same hole", "desc": "Once a turn, a second hit on the same target stuns it",
			"on": "hit", "if": "repeat", "do": [["stun", "t"]]},
	],
	"sentry_turret": [
		{"name": "Paired watch", "desc": "Deploying the turret puts you on overwatch",
			"on": "ability", "ability": "gear:sentry_turret", "do": [["overwatch", "self"]]},
		{"name": "Incendiary feed", "desc": "The turret's hits also set the target Burning",
			"rule": true},
	],
	"sig_lockdown": [
		{"name": "Sandbags", "desc": "Using Lockdown gives you a one-hit shield",
			"on": "ability", "ability": "lockdown", "do": [["shield", "self"]]},
		{"name": "Standing order", "desc": "Once a turn, an Overwatch hit cuts your signature ability's cooldown by 1",
			"on": "ow_hit", "do": [["sig", "self"]]},
	],
	"flash_fry": [
		{"name": "Grease fire", "desc": "Once a turn, a kill within 3 tiles leaves fire where the enemy fell",
			"on": "kill", "if": "close", "do": [["fire", "t"]]},
		{"name": "Flash blind", "desc": "Once a turn, a kill within 3 tiles Suppresses every enemy within 2 tiles of the victim",
			"on": "kill", "if": "close", "do": [["suppress", "near2"]]},
	],
	"speed_loader": [
		{"name": "Slam fire", "desc": "Once a turn, reloading fires a free shot at the nearest enemy you can see",
			"on": "reload", "do": [["shot", "nearest"]]},
		{"name": "Top off", "desc": "Once a turn, a kill within 3 tiles reloads your weapon",
			"on": "kill", "if": "close", "do": [["reload", "self"]]},
	],
	"light_harness": [
		{"name": "Blur", "desc": "Once a turn, a move of 4 or more tiles gives you a one-hit shield",
			"on": "move", "if": "long", "do": [["shield", "self"]]},
		{"name": "Hit and run", "desc": "Once a turn, a kill made after moving gives an action back",
			"on": "kill", "if": "moved", "do": [["action", "self"]]},
	],
	"kill_chain": [
		{"name": "No brakes", "desc": "Every kill gives its action back, not only the first each turn",
			"rule": true},
		{"name": "Belt runner", "desc": "Once a turn, a kill reloads your weapon",
			"on": "kill", "do": [["reload", "self"]]},
	],
	"slug_rounds": [
		{"name": "Shock front", "desc": "Once a turn, a hit within 3 tiles Suppresses every enemy next to the target",
			"on": "hit", "if": "close", "do": [["suppress", "near"]]},
		{"name": "Point blank", "desc": "Once a turn, a hit within 3 tiles gives you a one-hit shield",
			"on": "hit", "if": "close", "do": [["shield", "self"]]},
	],
	"choke": [
		{"name": "Open choke", "desc": "Once a turn, a hit within 3 tiles passes the target's Mark, Burning and Suppress to every enemy next to it",
			"on": "hit", "if": "close", "do": [["spread", "near"]]},
		{"name": "Second barrel", "desc": "Once a turn, a kill within 3 tiles fires a free shot at the nearest enemy you can see",
			"on": "kill", "if": "close", "do": [["shot", "nearest"]]},
	],
	"exo_frame": [
		{"name": "Shoulder gun", "desc": "Once a turn, a move that ends next to an enemy fires a free shot at it",
			"on": "move", "do": [["shot", "adjacent"]]},
		{"name": "Piston slam", "desc": "Once a turn, a move that ends next to an enemy also stuns it",
			"on": "move", "do": [["stun", "adjacent"]]},
	],
	"reaper_blade": [
		{"name": "Full circle", "desc": "Lunge also strikes every other enemy next to where you land",
			"perks": ["cleave"]},
		{"name": "Hooked edge", "desc": "Your melee hits leave the target bleeding for 2 turns and slow its next move",
			"perks": ["bleed_out", "hamstring"]},
	],
	"rig_breach": [
		{"name": "Kick in", "desc": "After Breach you can still move",
			"perks": ["kick_in"]},
		{"name": "Frag charge", "desc": "Breach also deals 5 damage to everything next to the target and blows the walls around it apart",
			"perks": ["frag_charge", "shaped_charge"]},
	],
	"sig_bring_down": [
		{"name": "Dust and glass", "desc": "Every enemy hit by Bring Down is also Marked",
			"on": "ability", "ability": "bring_down", "do": [["mark", "t"], ["mark", "near"]]},
		{"name": "Fuel lines", "desc": "Every enemy hit by Bring Down is also set Burning",
			"on": "ability", "ability": "bring_down", "do": [["burn", "t"], ["burn", "near"]]},
	],
	"sig_death_sweep": [
		{"name": "Whirling guard", "desc": "Using Death Sweep gives you a one-hit shield",
			"on": "ability", "ability": "death_sweep", "do": [["shield", "self"]]},
		{"name": "Red tally", "desc": "Once a turn, a kill within 3 tiles cuts your signature ability's cooldown by 1",
			"on": "kill", "if": "close", "do": [["sig", "self"]]},
	],
	"spore_rounds": [
		{"name": "Spore cloud", "desc": "Once a turn, a hit made while Exposed or higher Marks every enemy next to the target",
			"on": "hit", "if": "exposed", "do": [["mark", "near"]]},
		{"name": "Shedding rounds", "desc": "Once a turn, a hit made while Exposed or higher removes 5 Infection from you",
			"on": "hit", "if": "exposed", "do": [["cleanse", "self"]]},
	],
	"adrenal_pump": [
		{"name": "Overpressure", "desc": "Using the pump also gives you an action",
			"on": "ability", "ability": "gear:adrenal_pump", "do": [["action", "self"]]},
		{"name": "Cold sweat", "desc": "Using the pump also gives you a one-hit shield and reloads your weapon",
			"on": "ability", "ability": "gear:adrenal_pump", "do": [["shield", "self"], ["reload", "self"]]},
	],
	"leech_rounds": [
		{"name": "Numbing agent", "desc": "Once a turn, a hit made while Exposed or higher also Suppresses the target",
			"on": "hit", "if": "exposed", "do": [["suppress", "t"]]},
		{"name": "Full drink", "desc": "Once a turn, killing a Marked enemy removes 5 Infection from you",
			"on": "kill", "if": "marked", "do": [["cleanse", "self"]]},
	],
	"volatile_spores": [
		{"name": "Spreading bloom", "desc": "Once a turn, a hit on a Burning enemy sets every enemy next to it Burning",
			"on": "hit", "if": "found_burning", "do": [["burn", "near"]]},
		{"name": "Spore mine", "desc": "Once a turn, killing a Burning enemy deals 3 damage to every enemy within 2 tiles of it",
			"on": "kill", "if": "burning", "do": [["damage", "near2"]]},
	],
	"rig_siphon": [
		{"name": "Contagion", "desc": "A hit on an Infected enemy also hurts every Infected enemy within 2 tiles for half",
			"perks": ["contagion"]},
		{"name": "Open veins", "desc": "At Exposed or higher, every kill Marks the enemies within 2 tiles of the victim",
			"perks": ["open_veins"]},
	],
	"sig_vent": [
		{"name": "Choking cloud", "desc": "Vent also Suppresses every enemy within 2 tiles",
			"on": "ability", "ability": "vent", "do": [["suppress", "around2"]]},
		{"name": "Pressure release", "desc": "Using Vent gives its action back",
			"on": "ability", "ability": "vent", "do": [["action", "self"]]},
	],
	"hazard_liner": [
		{"name": "Sealed seam", "desc": "The first time you remove Infection each turn, you gain a one-hit shield",
			"on": "purge", "do": [["shield", "self"]]},
		{"name": "Wicking layer", "desc": "Once a turn, an enemy that damages you also knocks 5 Infection out of you",
			"on": "hurt", "do": [["cleanse", "self"]]},
	],
	"purifier_rounds": [
		{"name": "Bleach burn", "desc": "The first time you remove Infection each turn, the nearest enemy you can see starts Burning",
			"on": "purge", "do": [["burn", "nearest"]]},
		{"name": "Clean kill", "desc": "Once a turn, a kill gives you a one-hit shield",
			"on": "kill", "do": [["shield", "self"]]},
	],
	"serum_lance": [
		{"name": "Cold needle", "desc": "The first time you remove Infection each turn, the nearest enemy you can see is Suppressed",
			"on": "purge", "do": [["suppress", "nearest"]]},
		{"name": "Reflex needle", "desc": "The first time you remove Infection each turn, you fire a free shot at the nearest enemy you can see",
			"on": "purge", "do": [["shot", "nearest"]]},
	],
	"rig_stim": [
		{"name": "Overdrive", "desc": "Stim also gives the target an action this turn, but adds 10 Infection",
			"perks": ["overdrive"]},
		{"name": "Field surgeon", "desc": "Stim also clears Burning, Suppressed and stun from the patient and reloads their weapon",
			"perks": ["field_surgeon"]},
	],
	"sig_quarantine_field": [
		{"name": "Hard border", "desc": "Using Quarantine Field also Suppresses every enemy within 2 tiles",
			"on": "ability", "ability": "quarantine_field", "do": [["suppress", "around2"]]},
		{"name": "Scorched border", "desc": "Using Quarantine Field also sets every enemy within 2 tiles Burning",
			"on": "ability", "ability": "quarantine_field", "do": [["burn", "around2"]]},
	],
	"plated_rig": [
		{"name": "Stare down", "desc": "Once a turn, the enemy that damages you is Suppressed",
			"on": "hurt", "do": [["suppress", "t"]]},
		{"name": "Dead weight", "desc": "Once a turn, a Suppressed enemy that damages you is stunned",
			"on": "hurt", "if": "suppressed", "do": [["stun", "t"]]},
	],
	"kevlar_vest": [
		{"name": "Field repair", "desc": "Once a turn, a kill re-seats the plate",
			"on": "kill", "do": [["plate", "self"]]},
		{"name": "Shock plate", "desc": "Once a turn, the enemy that damages you is shoved back a tile and Suppressed",
			"on": "hurt", "do": [["shove", "t"], ["suppress", "t"]]},
	],
	"riot_shield": [
		{"name": "Iron rim", "desc": "The adjacent enemy that hits you is also stunned",
			"rule": true},
		{"name": "Gun port", "desc": "Once a turn, a hit on you puts you on overwatch",
			"on": "hurt", "do": [["overwatch", "self"]]},
	],
	"ballistic_plate": [
		{"name": "Shrapnel burst", "desc": "Once a turn, a hit on you Suppresses every enemy next to you",
			"on": "hurt", "do": [["suppress", "around"]]},
		{"name": "Bright spall", "desc": "Once a turn, a hit on you Marks every enemy next to you",
			"on": "hurt", "do": [["mark", "around"]]},
	],
	"plated_ribs": [
		{"name": "Pain reader", "desc": "Once a turn, a hit on you cuts your signature ability's cooldown by 1",
			"on": "hurt", "do": [["sig", "self"]]},
		{"name": "Caged", "desc": "Once a turn, the enemy that damages you is rooted",
			"on": "hurt", "do": [["root", "t"]]},
	],
	"retaliation_plate": [
		{"name": "Overbearing", "desc": "The enemy that damages you is also Suppressed",
			"rule": true},
		{"name": "Answering fire", "desc": "Once a turn, the enemy that damages you draws a free shot from you",
			"on": "hurt", "do": [["shot", "t"]]},
	],
	"trench_maul": [
		{"name": "Back swing", "desc": "Shield Bash has no cooldown",
			"rule": true},
		{"name": "Ground pound", "desc": "Shield Bash also Suppresses every enemy next to you",
			"on": "ability", "ability": "bash", "do": [["suppress", "around"]]},
	],
	"deployable_cover": [
		{"name": "Second wall", "desc": "Use it twice per fight",
			"rule": true},
		{"name": "Angled plate", "desc": "Placing the barricade gives you a one-hit shield",
			"on": "ability", "ability": "gear:deployable_cover", "do": [["shield", "self"]]},
	],
}

const TRIGGERS: Array[String] = ["hit", "ow_hit", "kill", "mark", "ignite", "suppress", "reload", "hurt", "purge", "ability", "move"]
const CONDITIONS: Array[String] = ["", "found_marked", "found_burning", "found_suppressed", "marked", "burning", "suppressed", "status",
	"close", "exposed", "still", "moved", "long", "repeat"]
const VERBS: Array[String] = ["mark", "burn", "suppress", "stun", "root", "shove", "damage", "spread", "shot", "fire",
	"round", "reload", "action", "sig", "cleanse", "shield", "overwatch", "plate"]
const TARGETS: Array[String] = ["self", "t", "near", "near2", "around", "around2", "adjacent", "nearest", "nearest2", "marked", "all_marked", "burning", "units"]

const CLEANSE := 5
const DAMAGE := 3
const LONG_MOVE := 4


# ---------------------------------------------------------------- data

static func can_take(id: String) -> bool:
	return BRANCHES.has(id)


## Branch `oc` (1 or 2) of item `id`, {} for none.
static func branch(id: String, oc: int) -> Dictionary:
	var b: Array = BRANCHES.get(id, [])
	return b[oc - 1] if oc >= 1 and oc <= b.size() else {}


static func branch_name(id: String, oc: int) -> String:
	return str(branch(id, oc).get("name", ""))


## Pick keys are "item:branch" (Progression's offers and actions carry them).
static func key(id: String, oc: int) -> String:
	return "%s:%d" % [id, oc]


static func item_of(k: String) -> String:
	return k.get_slice(":", 0)


static func branch_of(k: String) -> int:
	return int(k.get_slice(":", 1))


## The kit hooks (Kit.has_perk) the gear in these slots switches on.
static func perks_of(slots: Dictionary) -> Array:
	var out: Array = []
	for slot in slots:
		var e = slots[slot]
		if e != null:
			out.append_array(branch(str(e.id), int(e.get("oc", 0))).get("perks", []))
	return out


# ---------------------------------------------------------------- triggers

## A shot or a melee strike landed on `t`. Before kills are handled, so `t` may be dead already.
static func on_hit(s: GameState, u: Unit, t: Unit, reaction: bool, found: Dictionary) -> void:
	var ctx := {"t": t, "found": found}
	_run(s, u, "hit", ctx)
	if reaction:
		_run(s, u, "ow_hit", ctx)


static func on_kill(s: GameState, u: Unit, t: Unit) -> void:
	_run(s, u, "kill", {"t": t})


static func on_mark(s: GameState, u: Unit, t: Unit) -> void:
	_run(s, u, "mark", {"t": t})


static func on_ignite(s: GameState, u: Unit, t: Unit) -> void:
	_run(s, u, "ignite", {"t": t})


static func on_suppress(s: GameState, u: Unit, t: Unit) -> void:
	_run(s, u, "suppress", {"t": t})


static func on_reload(s: GameState, u: Unit) -> void:
	_run(s, u, "reload", {})


static func on_purge(s: GameState, u: Unit) -> void:
	_run(s, u, "purge", {})


static func on_move(s: GameState, u: Unit) -> void:
	_run(s, u, "move", {})


## The damage has landed (Rules.deal_damage), so a shield from this is for the next hit.
static func on_hurt(s: GameState, u: Unit, source: Unit) -> void:
	if source != null and source.is_enemy_of(u):
		_run(s, u, "hurt", {"t": source})


## `u` finished using ability `id`. What it hit is read off its own event.
static func on_ability(s: GameState, u: Unit, id: String) -> void:
	if not u.status.has("gear"):
		return
	var ctx := {"ability": id, "units": []}
	for i in range(s.log.size() - 1, -1, -1):
		var ev: Dictionary = s.log[i]
		if ev.get("type") == "ability" and ev.get("ability") == id and int(ev.get("unit", -1)) == u.id:
			if ev.has("target"):
				ctx["t"] = s.get_unit(int(ev.target))
			for uid in ev.get("units", []):
				ctx.units.append(s.get_unit(int(uid)))
			break
	_run(s, u, "ability", ctx)


static func _run(s: GameState, u: Unit, on: String, ctx: Dictionary) -> void:
	if u == null or u.team != Types.Team.PLAYER or not u.status.has("gear") or s.turn <= 0:
		return
	var gear: Dictionary = u.status.gear
	for slot in gear:
		if s.phase == Types.Phase.ENDED or not u.is_alive():
			return
		var id := str(gear[slot].id)
		var oc := int(gear[slot].get("oc", 0))
		if oc == 0 or not GearFx.has(u, id):
			continue
		var b := branch(id, oc)
		if b.get("on", "") != on or (on == "ability" and not _ability_fits(b.ability, ctx.ability)):
			continue
		var used: Dictionary = u.status.get("oc_turn", {})
		if int(used.get(id, -1)) == s.turn or not _holds(s, u, str(b.get("if", "")), ctx):
			continue
		var plan: Array = []
		for d in b["do"]:
			var who := _targets(s, u, str(d[0]), str(d[1]), ctx)
			if not who.is_empty():
				plan.append([str(d[0]), who])
		if plan.is_empty():
			continue   # nothing for it to land on: it waits for a better moment
		used[id] = s.turn
		u.status["oc_turn"] = used
		var first: Unit = plan[0][1][0]
		var ev := {"type": "gear", "unit": u.id, "item": id, "oc": oc, "verb": plan[0][0]}
		if first != u:
			ev["target"] = first.id
		s.emit(ev)
		for p in plan:
			for o in p[1]:
				if s.phase != Types.Phase.ENDED and u.is_alive():
					_do(s, u, str(p[0]), o, ctx)


static func _ability_fits(want: String, id: String) -> bool:
	return want == id or (want == "signature" and Signatures.is_signature(id))


static func _holds(s: GameState, u: Unit, cond: String, ctx: Dictionary) -> bool:
	var t: Unit = ctx.get("t")
	var found: Dictionary = ctx.get("found", {})
	match cond:
		"":
			return true
		"found_marked":
			return found.get("marked", false)
		"found_burning":
			return found.get("burning", false)
		"found_suppressed":
			return found.get("suppressed", false)
		"marked":
			return GearFx.is_marked(s, t)
		"burning":
			return GearFx.is_burning(s, t)
		"suppressed":
			return GearFx.is_suppressed(s, t)
		"status":
			return GearFx.status_count(s, t) > 0
		"close":
			return GearFx._dist(u.pos, t.pos) <= GearFx.CLOSE
		"exposed":
			return Infection.tier(u.infection) >= Infection.Tier.EXPOSED
		"still":
			return int(u.status.get("gear_moved_turn", -1)) != s.turn
		"moved":
			return int(u.status.get("gear_moved_turn", -1)) == s.turn
		"long":
			return int(u.status.get("gear_move_len", 0)) >= LONG_MOVE
		"repeat":
			var rec: Dictionary = u.status.get("tight", {})
			return int(rec.get("turn", -1)) == s.turn and int(rec.get("target", -1)) == t.id and rec.get("again", false)
	return false


# ---------------------------------------------------------------- effects

## Who `verb` would change, [] when it would do nothing.
static func _targets(s: GameState, u: Unit, verb: String, who: String, ctx: Dictionary) -> Array[Unit]:
	var out: Array[Unit] = []
	if who == "self":
		if _helps(s, u, verb):
			out.append(u)
		return out
	var t: Unit = ctx.get("t")
	match who:
		"t":
			if t != null:
				out.append(t)
		"near", "near2":
			if t != null:
				out = GearLinks._foes_near(s, u, t.pos, 2 if who == "near2" else 1, t)
		"around", "around2":
			out = GearLinks._foes_near(s, u, u.pos, 2 if who == "around2" else 1)
		"adjacent":
			out = GearLinks._foes_near(s, u, u.pos, 1).slice(0, 1)
		"nearest", "nearest2":
			out = GearLinks._nearest_visible(s, u, 2 if who == "nearest2" else 1, 99)
		"marked":
			out = GearLinks._nearest_visible(s, u, 99, 99).filter(func(o): return GearFx.is_marked(s, o)).slice(0, 1)
		"all_marked":
			out = GearLinks._nearest_visible(s, u, 99, 99).filter(func(o): return o != t and GearFx.is_marked(s, o))
		"burning":
			out = GearLinks._nearest_visible(s, u, 99, 99).filter(func(o): return GearFx.is_burning(s, o)).slice(0, 1)
		"units":
			for o in ctx.get("units", []):
				if o != null:
					out.append(o)
	return out.filter(func(o: Unit) -> bool: return u.is_enemy_of(o) and _lands(s, u, verb, o, ctx))


## False when `verb` would change nothing for the soldier (a full magazine, no cooldown to cut...).
static func _helps(s: GameState, u: Unit, verb: String) -> bool:
	match verb:
		"round", "reload":
			return Ammo.tracked(u) and Ammo.rounds(u) < Ammo.mag_size(u)
		"action":
			return s.phase == Types.Phase.TEAM
		"sig":
			return u.cooldowns.keys().any(func(id): return Signatures.is_signature(id) and int(u.cooldowns[id]) > 0)
		"cleanse":
			return u.infection > 0
		"shield":
			return not u.status.get("k_medshield", false)
		"overwatch":
			return Ammo.can_fire(u) and not ClassAbilities.melee_drawn(u) and not Combat.is_overwatching(s, u)
		"plate":
			return int(u.status.get("plate_hits", 0)) > 0
	return false


static func _lands(s: GameState, u: Unit, verb: String, o: Unit, ctx: Dictionary) -> bool:
	if verb == "fire":
		return true   # where they fell
	if not o.is_alive():
		return false
	match verb:
		"mark":
			return not GearFx.is_marked(s, o)
		"burn":
			return not GearFx.is_burning(s, o)
		"suppress":
			return not GearFx.is_suppressed(s, o)
		"shot":
			if ClassAbilities.melee_drawn(u):
				return s.grid.melee_reach(u.pos, o.pos)
			return Ammo.can_fire(u) and Combat.can_see(s, u.pos, o.pos)
		"root", "shove":
			return not EnemyAbilities.immovable(o)
		"spread":
			var found: Dictionary = ctx.get("found", {})
			var t: Unit = ctx.t
			return found.get("marked", false) or found.get("burning", false) or found.get("suppressed", false) or GearFx.status_count(s, t) > 0
	return true


static func _do(s: GameState, u: Unit, verb: String, o: Unit, ctx: Dictionary) -> void:
	if o != u and not o.is_alive() and verb != "fire":
		return
	match verb:
		"mark":
			GearFx._mark(s, o, GearFx.MARK_PHASES, u)
			s.emit({"type": "gear", "unit": u.id, "item": "mark", "target": o.id})
		"burn":
			GearFx.ignite(s, u, o, GearFx.BURN_TURNS)
		"suppress":
			GearFx._suppress(s, u, o)
		"stun":
			stun(s, u, o)
		"root":
			o.status["rooted"] = Combat.phase_index(s) + 2
		"shove":
			EnemyAbilities.knockback(s, o, Vector2i(signi(o.pos.x - u.pos.x), signi(o.pos.y - u.pos.y)), 1)
		"damage":
			Rules.deal_damage(s, o, DAMAGE, u)
		"spread":
			var t: Unit = ctx.t
			var found: Dictionary = ctx.get("found", {})
			if found.get("marked", false) or GearFx.is_marked(s, t):
				GearFx._mark(s, o, GearFx.MARK_PHASES, u)
				s.emit({"type": "gear", "unit": u.id, "item": "mark", "target": o.id})
			if found.get("burning", false) or GearFx.is_burning(s, t):
				GearFx.ignite(s, u, o, GearFx.BURN_TURNS)
			if found.get("suppressed", false) or GearFx.is_suppressed(s, t):
				GearFx._suppress(s, u, o)
		"shot":
			if ClassAbilities.melee_drawn(u):
				ClassAbilities.strike(s, u, o, "riposte")
			else:
				Combat.fire(s, u, o, s.phase == Types.Phase.ENEMY)
		"fire":
			var cells: Array[Vector2i] = []
			for dx in range(-1, 2):
				for dy in range(-1, 2):
					var c := o.pos + Vector2i(dx, dy)
					var there := s.unit_at(c)
					if s.grid.in_bounds(c) and (there == null or u.is_enemy_of(there)):
						cells.append(c)
			GearFx.set_fire(s, u, cells, 1)
		"round":
			Ammo.give(u)
		"reload":
			Ammo.free_reload(s, u, "overclock")
		"action":
			u.actions_left += 1
		"sig":
			for id in u.cooldowns.keys():
				if Signatures.is_signature(id):
					u.cooldowns[id] = maxi(0, int(u.cooldowns[id]) - 1)
		"cleanse":
			Kit._cleanse(s, u, CLEANSE)
		"shield":
			u.status["k_medshield"] = true
		"overwatch":
			u.overwatch = true
			u.status["ow_until"] = Combat.phase_index(s) + (1 if s.phase == Types.Phase.ENEMY else 2)
			s.emit({"type": "overwatch", "unit": u.id})
		"plate":
			u.status["plate_hits"] = 0


## `t` loses its next turn, or what's left of this one. Bosses and nests are only Suppressed.
static func stun(s: GameState, u: Unit, t: Unit) -> void:
	if EnemyAbilities.immovable(t):
		GearFx._suppress(s, u, t)
		return
	t.status["k_skip_turn"] = true
	t.actions_left = 0
	t.overwatch = false
	s.emit({"type": "stunned", "unit": t.id, "by": u.id})

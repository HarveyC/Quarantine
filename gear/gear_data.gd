class_name GearData
extends RefCounted
## Item, Keystone, consumable and tag tables for the equipment system ("Equipment and builds"
## in the design doc). Tuning lives here. Ids are snake_case; tags are the 8 capitalised names.
##
## Item fields: name, tag, slot, rarity, desc (Mk I), desc_mk2, and optional `stats` /
## `stats_mk2` (flat stat changes applied when a soldier spawns, see GearRun.apply_to_unit).
## Rule effects are keyed by item id in GearFx.

## Soldier slots. Items declare a slot TYPE (`slot_of`); "utility" fits either utility slot.
const SLOTS: Array[String] = ["head", "body", "offhand", "melee", "gun", "weapon", "ammo", "utility", "utility2", "keystone"]
const SLOT_NAMES := {"head": "Head", "body": "Body", "offhand": "Offhand", "melee": "Melee", "gun": "Gun", "weapon": "Weapon mod", "ammo": "Ammo",
	"utility": "Utility", "utility2": "Utility", "keystone": "Keystone"}
const POCKETS := 2
const STASH_SIZE := 4

const RARITIES: Array[String] = ["common", "uncommon", "rare", "keystone"]
const RARITY_NAMES := {"common": "Common", "uncommon": "Uncommon", "rare": "Rare", "keystone": "Keystone"}
const RARITY_COLORS := {
	"common": Color("#a8aa98"), "uncommon": Color("#8fc46a"), "rare": Color("#c08cff"), "keystone": Color("#f2c14e"),
}
const PRICES := {"common": 35, "uncommon": 55, "rare": 90}
const UPGRADE_PRICES := {"common": 30, "uncommon": 30, "rare": 50}

const TAGS: Array[String] = ["Burn", "Mark", "Suppress", "Overwatch", "Close", "Strain", "Purge", "Guard"]
const TAG_INFO := {
	"Burn": {"color": Color("#ff7a45"), "about": "Fire tiles and Burning enemies"},
	"Mark": {"color": Color("#ff5c86"), "about": "Marked enemies"},
	"Suppress": {"color": Color("#b9a7ff"), "about": "Pinning enemies down"},
	"Overwatch": {"color": Color("#6fc3ff"), "about": "Reaction fire in the enemy phase"},
	"Close": {"color": Color("#e0a050"), "about": "Fighting within 3 tiles"},
	"Strain": {"color": Color("#3fe0c5"), "about": "Powers fed by Infection"},
	"Purge": {"color": Color("#e9e4d4"), "about": "Removing or moving Infection"},
	"Guard": {"color": Color("#a9c46c"), "about": "Protecting adjacent allies"},
}

## What an item does in a build. Every item has one role, the things it reads ("takes") and the things it
## makes, from LINKS; tests/test_item_roles.gd holds the table to it.
##   source: makes a status.  relay: turns one status into another, or spreads it.
##   payoff: cashes a status in (does nothing without one).  bend: rewrites a core rule.
const ROLES: Array[String] = ["source", "relay", "payoff", "bend"]
const ROLE_NAMES := {"source": "Source", "relay": "Relay", "payoff": "Payoff", "bend": "Bend"}
const LINKS: Array[String] = ["Mark", "Burn", "Suppress", "Infection", "Purge", "Overwatch", "Reload", "Shot", "Kill", "Hurt", "Signature"]

const ITEMS := {
	# Burn
	"incendiary_rounds": {"name": "Incendiary rounds", "tag": "Burn", "slot": "ammo", "rarity": "uncommon", "role": "source", "takes": [], "makes": ["Burn"],
		"desc": "Hits set the target Burning",
		"desc_mk2": "Hits set the target Burning for 1 extra turn"},
	"ember_loader": {"name": "Ember loader", "tag": "Burn", "slot": "weapon", "rarity": "uncommon", "role": "source", "takes": ["Reload"], "makes": ["Burn"],
		"desc": "Reloading sets the nearest enemy within 4 tiles Burning",
		"desc_mk2": "Reloading sets every enemy within 3 tiles Burning"},
	"ember_plating": {"name": "Ember plating", "tag": "Burn", "slot": "body", "rarity": "uncommon", "role": "source", "takes": ["Hurt"], "makes": ["Burn"],
		"desc": "An enemy that damages you starts Burning",
		"desc_mk2": "An enemy that damages you starts Burning for 1 extra turn"},
	"rig_incinerate": {"name": "Incinerator rig", "tag": "Burn", "slot": "utility", "rarity": "common", "role": "source", "takes": [], "makes": ["Burn"],
		"desc": "Grants the Incinerate ability",
		"desc_mk2": "Grants the Incinerate ability with 1 turn less cooldown"},
	"pilot_light": {"name": "Wick", "tag": "Burn", "slot": "weapon", "rarity": "common", "role": "relay", "takes": ["Burn"], "makes": ["Burn"],
		"desc": "Hitting a Burning enemy sets 2 tiles of fire behind it",
		"desc_mk2": "Hitting a Burning enemy sets 4 tiles of fire behind it"},
	"phosphor_rounds": {"name": "Phosphor rounds", "tag": "Burn", "slot": "ammo", "rarity": "rare", "role": "relay", "takes": ["Burn"], "makes": ["Burn"],
		"desc": "An enemy you kill while it's Burning sets every adjacent enemy Burning",
		"desc_mk2": "An enemy you kill while it's Burning sets every enemy within 2 tiles Burning"},
	"cinder_lens": {"name": "Cinder lens", "tag": "Burn", "slot": "weapon", "rarity": "rare", "role": "relay", "takes": ["Burn"], "makes": ["Mark"],
		"desc": "Enemies you set Burning are also Marked while they burn",
		"desc_mk2": "Enemies you set Burning are also Marked, and the Mark outlasts the fire"},
	"flame_coat": {"name": "Flame-retardant coat", "tag": "Burn", "slot": "body", "rarity": "common", "role": "payoff", "takes": ["Burn"], "makes": [],
		"desc": "Fire can't hurt you, and Burning enemies deal half damage to you",
		"desc_mk2": "Fire can't hurt you, and Burning enemies deal a third of their damage to you"},
	"sig_flashover": {"name": "Flashover igniter", "tag": "Burn", "slot": "utility", "rarity": "rare", "role": "payoff", "takes": ["Burn"], "makes": [],
		"desc": "Grants the Flashover ability",
		"desc_mk2": "Grants the Flashover ability with 1 turn less cooldown"},
	# Mark
	"laser_sight": {"name": "Painter", "tag": "Mark", "slot": "weapon", "rarity": "common", "role": "source", "takes": [], "makes": ["Mark"],
		"desc": "Your first shot each turn Marks the target and ignores its cover",
		"desc_mk2": "Your first shot each turn Marks the target for 3 turns and ignores its cover"},
	"flare_launcher": {"name": "Flare launcher", "tag": "Mark", "slot": "utility", "rarity": "uncommon", "role": "source", "takes": [], "makes": ["Mark"],
		"desc": "Cooldown 3: Mark every enemy in a radius-1 area",
		"desc_mk2": "Cooldown 2: Mark every enemy in a radius-1 area"},
	"signal_drum": {"name": "Signal drum", "tag": "Mark", "slot": "ammo", "rarity": "uncommon", "role": "source", "takes": ["Reload"], "makes": ["Mark"],
		"desc": "Reloading Marks the nearest enemy you can see",
		"desc_mk2": "Reloading Marks the two nearest enemies you can see"},
	"targeting_optic": {"name": "Targeting optic", "tag": "Mark", "slot": "head", "rarity": "rare", "role": "source", "takes": [], "makes": ["Mark"],
		"desc": "Each hit also Marks a second enemy within 3 tiles of the target.",
		"desc_mk2": "Each hit also Marks two more enemies within 3 tiles of the target."},
	"chain_link": {"name": "Chain-link rounds", "tag": "Mark", "slot": "ammo", "rarity": "rare", "role": "relay", "takes": ["Mark"], "makes": ["Mark"],
		"desc": "Marking an enemy also Marks every enemy next to it",
		"desc_mk2": "Marking an enemy also Marks every enemy within 2 tiles of it"},
	"spotter_scope": {"name": "Dead reckoning", "tag": "Mark", "slot": "weapon", "rarity": "uncommon", "role": "relay", "takes": ["Mark"], "makes": ["Mark"],
		"desc": "Your shots at a Marked enemy cannot miss, and Mark the nearest other enemy within 3 tiles",
		"desc_mk2": "Your shots at a Marked enemy cannot miss, and Mark the nearest other enemy within 3 tiles for 2 turns"},
	"echo_array": {"name": "Echo array", "tag": "Mark", "slot": "weapon", "rarity": "rare", "role": "payoff", "takes": ["Mark"], "makes": [],
		"desc": "A hit on a Marked enemy deals 1 damage to every other Marked enemy you can see",
		"desc_mk2": "A hit on a Marked enemy deals 2 damage to every other Marked enemy you can see"},
	"headhunter": {"name": "Headhunter", "tag": "Mark", "slot": "head", "rarity": "uncommon", "role": "payoff", "takes": ["Mark"], "makes": [],
		"desc": "Your first hit each turn on a Marked enemy lands twice and uses up the Mark",
		"desc_mk2": "Your first hit each turn on a Marked enemy lands twice and keeps the Mark"},
	"bounty_ledger": {"name": "Bounty ledger", "tag": "Mark", "slot": "head", "rarity": "rare", "role": "bend", "takes": ["Mark", "Burn", "Suppress"], "makes": ["Signature"],
		"desc": "Once a turn, a kill on a Marked, Burning or Suppressed enemy cuts your signature ability's cooldown by 1",
		"desc_mk2": "Once a turn, a kill on a Marked, Burning or Suppressed enemy cuts your signature ability's cooldown by 2"},
	# Suppress
	"shock_rounds": {"name": "Shock rounds", "tag": "Suppress", "slot": "ammo", "rarity": "uncommon", "role": "source", "takes": [], "makes": ["Suppress"],
		"desc": "Hits Suppress the target",
		"desc_mk2": "Hits Suppress the target, with a further -15 aim"},
	"rig_suppress": {"name": "Suppression rig", "tag": "Suppress", "slot": "utility", "rarity": "common", "role": "source", "takes": [], "makes": ["Suppress"],
		"desc": "Grants the Suppress ability",
		"desc_mk2": "Grants the Suppress ability with 1 turn less cooldown"},
	"pin_tag_rounds": {"name": "Pin-tag rounds", "tag": "Suppress", "slot": "ammo", "rarity": "rare", "role": "relay", "takes": ["Mark"], "makes": ["Suppress"],
		"desc": "Hits on a Marked enemy Suppress it",
		"desc_mk2": "Hits on a Marked enemy Suppress it, with a further -10 aim"},
	"cascade_rounds": {"name": "Cascade rounds", "tag": "Suppress", "slot": "ammo", "rarity": "rare", "role": "relay", "takes": ["Suppress"], "makes": ["Suppress"],
		"desc": "Suppressing an enemy also Suppresses every enemy next to it",
		"desc_mk2": "Suppressing an enemy also Suppresses every enemy within 2 tiles of it"},
	"pressure_nozzle": {"name": "Pressure nozzle", "tag": "Suppress", "slot": "weapon", "rarity": "rare", "role": "relay", "takes": ["Suppress"], "makes": ["Burn"],
		"desc": "Suppressing an enemy also sets it Burning",
		"desc_mk2": "Suppressing an enemy also sets it Burning for 2 turns"},
	"hollow_points": {"name": "Pin shot", "tag": "Suppress", "slot": "ammo", "rarity": "uncommon", "role": "payoff", "takes": ["Suppress"], "makes": [],
		"desc": "Hitting a Suppressed enemy uses up the Suppress and stuns it",
		"desc_mk2": "Hitting a Suppressed enemy stuns it and leaves it Suppressed"},
	"double_tap": {"name": "Double tap", "tag": "Suppress", "slot": "weapon", "rarity": "rare", "role": "bend", "takes": [], "makes": ["Shot"],
		"desc": "Once a turn, your shot fires twice at the target. The second is at -20 aim",
		"desc_mk2": "Once a turn, your shot fires twice at the target. The second is at full aim"},
	"breach_and_clear": {"name": "Breach and clear", "tag": "Suppress", "slot": "ammo", "rarity": "uncommon", "role": "payoff", "takes": ["Suppress"], "makes": [],
		"desc": "Your shots at a Suppressed enemy ignore its cover, and your first hit each turn on one lands twice",
		"desc_mk2": "Your shots at a Suppressed enemy ignore its cover, and your hits on one within 3 tiles land twice"},
	# Overwatch
	"extended_mag": {"name": "Drum swap", "tag": "Overwatch", "slot": "weapon", "rarity": "common", "role": "payoff", "takes": ["Suppress", "Reload"], "makes": ["Shot"],
		"desc": "A Reload also fires one free shot at a Suppressed enemy you can see",
		"desc_mk2": "A Reload also fires two free shots at Suppressed enemies you can see"},
	"bipod": {"name": "Dug in", "tag": "Overwatch", "slot": "weapon", "rarity": "common", "role": "payoff", "takes": ["Overwatch"], "makes": ["Shot"],
		"desc": "An enemy that ends its move in the open takes your Overwatch shot twice",
		"desc_mk2": "An enemy that ends its move in half cover or the open takes your Overwatch shot twice"},
	"expanding_rounds": {"name": "Wounding rounds", "tag": "Overwatch", "slot": "ammo", "rarity": "uncommon", "role": "payoff", "takes": ["Overwatch"], "makes": [],
		"desc": "Overwatch hits leave a wound that deals the same damage again when your next turn starts",
		"desc_mk2": "Overwatch hits leave a wound that deals the same damage again when your next turn starts, and roots the target"},
	"hair_trigger": {"name": "Hair-trigger harness", "tag": "Overwatch", "slot": "body", "rarity": "rare", "role": "payoff", "takes": ["Mark", "Overwatch"], "makes": ["Shot"],
		"desc": "While on overwatch, you fire at any enemy in sight that becomes Marked",
		"desc_mk2": "While on overwatch, you fire at any enemy in sight that becomes Marked, and the shot keeps your overwatch"},
	"patient_eye": {"name": "Patient eye", "tag": "Overwatch", "slot": "weapon", "rarity": "uncommon", "role": "relay", "takes": ["Overwatch"], "makes": ["Mark"],
		"desc": "Your overwatch hits Mark the target",
		"desc_mk2": "Your overwatch hits Mark the target and Mark the enemies next to it"},
	"ready_stance": {"name": "Ready stance", "tag": "Overwatch", "slot": "ammo", "rarity": "uncommon", "role": "bend", "takes": ["Reload"], "makes": ["Overwatch"],
		"desc": "Reloading puts you on overwatch",
		"desc_mk2": "Reloading puts you on overwatch with +10 aim on its next shot"},
	"steady_hands": {"name": "Steady hands", "tag": "Overwatch", "slot": "body", "rarity": "uncommon", "role": "bend", "takes": [], "makes": ["Shot"],
		"desc": "If you haven't moved this turn, your first shot doesn't end your turn",
		"desc_mk2": "If you've moved 2 tiles or fewer this turn, your first shot doesn't end your turn"},
	"match_rounds": {"name": "Tight group", "tag": "Overwatch", "slot": "ammo", "rarity": "common", "role": "payoff", "takes": ["Shot"], "makes": [],
		"desc": "Each further hit on the same target in a turn repeats your first hit's damage",
		"desc_mk2": "Each further hit on the same target in a turn repeats your first hit's damage, Overwatch shots included"},
	"sentry_turret": {"name": "Sentry turret", "tag": "Overwatch", "slot": "utility", "rarity": "rare", "role": "source", "takes": [], "makes": ["Mark"],
		"desc": "Once per fight: deploy a sentry turret within 3 tiles that fires each turn for 3 turns. Its hits Mark the target",
		"desc_mk2": "Once per fight: deploy a sentry turret within 3 tiles that fires each turn for 4 turns. Its hits Mark the target"},
	"sig_lockdown": {"name": "Lockdown rig", "tag": "Overwatch", "slot": "utility", "rarity": "rare", "role": "source", "takes": ["Reload"], "makes": ["Overwatch", "Suppress"],
		"desc": "Grants the Lockdown ability",
		"desc_mk2": "Grants the Lockdown ability with 1 turn less cooldown"},
	# Close
	"flash_fry": {"name": "Flash-fry grips", "tag": "Close", "slot": "offhand", "rarity": "rare", "role": "source", "takes": ["Kill"], "makes": ["Burn"],
		"desc": "A kill within 3 tiles sets every enemy next to the victim Burning",
		"desc_mk2": "A kill within 3 tiles sets every enemy within 2 tiles of the victim Burning"},
	"speed_loader": {"name": "Speed loader", "tag": "Close", "slot": "weapon", "rarity": "uncommon", "role": "bend", "takes": [], "makes": ["Reload"],
		"desc": "The first Reload each turn costs no action",
		"desc_mk2": "The first Reload each turn costs no action, and shots that turn get +10 aim"},
	"light_harness": {"name": "Slipstream", "tag": "Close", "slot": "body", "rarity": "common", "role": "bend", "takes": [], "makes": ["Shot"],
		"desc": "After a move of 4 or more tiles, your next shot doesn't end your turn",
		"desc_mk2": "After a move of 3 or more tiles, your next shot doesn't end your turn"},
	"kill_chain": {"name": "Kill chain", "tag": "Close", "slot": "head", "rarity": "rare", "role": "bend", "takes": ["Kill"], "makes": ["Shot"],
		"desc": "The first kill you make each turn gives back its action, so your turn goes on",
		"desc_mk2": "Every kill you make gives back its action, so your turn goes on"},
	"slug_rounds": {"name": "Knock rounds", "tag": "Close", "slot": "ammo", "rarity": "common", "role": "source", "takes": [], "makes": ["Suppress"],
		"desc": "Hits within 3 tiles shove the target a tile and Suppress it. Into a wall or unit, both take 2 damage and it is stunned",
		"desc_mk2": "Hits within 3 tiles shove the target a tile and Suppress it. Into a wall or unit, both take 3 damage and it is stunned"},
	"choke": {"name": "Choke", "tag": "Close", "slot": "weapon", "rarity": "uncommon", "role": "relay", "takes": ["Mark", "Burn", "Suppress"], "makes": ["Mark", "Burn", "Suppress"],
		"desc": "Shots within 3 tiles also hit an enemy next to the target for half damage, and pass on the target's Mark, Burning and Suppress",
		"desc_mk2": "Shots within 3 tiles also hit an enemy next to the target for full damage, and pass on the target's Mark, Burning and Suppress"},
	"exo_frame": {"name": "Exo frame", "tag": "Close", "slot": "body", "rarity": "rare", "role": "source", "takes": [], "makes": ["Suppress"],
		"desc": "A third pocket. A move that ends next to an enemy slams it back a tile and Suppresses it",
		"desc_mk2": "A third pocket. A move that ends next to an enemy slams it back a tile, Suppresses it and deals 2 damage"},
	"reaper_blade": {"name": "Reaper blade", "tag": "Close", "slot": "melee", "rarity": "uncommon", "role": "payoff", "takes": ["Infection"], "makes": [],
		"desc": "Lunge replaces your gun attack",
		"desc_mk2": "Lunge replaces your gun attack, reaches 2 tiles further and cuts for 2 more"},
	"rig_breach": {"name": "Breaching rig", "tag": "Close", "slot": "utility", "rarity": "common", "role": "source", "takes": [], "makes": ["Suppress"],
		"desc": "Grants the Breach ability, and its blast Suppresses",
		"desc_mk2": "Grants the Breach ability with 1 turn less cooldown, and its blast Suppresses"},
	"sig_bring_down": {"name": "Demolition rig", "tag": "Close", "slot": "utility", "rarity": "rare", "role": "source", "takes": [], "makes": ["Suppress"],
		"desc": "Grants the Bring Down ability, and the rubble Suppresses",
		"desc_mk2": "Grants the Bring Down ability with 1 turn less cooldown, and the rubble Suppresses"},
	"sig_death_sweep": {"name": "Sweep blade", "tag": "Close", "slot": "utility", "rarity": "rare", "role": "bend", "takes": ["Kill"], "makes": ["Shot"],
		"desc": "Grants the Death Sweep ability",
		"desc_mk2": "Grants the Death Sweep ability with 1 turn less cooldown"},
	# Strain
	"spore_rounds": {"name": "Spore-laced rounds", "tag": "Strain", "slot": "ammo", "rarity": "uncommon", "role": "payoff", "takes": ["Infection"], "makes": ["Infection"],
		"desc": "+1 damage per awake mutation; each shot adds 2 Infection to you",
		"desc_mk2": "+1 damage per awake mutation, +1 more; each shot adds 2 Infection to you"},
	"adrenal_pump": {"name": "Adrenal pump", "tag": "Strain", "slot": "utility", "rarity": "uncommon", "role": "source", "takes": [], "makes": ["Infection"],
		"desc": "Once per fight, free: +15 Infection to yourself, to reach a tier fast",
		"desc_mk2": "Twice per fight, free: +15 Infection to yourself, to reach a tier fast"},
	"leech_rounds": {"name": "Leech rounds", "tag": "Strain", "slot": "ammo", "rarity": "rare", "role": "relay", "takes": ["Infection"], "makes": ["Mark"],
		"desc": "While Exposed or higher, hits Mark the target for a turn and add 2 Infection to you",
		"desc_mk2": "While Exposed or higher, hits Mark the target for a turn and add 1 Infection to you"},
	"volatile_spores": {"name": "Volatile spores", "tag": "Strain", "slot": "ammo", "rarity": "rare", "role": "payoff", "takes": ["Burn", "Infection"], "makes": [],
		"desc": "While Exposed or higher, a hit on a Burning enemy bursts it: 2 damage to enemies next to it",
		"desc_mk2": "While Exposed or higher, a hit on a Burning enemy bursts it: 3 damage to enemies next to it"},
	"rig_siphon": {"name": "Siphon rig", "tag": "Strain", "slot": "utility", "rarity": "common", "role": "source", "takes": [], "makes": ["Infection"],
		"desc": "Grants the Siphon ability",
		"desc_mk2": "Grants the Siphon ability with 1 turn less cooldown"},
	"sig_vent": {"name": "Vent valve", "tag": "Strain", "slot": "utility", "rarity": "rare", "role": "payoff", "takes": ["Infection"], "makes": ["Purge"],
		"desc": "Grants the Vent ability",
		"desc_mk2": "Grants the Vent ability with 1 turn less cooldown"},
	# Purge
	"hazard_liner": {"name": "Hazard liner", "tag": "Purge", "slot": "body", "rarity": "uncommon", "role": "bend", "takes": ["Hurt"], "makes": [],
		"desc": "The first Infection each round from an enemy or spores is blocked",
		"desc_mk2": "The first two times each round you would gain Infection from an enemy or spores are blocked"},
	"purifier_rounds": {"name": "Purifier rounds", "tag": "Purge", "slot": "ammo", "rarity": "uncommon", "role": "source", "takes": [], "makes": ["Purge"],
		"desc": "Each hit on an infected enemy removes 3 Infection from you",
		"desc_mk2": "Each hit on an infected enemy removes 5 Infection from you"},
	"serum_lance": {"name": "Serum lance", "tag": "Purge", "slot": "weapon", "rarity": "rare", "role": "relay", "takes": ["Purge"], "makes": ["Mark"],
		"desc": "When you remove Infection from anyone, yourself included, enemies next to them are Marked and take 2 damage, once a turn",
		"desc_mk2": "When you remove Infection from anyone, yourself included, enemies within 2 tiles of them are Marked and take 3 damage, once a turn"},
	"rig_stim": {"name": "Stim rig", "tag": "Purge", "slot": "utility", "rarity": "common", "role": "source", "takes": [], "makes": ["Purge"],
		"desc": "Grants the Stim ability",
		"desc_mk2": "Grants the Stim ability with 1 turn less cooldown"},
	"sig_quarantine_field": {"name": "Field projector", "tag": "Purge", "slot": "utility", "rarity": "rare", "role": "source", "takes": [], "makes": ["Purge"],
		"desc": "Grants the Quarantine Field ability",
		"desc_mk2": "Grants the Quarantine Field ability with 1 turn less cooldown"},
	# Guard
	"plated_rig": {"name": "Bulwark rig", "tag": "Guard", "slot": "body", "rarity": "uncommon", "role": "payoff", "takes": ["Suppress"], "makes": [],
		"desc": "Suppressed enemies deal half damage to you",
		"desc_mk2": "Suppressed enemies deal a third of their damage to you"},
	"kevlar_vest": {"name": "Trauma plate", "tag": "Guard", "slot": "body", "rarity": "common", "role": "payoff", "takes": ["Reload"], "makes": [],
		"desc": "The first hit each fight is cut to 1 damage. The plate cracks until you Reload",
		"desc_mk2": "The first two hits each fight are cut to 1 damage. A Reload re-seats the plate"},
	"riot_shield": {"name": "Riot shield", "tag": "Guard", "slot": "offhand", "rarity": "rare", "role": "source", "takes": ["Hurt"], "makes": ["Suppress"],
		"desc": "You always count as in half cover, and adjacent allies share your cover. The first adjacent enemy to hit you each turn is Suppressed",
		"desc_mk2": "You always count as in half cover, and adjacent allies share your cover. The first adjacent enemy to hit you each turn is Suppressed and stunned"},
	"ballistic_plate": {"name": "Spall liner", "tag": "Guard", "slot": "body", "rarity": "common", "role": "payoff", "takes": ["Hurt"], "makes": [],
		"desc": "A hit on you throws half its damage back at every adjacent enemy",
		"desc_mk2": "A hit on you throws its full damage back at every adjacent enemy"},
	"plated_ribs": {"name": "Plated ribs", "tag": "Guard", "slot": "body", "rarity": "rare", "role": "payoff", "takes": ["Hurt"], "makes": [],
		"desc": "A single hit can take at most 3 HP; the excess vents at the attacker. Infection from spores and Spitters is halved.",
		"desc_mk2": "A single hit can take at most 2 HP; the excess vents at the attacker. Infection from spores and Spitters is halved."},
	"retaliation_plate": {"name": "Retaliation plate", "tag": "Guard", "slot": "offhand", "rarity": "rare", "role": "source", "takes": ["Hurt"], "makes": ["Mark"],
		"desc": "An enemy that damages you is Marked",
		"desc_mk2": "An enemy that damages you is Marked and Suppressed"},
	"trench_maul": {"name": "Trench maul", "tag": "Guard", "slot": "melee", "rarity": "uncommon", "role": "source", "takes": [], "makes": ["Suppress"],
		"desc": "Shield Bash replaces your gun attack, and Suppresses what it hits",
		"desc_mk2": "Shield Bash replaces your gun attack, Suppresses what it hits and has no cooldown"},
	"deployable_cover": {"name": "Deployable cover", "tag": "Guard", "slot": "utility", "rarity": "uncommon", "role": "source", "takes": [], "makes": ["Overwatch"],
		"desc": "Once per fight: place a full-cover barricade next to you and go on overwatch",
		"desc_mk2": "Twice per fight: place a full-cover barricade next to you and go on overwatch"},
}

## Keystones: one rare item per soldier (the Keystone slot), each rewriting a rule for the rest of the run. Never sold,
## no Mk II. From the Act 2 boss, and now and then in place of a Rare from Act 2 on.
const KEYSTONES := {
	"ks_warrant": {"name": "Warrant", "tag": "Mark", "slot": "keystone", "takes": ["Mark", "Kill"], "makes": ["Mark", "Shot"],
		"desc": "Your Marks never run out. When a Marked enemy dies its Mark jumps to the nearest enemy you can see, and once a turn your kill on one gives an action back"},
	"ks_wildfire": {"name": "Wildfire", "tag": "Burn", "slot": "keystone", "takes": ["Burn"], "makes": ["Burn"],
		"desc": "Each turn your fire spreads from every Burning enemy to the enemies next to it, and it ignores armour"},
	"ks_field_of_fire": {"name": "Field of Fire", "tag": "Overwatch", "slot": "keystone", "takes": ["Overwatch"], "makes": ["Shot"],
		"desc": "Your overwatch fires at every enemy that moves in sight, not only the first"},
	"ks_aegis": {"name": "Aegis", "tag": "Guard", "slot": "keystone", "takes": ["Hurt"], "makes": [],
		"desc": "One hit can't kill you from above 1 HP, and the damage it would have done goes back to the attacker. Once per enemy phase you take a hit meant for an ally next to you"},
	"ks_crossfire": {"name": "Crossfire", "tag": "Suppress", "slot": "keystone", "takes": ["Suppress"], "makes": ["Shot"],
		"desc": "An enemy you Suppressed draws a free shot from you when it moves. If it stays put, the shot comes at the end of the enemy turn"},
	"ks_open_order": {"name": "Open order", "tag": "Suppress", "slot": "keystone", "takes": [], "makes": ["Shot", "Signature"],
		"desc": "Once a turn, using Suppress or your signature ability costs no action"},
	"ks_last_round": {"name": "Last round", "tag": "Close", "slot": "keystone", "takes": ["Reload"], "makes": ["Shot"],
		"desc": "The last round in your magazine never misses and lands twice"},
	"ks_early_bloom": {"name": "Early bloom", "tag": "Strain", "slot": "keystone", "takes": ["Infection"], "makes": [],
		"desc": "Your mutations wake one tier early"},
	"ks_catharsis": {"name": "Catharsis", "tag": "Purge", "slot": "keystone", "takes": ["Purge"], "makes": [],
		"desc": "Infection you remove from anyone, yourself included, bursts out at the nearest enemy: 1 damage for every 3"},
	"ks_perfect_storm": {"name": "Perfect storm", "tag": "Mark", "slot": "keystone", "takes": ["Mark", "Burn", "Suppress"], "makes": [],
		"desc": "Your hits land twice on an enemy that is two or more of Marked, Burning and Suppressed"},
}

## Pocket consumables, used up. Charges stack per pocket.
const CONSUMABLES := {
	"medkit": {"name": "Medkit", "price": 12, "desc": "Heal 4 HP and clear Burning, Suppressed and stun. At full HP it gives a one-hit shield instead."},
	"triage_dose": {"name": "Triage dose", "price": 18, "desc": "Fuel for the Medic's Stim: each Stim uses up one dose. Stim heals 3 and removes 15 Infection."},
	"flashbang": {"name": "Flashbang", "price": 15, "desc": "Stuns enemies in radius 1: they lose their next turn"},
	"smoke_grenade": {"name": "Smoke grenade", "price": 15, "desc": "A 3x3 smoke cloud for 2 turns: +20 defense inside, and you can't be spotted in it. Puts out fire and ends Burning"},
	"recon_drone": {"name": "Recon drone", "price": 15, "desc": "Reveals a 6-tile radius for the fight and Marks every enemy in it."},
	"suppressant_shot": {"name": "Suppressant shot", "price": 20, "desc": "-15 Infection, and blocks the next 3 Infection you would gain."},
	"frag_grenade": {"name": "Frag grenade", "price": 20, "desc": "7 damage in radius 1. Strips half cover, cracks walls and roofs, brings down scaffolds"},
	"demo_charge": {"name": "Demo charge", "price": 20, "desc": "Place on a tile or wall next to you: blows a doorway through a wall, 9 damage around it"},
	"antiviral_dose": {"name": "Antiviral dose", "price": 28, "desc": "-35 Infection from an ally within reach. The Infection removed bursts as spores, hurting enemies near them."},
	"breather_mask": {"name": "Breather mask", "price": 25, "desc": "You and allies within 2 tiles gain no Infection for 2 turns"},
	"stim": {"name": "Stim", "price": 25, "desc": "+1 action this turn, +5 Infection"},
	"containment_foam": {"name": "Containment foam", "price": 30, "desc": "Restrains a Lapsed or Turned soldier within 4 tiles for 2 turns without killing them"},
}
const CONSUMABLE_CHARGES := 2  # a consumable reward card gives 2 charges
## Every soldier starts a run (or joins as a recruit) with one charge of a class consumable.
## A class not listed here gets a random one from STARTER_FALLBACK.
const STARTER_CONSUMABLES := {
	"trooper": "frag_grenade", "medic": "triage_dose",
	"breacher": "demo_charge", "hazmat": "suppressant_shot", "vector": "stim",
}
const STARTER_FALLBACK: Array[String] = ["medkit", "flashbang", "smoke_grenade"]
const STARTER_CHARGES := 1
## A class whose starting consumable is its own ability fuel starts with more than one charge.
const STARTER_CHARGES_BY_CLASS := {"medic": 3}

## Squad-wide passives voted on after each act boss (stored in run.modifiers.doctrines).
const DOCTRINES := {
	"buddy_system": {"name": "Buddy system", "desc": "+10 aim while next to a teammate"},
	"field_rations": {"name": "Field rations", "desc": "Heal 50% after fights instead of 35%"},
	"quartermaster": {"name": "Quartermaster", "desc": "Depot prices -15%"},
	"hazard_pay": {"name": "Hazard pay", "desc": "+10 Supplies per fight"},
	"spore_filters": {"name": "Spore filters", "desc": "-25% Infection from spore zones"},
	"steady_nerves": {"name": "Steady nerves", "desc": "Talking down a Lapse costs no action"},
	# Doctrine pack (Field Data unlock, see MetaUnlocks); effects live in RunRules.
	"scavengers": {"name": "Scavengers", "desc": "+15 Supplies at the start of each act"},
	"supply_drop": {"name": "Supply drop", "desc": "+25 Supplies at the start of each act"},
	"triage_drills": {"name": "Triage drills", "desc": "Heal 2 more HP after every fight"},
	"serum_cache": {"name": "Serum cache", "desc": "+1 Serum sample per soldier after each boss"},
}

## What a soldier of each class starts a run carrying: the active that used to be the class's own.
const CLASS_KIT := {
	"trooper": ["rig_suppress"], "medic": ["rig_stim"], "breacher": ["rig_breach"],
	"hazmat": ["rig_incinerate"], "vector": ["rig_siphon"], "reaper": ["reaper_blade"],
}

## Natural tag lanes per class (starting kit and the "on build" card before a soldier has tags).
const CLASS_MAKES := {"trooper": ["Suppress"], "medic": ["Purge"], "vector": ["Infection"]}   # what a class trait makes, before any gear
const CLASS_LANES := {
	"trooper": ["Guard", "Suppress"], "medic": ["Purge", "Guard"],
	"breacher": ["Close", "Suppress"], "hazmat": ["Burn", "Purge"], "vector": ["Strain", "Purge"],
	"reaper": ["Close", "Strain"],
}


static func exists(id: String) -> bool:
	return ITEMS.has(id) or KEYSTONES.has(id) or Weapons.is_item(id)


## Item or Keystone entry, with `rarity` and `tags` filled in for both kinds.
static func get_item(id: String) -> Dictionary:
	if ITEMS.has(id):
		var d: Dictionary = ITEMS[id].duplicate()
		d["tags"] = [d.tag]
		d["id"] = id
		return d
	if KEYSTONES.has(id):
		var p: Dictionary = KEYSTONES[id].duplicate()
		p["rarity"] = "keystone"
		p["tags"] = [p.tag]
		p["desc_mk2"] = p.desc
		p["id"] = id
		return p
	if Weapons.is_item(id):
		return Weapons.item_def(id)
	return {}


static func item_name(id: String) -> String:
	if CONSUMABLES.has(id):
		return CONSUMABLES[id].name
	return get_item(id).get("name", id)


static func tags_of(id: String) -> Array:
	return get_item(id).get("tags", [])


static func slot_of(id: String) -> String:
	return get_item(id).get("slot", "")


## The soldier slots an item of this slot type can sit in, in fill order.
static func slots_for(type: String) -> Array[String]:
	var out: Array[String] = []
	if type == "utility":
		out.append_array(["utility", "utility2"])
	else:
		out.append(type)
	return out


## The ability a signature rig or melee weapon grants, or "".
static func signature_of(id: String) -> String:
	if id.begins_with("sig_") or id.begins_with("rig_"):
		return id.substr(4)
	return {"reaper_blade": "lunge", "trench_maul": "bash"}.get(id, "")


static func rarity_of(id: String) -> String:
	return get_item(id).get("rarity", "")


## Effect text for a given mark (1 or 2).
static func desc(id: String, mk: int = 1) -> String:
	if CONSUMABLES.has(id):
		return CONSUMABLES[id].desc
	var d := get_item(id)
	return d.get("desc_mk2" if mk >= 2 else "desc", "")


## Flat stat changes this item gives at the given mark: {aim, mobility, max_hp, defense, armor}.
static func stats(id: String, mk: int = 1) -> Dictionary:
	var d := get_item(id)
	if mk >= 2 and d.has("stats_mk2"):
		return d.stats_mk2
	return d.get("stats", {})


## Depot price; Keystones are never sold (-1).
static func price(id: String) -> int:
	if CONSUMABLES.has(id):
		return CONSUMABLES[id].price
	return PRICES.get(rarity_of(id), -1)


## Armorer Mk II price; -1 if it can't be upgraded (Keystones start at Mk II).
static func upgrade_price(id: String) -> int:
	return UPGRADE_PRICES.get(rarity_of(id), -1)


static func items_with(tag: String = "", rarity: String = "", slot: String = "") -> Array[String]:
	var out: Array[String] = []
	for id in ITEMS:
		var d: Dictionary = ITEMS[id]
		if (tag == "" or d.tag == tag) and (rarity == "" or d.rarity == rarity) and (slot == "" or d.slot == slot):
			out.append(id)
	return out


static func role_of(id: String) -> String:
	return ITEMS.get(id, {}).get("role", "")


## True when something `a` makes is something `b` takes.
static func feeds(a: String, b: String) -> bool:
	var makes: Array = get_item(a).get("makes", [])
	return a != b and makes.any(func(l): return (get_item(b).get("takes", []) as Array).has(l))


static func is_keystone(id: String) -> bool:
	return KEYSTONES.has(id)


static func tag_color(tag: String) -> Color:
	return TAG_INFO.get(tag, {}).get("color", Color.WHITE)

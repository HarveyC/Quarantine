extends SceneTree
## Poses units on a real mission map under the game's own lighting and camera, to judge models and
## movement as the player sees them:
##   godot -s tools/shot_models.gd -- out=DIR shots=name[,name...]
##   godot --fixed-fps 24 -s tools/shot_models.gd -- out=DIR film=name      (numbered JPEG frames, from=N to=N for a part)
## Needs a real renderer (xvfb-run ... --rendering-driver opengl3). Add a shot to SHOTS to look at
## something else. A cast entry is [kind, x, z, yaw, act, seconds, options]; act is one of the names
## in _act; a strip repeats one unit at even steps through its act.

const MAIN := preload("res://scenes/main.tscn")
const Board := preload("res://view/board.gd")
const UnitView := preload("res://view/unit_view.gd")
const EnemyBeats := preload("res://view/enemy_beats.gd")

## name -> {dist, cast | strip: [kind, act, from, to, frames, yaw, gap, options], eye, at (close camera)}
const SHOTS := {
	"tactical": {"dist": 13.0, "cast": [["trooper", -2.0, 0.0, 135, "idle", 1.0], ["trooper", -1.0, 1.6, 135, "aim", 1.0, {"player": 1}], ["medic", -2.6, 2.4, 120, "idle", 1.7, {"player": 2}], ["breacher", -3.0, -1.4, 120, "run", 0.4, {"player": 3}],
		["runner", 2.0, -1.0, -45, "run", 0.3], ["runner", 1.4, 1.2, -60, "idle", 1.0], ["runner", 0.2, 0.2, -70, "melee", 0.3]]},
	"close": {"eye": Vector3(0, 1.7, 5.2), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -1.7, 0.0, 25, "idle", 0.4], ["trooper", -0.2, 0.0, -30, "aim", 1.0, {"player": 1}], ["runner", 1.5, 0.0, -30, "idle", 0.9]]},
	"squad": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.7, 0.0, 20, "idle", 0.4], ["medic", -1.6, 0.0, 10, "idle", 1.4, {"player": 1}], ["breacher", -0.5, 0.0, 0, "aim", 1.0, {"player": 2}],
		["hazmat", 0.6, 0.0, -10, "idle", 0.2, {"player": 3}], ["vector", 1.7, 0.0, -10, "aim", 1.0], ["reaper", 2.8, 0.0, -20, "idle", 1.0, {"player": 1}]]},
	"squad_back": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.7, 0.0, 200, "idle", 0.4], ["medic", -1.6, 0.0, 190, "idle", 1.4, {"player": 1}], ["breacher", -0.5, 0.0, 180, "idle", 1.0, {"player": 2}],
		["hazmat", 0.6, 0.0, 170, "idle", 0.2, {"player": 3}], ["vector", 1.7, 0.0, 170, "idle", 1.0], ["reaper", 2.8, 0.0, 150, "idle", 1.0, {"player": 1}]]},
	"worn": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.7, 0.0, 30, "idle", 0.4, {"gear": {"body": "plated_rig", "utility": "flare_launcher"}, "pockets": ["frag_grenade", "medkit"]}], ["medic", -1.6, 0.0, 150, "idle", 1.4, {"player": 1, "gear": {"body": "light_harness", "utility": "sentry_turret"}}], ["breacher", -0.5, 0.0, 20, "idle", 1.0, {"player": 2, "gear": {"body": "flame_coat", "head": "headhunter", "utility": "rig_breach"}, "pockets": ["demo_charge", "flashbang"]}],
		["hazmat", 0.6, 0.0, 5, "idle", 0.2, {"player": 3, "gear": {"body": "hazard_liner", "utility": "rig_incinerate"}, "pockets": ["containment_foam", "stim"]}], ["vector", 1.7, 0.0, 10, "aim", 1.0, {"gear": {"body": "exo_frame", "head": "targeting_optic", "utility": "rig_siphon"}, "pockets": ["recon_drone", "smoke_grenade", "breather_mask"]}], ["reaper", 2.8, 0.0, -20, "idle", 1.0, {"player": 1, "gear": {"body": "retaliation_plate", "offhand": "riot_shield"}, "pockets": ["triage_dose", "antiviral_dose"]}]]},
	"worn_back": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.7, 0.0, 200, "idle", 0.4, {"gear": {"melee": "reaper_blade", "body": "ballistic_plate"}}], ["medic", -1.6, 0.0, 190, "idle", 1.4, {"player": 1, "gear": {"utility": "sentry_turret"}}], ["breacher", -0.5, 0.0, 170, "idle", 1.0, {"player": 2, "gear": {"melee": "trench_maul"}}],
		["hazmat", 0.6, 0.0, 190, "idle", 0.2, {"player": 3, "gear": {"utility": "deployable_cover"}}], ["vector", 1.7, 0.0, 160, "idle", 1.0, {"gear": {"utility": "sig_quarantine_field"}}], ["reaper", 2.8, 0.0, 170, "idle", 1.0, {"player": 1, "gear": {"utility": "rig_suppress"}}]]},
	"pockets": {"eye": Vector3(0, 1.5, 3.6), "at": Vector3(0, 1.2, 0), "cast": [["trooper", -1.25, 0.0, 15, "idle", 0.4, {"pockets": ["frag_grenade", "medkit"]}], ["breacher", -0.4, 0.0, 10, "idle", 1.0, {"player": 2, "pockets": ["demo_charge", "flashbang"]}], ["vector", 0.4, 0.0, 0, "idle", 1.0, {"gear": {"body": "exo_frame"}, "pockets": ["recon_drone", "smoke_grenade", "breather_mask"]}], ["reaper", 1.2, 0.0, -10, "idle", 1.0, {"player": 1, "gear": {"body": "kevlar_vest"}, "pockets": ["triage_dose", "antiviral_dose"]}]]},
	"worn_act": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.7, 0.0, 60, "run", 0.5, {"gear": {"body": "plated_rig", "utility": "rig_incinerate", "melee": "reaper_blade"}, "pockets": ["frag_grenade", "medkit"], "grafts": ["servo_arm", "hydraulic_legs"]}], ["medic", -1.5, 0.0, 40, "crouch", 0.6, {"player": 1, "gear": {"body": "flame_coat", "utility": "sig_flashover", "offhand": "riot_shield"}, "pockets": ["medkit", "stim"]}], ["breacher", -0.4, 0.0, 60, "aim", 1.0, {"player": 2, "gear": {"body": "ballistic_plate", "utility": "sig_bring_down"}, "pockets": ["flashbang", "demo_charge"]}],
		["hazmat", 0.7, 0.0, 50, "run", 0.3, {"player": 3, "gear": {"body": "plated_ribs", "utility": "rig_stim"}, "grafts": ["bloom_limb", "runner_legs"]}], ["vector", 1.9, 0.0, 30, "throw", 0.5, {"gear": {"body": "ember_plating", "utility": "adrenal_pump"}, "pockets": ["smoke_grenade"]}], ["reaper", 3.0, 0.0, 40, "melee", 0.36, {"player": 1, "gear": {"body": "plated_rig", "utility": "rig_stim"}, "pockets": ["flashbang", "stim"]}]]},
	"lost": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.7, 0.0, 30, "idle", 1.0, {"turned": true}], ["medic", -1.6, 0.0, 20, "run", 0.5, {"player": 1, "turned": true}], ["breacher", -0.4, 0.0, 40, "melee", 0.3, {"player": 2, "turned": true}],
		["hazmat", 0.7, 0.0, 40, "melee", 0.42, {"player": 3, "turned": true}], ["vector", 1.8, 0.0, -10, "cast", 0.7, {"turned": true}], ["reaper", 2.9, 0.0, -20, "idle", 1.0, {"player": 1, "turned": true}]]},
	"change": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.75, 0.0, 35, "change", 0.12], ["trooper", -1.65, 0.0, 35, "change", 0.35], ["trooper", -0.55, 0.0, 35, "change", 0.62], ["trooper", 0.55, 0.0, 35, "change", 0.9], ["trooper", 1.65, 0.0, 35, "change", 1.2], ["trooper", 2.75, 0.0, 35, "change", 1.6]]},
	"mutated": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.7, 0.0, 25, "idle", 0.4, {"infection": 95, "mutations": ["barbed_hide", "second_heart", "patient_zero"]}], ["medic", -1.6, 0.0, 15, "idle", 1.4, {"player": 1, "infection": 95, "mutations": ["adrenal_surge", "chitin_plates", "bloom"]}], ["breacher", -0.5, 0.0, 20, "idle", 1.0, {"player": 2, "infection": 95, "mutations": ["spore_sense", "leech_bite", "rampage"], "grafts": ["runner_legs"]}],
		["hazmat", 0.6, 0.0, 5, "idle", 0.2, {"player": 3, "infection": 95, "mutations": ["bone_magazine", "kindled_spores", "flies"]}], ["vector", 1.7, 0.0, 10, "aim", 1.0, {"infection": 95, "mutations": ["hollow_bones", "acid_spit", "regenerator"], "grafts": ["servo_arm", "hydraulic_legs"]}], ["reaper", 2.8, 0.0, -20, "idle", 1.0, {"player": 1, "infection": 95, "mutations": ["hollow_voice"], "grafts": ["bloom_limb"]}]]},
	"squad_act": {"eye": Vector3(0, 1.8, 6.8), "at": Vector3(0, 0.95, 0), "cast": [["medic", -2.9, 0.0, 60, "run", 0.5, {"player": 1}], ["breacher", -1.6, 0.0, 60, "aim", 1.0, {"player": 2}], ["reaper", -0.3, 0.0, 60, "aim", 1.0], ["reaper", 1.0, 0.0, 70, "melee", 0.36, {"player": 3}], ["civilian", 2.3, 0.0, -20, "crouch", 0.6], ["civilian", 3.2, 0.0, -30, "idle", 0.6]]},
	"squad_tactical": {"dist": 12.0, "cast": [["trooper", -2.6, 0.0, 120, "idle", 1.0], ["medic", -1.4, 0.0, 120, "idle", 1.0], ["breacher", -0.2, 0.0, 120, "idle", 1.0], ["hazmat", -2.0, 2.0, 120, "idle", 1.0, {"player": 1}], ["vector", -0.8, 2.0, 120, "idle", 1.0, {"player": 1}], ["reaper", 0.4, 2.0, 120, "idle", 1.0, {"player": 1}], ["civilian", 1.6, 0.6, 100, "idle", 1.0]]},
	"guns": {"eye": Vector3(0, 1.9, 6.4), "at": Vector3(0, 1.1, 0), "cast": [["trooper", -3.0, 0.0, 70, "aim", 1.0], ["trooper", -1.8, 0.0, 70, "aim", 1.0, {"gun": "dmr"}], ["trooper", -0.6, 0.0, 70, "aim", 1.0, {"gun": "pdw"}],
		["trooper", 0.6, 0.0, 70, "aim", 1.0, {"gun": "shotgun"}], ["trooper", 1.8, 0.0, 70, "aim", 1.0, {"gun": "lmg"}], ["trooper", 3.0, 0.0, 70, "aim", 1.0, {"gun": "sidearm"}]]},
	"holds": {"eye": Vector3(0, 1.7, 5.0), "at": Vector3(0, 1.15, 0), "cast": [["trooper", -1.9, 0.0, -20, "idle", 0.4], ["trooper", -0.8, 0.0, -65, "aim", 1.0], ["trooper", 0.3, 0.0, 40, "aim", 1.0, {"gun": "shotgun"}], ["trooper", 1.4, 0.0, -30, "aim", 1.0, {"gun": "sidearm"}], ["trooper", 2.2, 0.0, -40, "idle", 0.4, {"gun": "sidearm"}]]},
	"breaker_close": {"eye": Vector3(0, 2.2, 8.0), "at": Vector3(0, 1.6, 0), "cast": [["breaker", -1.6, 0.0, 30, "idle", 0.4], ["breaker", 2.0, 0.0, 205, "idle", 0.4], ["trooper", 0.2, 1.6, 0, "idle", 0.4]]},
	"breaker_tactical": {"dist": 13.0, "cast": [["breaker", 0.5, -1.0, -20, "run", 0.4], ["trooper", -2.0, 2.0, 140, "aim", 1.0], ["trooper", 1.0, 3.2, 180, "idle", 1.0, {"player": 1}], ["runner", 3.0, 0.4, -45, "run", 0.3]]},
	"breaker_attack": {"fov": 56, "eye": Vector3(0, 2.6, 9.0), "at": Vector3(0, 1.5, 0), "strip": ["breaker", "melee", 0.02, 0.72, 5, 60, 3.4]},
	"breaker_run": {"fov": 56, "eye": Vector3(0, 2.6, 9.0), "at": Vector3(0, 1.5, 0), "strip": ["breaker", "run", 0.8, 1.44, 5, 75, 3.2]},
	"breaker_death": {"fov": 56, "eye": Vector3(0, 2.6, 9.0), "at": Vector3(0, 1.3, 0), "strip": ["breaker", "death", 0.3, 2.6, 5, 30, 3.4]},
	"trooper_melee": {"eye": Vector3(0, 2.0, 7.6), "at": Vector3(0, 0.95, 0), "strip": ["trooper", "melee", 0.05, 0.8, 6, 60, 1.35]},
	"trooper_reload": {"eye": Vector3(0, 2.0, 7.6), "at": Vector3(0, 0.95, 0), "strip": ["trooper", "reload", 0.05, 0.95, 6, 20, 1.35]},
	"trooper_throw": {"eye": Vector3(0, 2.0, 7.6), "at": Vector3(0, 0.95, 0), "strip": ["trooper", "throw", 0.05, 0.7, 6, 60, 1.35]},
	"trooper_death": {"eye": Vector3(0, 2.4, 9.0), "at": Vector3(0, 0.7, 0), "strip": ["trooper", "death", 0.05, 1.3, 6, 60, 1.6]},
	"run_strip": {"eye": Vector3(0, 2.4, 8.6), "at": Vector3(0, 0.9, 0), "strip": ["trooper", "run", 0.6, 1.1, 7, 80, 1.35]},
	"infected": {"eye": Vector3(0, 2.0, 7.4), "at": Vector3(0, 0.95, 0), "cast": [["spitter", -3.3, 0.0, 20, "idle", 0.4], ["leaper", -1.8, 0.4, 25, "idle", 1.0], ["shrieker", -0.4, 0.0, 0, "idle", 1.0], ["brute", 1.4, -0.4, -10, "idle", 0.6], ["bloater", 3.4, 0.0, -20, "idle", 1.0]]},
	"infected2": {"eye": Vector3(0, 2.0, 8.6), "at": Vector3(0, 0.95, 0), "cast": [["lurker", -4.0, 0.6, 30, "idle", 0.4], ["hooker", -2.4, -0.2, 25, "idle", 1.0], ["stalker", -0.8, -0.4, 10, "idle", 1.0], ["broodling", 0.2, 1.2, 0, "idle", 0.6], ["weaver", 1.0, -0.5, -10, "cast", 0.7], ["burrower", 3.4, 0.2, -35, "idle", 1.0]]},
	"infected3": {"eye": Vector3(0, 2.0, 7.4), "at": Vector3(0, 0.95, 0), "cast": [["sapper", -3.0, 0.3, 25, "idle", 1.5], ["hush", -1.2, 0.0, 15, "cast", 0.6], ["carapace", 0.7, -0.2, -5, "idle", 1.0], ["drifter", 3.0, -0.4, -20, "idle", 1.0]]},
	"looters": {"eye": Vector3(0, 1.9, 7.6), "at": Vector3(0, 0.95, 0), "cast": [["cutter", -3.6, 0.3, 25, "idle", 0.6], ["torchman", -2.2, -0.1, 18, "idle", 1.0], ["fence", -0.8, 0.2, 8, "idle", 1.0], ["packrat", 0.7, -0.1, -5, "idle", 1.0], ["rigger", 2.2, 0.2, -18, "idle", 1.0], ["lookout", 3.6, 0.0, -25, "idle", 1.0]]},
	"security": {"eye": Vector3(0, 1.9, 7.6), "at": Vector3(0, 0.95, 0), "cast": [["shieldman", -3.7, 0.3, 25, "idle", 1.0], ["sergeant", -2.3, -0.2, 18, "idle", 1.0], ["grenadier", -1.0, 0.2, 8, "idle", 1.0], ["field_medic", 0.3, -0.1, -5, "idle", 1.0], ["overwatcher", 1.6, 0.2, -18, "idle", 1.0], ["emplacement", 3.3, 0.0, -30, "idle", 1.0]]},
	"contractors": {"eye": Vector3(0, 1.9, 7.0), "at": Vector3(0, 1.0, 0), "cast": [["netter", -3.3, 0.2, 25, "idle", 1.0], ["handler", -1.0, -0.1, 12, "idle", 0.6], ["sterilizer", 1.0, 0.2, -12, "idle", 1.0], ["collector", 3.0, 0.0, -25, "idle", 1.0]]},
	"machines": {"fov": 40, "eye": Vector3(0, 2.3, 9.4), "at": Vector3(0, 1.1, 0), "cast": [["hound", -4.4, 1.0, 40, "idle", 1.0], ["loader", -3.0, -0.4, 25, "idle", 1.0], ["tender", -1.2, 0.8, 15, "idle", 1.2], ["relay", 0.1, -1.4, 10, "idle", 0.5], ["arc_welder", 1.3, 0.7, -10, "idle", 1.2], ["carrier", 3.5, -0.4, -25, "cast", 0.6]]},
	"bosses": {"fov": 36, "eye": Vector3(0, 2.1, 8.4), "at": Vector3(0, 1.35, 0), "cast": [["broker", -2.7, 0.2, 25, "idle", 1.0], ["colonel_hale", 0.0, 0.3, 5, "idle", 1.0], ["director", 2.5, 0.2, -20, "idle", 1.0]]},
	"bosses2": {"fov": 42, "eye": Vector3(0, 2.4, 9.4), "at": Vector3(0, 1.5, 0), "cast": [["lantern_echoes", -3.7, 0.4, 25, "idle", 1.0], ["choir_prophet", -0.9, -0.2, 8, "idle", 1.0], ["brood_mother", 3.0, -0.6, -30, "idle", 1.0]]},
	"engine": {"fov": 42, "eye": Vector3(0.6, 3.6, 12.0), "at": Vector3(0.4, 1.9, 0), "cast": [["bore_engine", 0.0, -0.4, 28, "idle", 1.0], ["coolant_valve", -3.9, 1.2, 25, "idle", 1.0], ["trooper", 3.7, 1.6, -30, "aim", 1.0]]},
	"source": {"fov": 44, "eye": Vector3(0.4, 3.6, 14.6), "at": Vector3(0.0, 2.9, 0), "cast": [["the_source", 0.0, -0.8, 4, "idle", 1.0], ["source_root", -5.0, 0.8, 30, "idle", 1.0], ["trooper", 3.6, 3.4, 200, "aim", 1.0]]},
	"nests": {"fov": 34, "eye": Vector3(0, 2.7, 7.4), "at": Vector3(0, 0.45, 0), "cast": [["hive_node", -1.9, -0.2, 20, "idle", 1.0], ["egg_sac", 0.4, 0.7, 10, "idle", 1.0], ["spore_nest", 1.9, 0.2, -10, "idle", 1.0], ["runner", 3.4, -0.8, -30, "idle", 1.0]]},
	"choir": {"eye": Vector3(0, 1.9, 7.0), "at": Vector3(0, 1.1, 0), "cast": [["acolyte", -3.0, 0.3, 25, "idle", 1.0], ["acolyte", -1.4, 0.6, 5, "cast", 0.5], ["cantor", 0.2, -0.3, 0, "idle", 1.0], ["hush", 2.0, 0.0, -18, "idle", 1.0], ["acolyte", 3.3, 0.5, -30, "idle", 0.4]]},
	"turned": {"eye": Vector3(0, 1.7, 5.0), "at": Vector3(0, 1.0, 0), "cast": [["fallen", -1.9, 0.0, 25, "idle", 1.0], ["fallen", -0.6, 0.0, 30, "aim", 1.0], ["sharpshooter", 0.7, 0.0, -20, "idle", 1.0], ["sharpshooter", 2.0, 0.0, -150, "idle", 1.0]]},
	"looters_tactical": {"dist": 13.0, "cast": [["cutter", 2.6, -1.4, -50, "melee", 0.3], ["torchman", 1.0, 1.4, -60, "throw", 0.5], ["fence", 3.6, 0.4, -60, "run", 0.2], ["packrat", 0.6, -0.6, -60, "melee", 0.4], ["rigger", 2.4, 2.4, -60, "cast", 0.6], ["lookout", 4.2, -1.6, -60, "aim", 1.0], ["fallen", -0.6, 2.4, -60, "aim", 1.0], ["sharpshooter", 1.8, 4.0, -60, "aim", 1.0], ["trooper", -2.8, 0.0, 120, "aim", 1.0]]},
	"infected2_tactical": {"dist": 14.0, "cast": [["lurker", 2.6, -1.4, -50, "run", 0.1], ["burrower", 1.0, 1.4, -60, "melee", 0.3], ["hooker", 3.6, 0.4, -60, "cast", 0.5], ["stalker", 0.6, -0.6, -60, "melee", 0.3], ["weaver", 3.0, 2.4, -60, "run", 0.3], ["broodling", -0.4, 0.8, -60, "run", 0.2], ["sapper", -0.6, 2.6, -60, "run", 0.3], ["hush", 4.4, -1.4, -60, "cast", 0.6], ["carapace", 0.0, -2.2, -60, "melee", 0.3], ["drifter", 1.6, 3.6, -60, "idle", 0.6], ["trooper", -3.2, 0.0, 120, "aim", 1.0]]},
	"drifter": {"eye": Vector3(0, 2.2, 8.0), "at": Vector3(0, 1.2, 0), "cast": [["drifter", -3.0, 0.0, 30, "idle", 0.4], ["drifter", -1.1, 0.0, 30, "melee", 0.35], ["drifter", 0.9, 0.0, 30, "death", 0.35], ["drifter", 3.0, 0.0, 30, "death", 1.5]]},
	"infected_tactical": {"dist": 13.0, "cast": [["spitter", 2.6, -1.4, -50, "melee", 0.1], ["leaper", 1.0, 1.4, -60, "run", 0.3], ["shrieker", 3.6, 0.4, -60, "cast", 0.5], ["brute", 0.6, -0.6, -60, "melee", 0.3], ["bloater", 2.4, 2.4, -60, "run", 0.3], ["trooper", -2.2, 0.0, 120, "aim", 1.0], ["medic", -2.6, 2.0, 120, "idle", 1.0, {"player": 1}]]},
	"runner_strip": {"eye": Vector3(0, 2.4, 8.6), "at": Vector3(0, 0.7, 0), "strip": ["runner", "run", 0.6, 1.05, 6, 80, 1.7]},
}

## name -> {secs, eye, at, cast: {who: [kind, x, z, yaw]}, cues: [[second, who, act, argument]]}. "go"
## moves the unit to an x at its run speed; "aim" and "lower" raise and drop the gun; "shot" is one round.
const FILMS := {
	"trooper": {"secs": 8.0, "fov": 27, "eye": Vector3(0.4, 1.7, 5.4), "at": Vector3(0.0, 0.92, 0), "cast": {"a": ["trooper", -4.2, 0.0, 90]},
		"cues": [[0.0, "a", "go", -0.2], [0.95, "a", "turn", 50], [1.1, "a", "aim"], [1.7, "a", "shot"], [1.82, "a", "shot"], [1.94, "a", "shot"], [2.4, "a", "lower"], [2.6, "a", "reload"], [4.0, "a", "throw"], [5.3, "a", "melee"], [6.4, "a", "death"]]},
	"runner": {"secs": 5.8, "fov": 29, "eye": Vector3(0.6, 1.6, 5.6), "at": Vector3(0.5, 0.85, 0), "cast": {"r": ["runner", -4.4, 0.0, 90], "a": ["trooper", 1.45, 0.0, -90]},
		"cues": [[0.0, "a", "aim"], [0.1, "r", "go", 0.1], [1.2, "r", "melee"], [1.55, "a", "hit"], [2.5, "a", "melee"], [2.85, "r", "hit"], [3.7, "a", "shot"], [3.75, "r", "blown"]]},
	"breaker": {"secs": 9.0, "fov": 33, "eye": Vector3(1.0, 2.4, 8.6), "at": Vector3(0.6, 1.55, 0), "cast": {"b": ["breaker", -5.6, 0.0, 90], "a": ["trooper", 2.7, 0.3, -90]},
		"cues": [[0.0, "a", "aim"], [0.0, "b", "go", 0.2], [1.4, "b", "aim"], [2.1, "b", "lower"], [2.4, "b", "melee"], [2.92, "a", "blown"], [3.9, "b", "turn", 35], [4.2, "b", "throw"], [5.6, "b", "death"]]},
	"crawlers": {"secs": 4.8, "fov": 30, "eye": Vector3(0.6, 2.4, 7.6), "at": Vector3(0.2, 0.7, 0), "cast": {"l": ["lurker", -5.6, 0.9, 90], "b": ["burrower", -5.8, -1.2, 90], "r": ["broodling", -4.0, 2.2, 90]},
		"cues": [[0.0, "l", "go", -0.4], [0.0, "b", "go", -1.2], [0.1, "r", "go", 1.6], [1.15, "l", "turn", 45], [1.15, "b", "turn", 55], [1.4, "r", "melee"], [1.6, "l", "melee"], [2.0, "b", "melee"], [2.5, "r", "death"], [3.0, "l", "death"], [3.4, "b", "death"]]},
	"tall": {"secs": 4.8, "fov": 30, "eye": Vector3(0.4, 1.9, 7.8), "at": Vector3(0.2, 1.05, 0), "cast": {"h": ["hooker", -5.6, 0.4, 90], "s": ["stalker", -4.2, -0.6, 90], "w": ["weaver", -7.2, -0.2, 90]},
		"cues": [[0.0, "h", "go", 0.1], [0.0, "s", "go", 2.0], [0.0, "w", "go", -2.0], [1.15, "w", "turn", 30], [1.2, "h", "turn", 50], [1.3, "s", "turn", 40], [1.5, "s", "melee"], [1.7, "h", "cast"], [1.6, "w", "cast"], [2.8, "s", "death"], [3.0, "h", "death"], [3.3, "w", "death"]]},
	"gang": {"secs": 5.2, "fov": 33, "eye": Vector3(0.2, 1.9, 7.6), "at": Vector3(0.0, 1.0, 0), "cast": {"c": ["cutter", -4.2, 0.9, 90], "t": ["torchman", -5.4, -0.7, 90], "f": ["fence", -7.2, 0.3, 90]},
		"cues": [[0.0, "c", "go", 1.7], [0.0, "t", "go", 0.1], [0.0, "f", "go", -1.7], [1.15, "f", "turn", 40], [1.15, "t", "turn", 45], [1.4, "c", "melee"], [1.7, "t", "throw"], [1.9, "f", "melee"], [2.8, "c", "hit"], [3.2, "t", "death"], [3.4, "f", "death"], [3.6, "c", "death"]]},
	"gang2": {"secs": 5.2, "fov": 33, "eye": Vector3(0.2, 1.9, 7.6), "at": Vector3(0.0, 1.0, 0), "cast": {"p": ["packrat", -4.2, 0.9, 90], "r": ["rigger", -5.6, -0.7, 90], "l": ["lookout", -7.2, 0.3, 90]},
		"cues": [[0.0, "p", "go", 1.7], [0.0, "r", "go", 0.1], [0.0, "l", "go", -1.7], [1.15, "l", "turn", 40], [1.15, "r", "turn", 45], [1.4, "p", "melee"], [1.5, "r", "cast"], [1.6, "l", "aim"], [2.0, "l", "shot"], [2.12, "l", "shot"], [2.24, "l", "shot"], [2.8, "p", "hit"], [2.6, "l", "lower"], [3.2, "r", "death"], [3.4, "l", "death"], [3.6, "p", "death"]]},
	"security": {"secs": 5.2, "fov": 33, "eye": Vector3(0.2, 1.9, 7.6), "at": Vector3(0.0, 1.0, 0), "cast": {"s": ["shieldman", -4.2, 0.9, 90], "g": ["grenadier", -5.6, -0.7, 90], "r": ["sergeant", -7.2, 0.3, 90]},
		"cues": [[0.0, "s", "go", 1.7], [0.0, "g", "go", 0.1], [0.0, "r", "go", -1.7], [1.15, "r", "turn", 40], [1.15, "g", "turn", 45], [1.4, "s", "melee"], [1.6, "g", "throw"], [1.6, "r", "aim"], [2.1, "r", "shot"], [2.22, "r", "shot"], [2.34, "r", "shot"], [2.7, "r", "lower"], [2.8, "s", "hit"], [3.2, "g", "death"], [3.4, "r", "death"], [3.6, "s", "death"]]},
	"security2": {"secs": 5.2, "fov": 33, "eye": Vector3(0.2, 1.9, 7.6), "at": Vector3(0.0, 1.0, 0), "cast": {"e": ["emplacement", 1.5, -0.4, 40], "m": ["field_medic", -4.4, 0.8, 90], "o": ["overwatcher", -6.0, -0.6, 90]},
		"cues": [[0.0, "m", "go", 0.1], [0.0, "o", "go", -1.7], [0.6, "e", "aim"], [1.0, "e", "melee"], [1.2, "o", "turn", 45], [1.2, "m", "turn", 50], [1.4, "o", "aim"], [1.5, "m", "aim"], [1.9, "o", "shot"], [2.02, "o", "shot"], [2.3, "m", "shot"], [2.5, "e", "hit"], [3.2, "m", "death"], [3.4, "o", "death"], [3.7, "e", "death"]]},
	"contractors": {"secs": 5.4, "fov": 33, "eye": Vector3(0.2, 1.9, 7.8), "at": Vector3(0.0, 1.0, 0), "cast": {"n": ["netter", -4.0, 0.9, 90], "h": ["handler", -7.0, -0.7, 90]},
		"cues": [[0.0, "n", "go", 1.2], [0.0, "h", "go", -1.4], [1.15, "h", "turn", 45], [1.4, "n", "melee"], [1.7, "h", "cast"], [3.0, "n", "hit"], [3.6, "h", "death"], [3.8, "n", "death"]]},
	"contractors2": {"secs": 5.4, "fov": 33, "eye": Vector3(0.2, 1.9, 7.8), "at": Vector3(0.0, 1.0, 0), "cast": {"c": ["collector", -4.0, 0.7, 90], "s": ["sterilizer", -6.6, -0.6, 90]},
		"cues": [[0.0, "c", "go", 1.4], [0.0, "s", "go", -1.2], [1.15, "s", "turn", 40], [1.4, "c", "melee"], [1.5, "s", "aim"], [2.0, "s", "melee"], [2.6, "c", "turn", 50], [2.7, "c", "cast"], [3.6, "s", "lower"], [3.8, "s", "death"], [3.9, "c", "death"]]},
	"machines": {"secs": 6.0, "fov": 33, "eye": Vector3(0.2, 2.0, 7.8), "at": Vector3(0.0, 1.0, 0), "cast": {"h": ["hound", -4.0, 1.2, 90], "t": ["tender", -5.6, -0.9, 90], "w": ["arc_welder", -7.2, 0.2, 90]},
		"cues": [[0.0, "h", "go", 1.8], [0.0, "t", "go", 0.2], [0.0, "w", "go", -1.7], [1.2, "t", "turn", 50], [1.25, "w", "turn", 55], [1.4, "h", "melee"], [1.7, "w", "cast"], [2.3, "t", "cast"], [2.9, "h", "hit"], [3.5, "h", "death"], [3.8, "w", "death"], [4.0, "t", "death"]]},
	"machines2": {"secs": 6.4, "fov": 38, "eye": Vector3(0.2, 2.3, 9.0), "at": Vector3(0.0, 1.2, 0), "cast": {"l": ["loader", -5.0, 0.9, 90], "r": ["relay", -0.4, -1.9, 20], "c": ["carrier", 2.7, -0.6, -25]},
		"cues": [[0.0, "l", "go", -1.2], [0.9, "l", "aim"], [1.5, "l", "lower"], [1.6, "l", "melee"], [2.0, "c", "cast"], [3.0, "l", "hit"], [3.4, "c", "hit"], [3.7, "l", "death"], [3.9, "r", "death"], [4.2, "c", "death"]]},
	"choir": {"secs": 5.4, "fov": 33, "eye": Vector3(0.2, 1.9, 7.8), "at": Vector3(0.0, 1.1, 0), "cast": {"a": ["acolyte", -4.0, 1.0, 90], "b": ["acolyte", -5.4, -0.9, 90], "c": ["cantor", -7.0, -0.1, 90]},
		"cues": [[0.0, "a", "go", 1.9], [0.0, "b", "go", 0.7], [0.0, "c", "go", -1.3], [1.15, "c", "turn", 40], [1.2, "b", "turn", 60], [1.5, "c", "cast"], [2.3, "a", "aim"], [2.6, "b", "hit"], [3.0, "a", "cast"], [3.7, "a", "lower"], [3.7, "a", "death"], [3.9, "b", "death"], [4.0, "c", "death"]]},
	"bosses": {"secs": 6.4, "fov": 34, "eye": Vector3(0.3, 2.2, 8.8), "at": Vector3(0.2, 1.3, 0), "cast": {"b": ["broker", -4.8, 1.0, 90], "h": ["colonel_hale", -6.6, -0.9, 90]},
		"cues": [[0.0, "b", "go", 1.7], [0.0, "h", "go", -1.3], [1.2, "h", "turn", 60], [1.4, "h", "stomp"], [1.5, "b", "aim"], [1.9, "b", "shot"], [2.4, "b", "lower"], [2.5, "h", "melee"], [2.6, "b", "throw"], [3.7, "h", "throw"], [4.1, "b", "death"], [4.9, "h", "death"]]},
	"bosses2": {"secs": 6.0, "fov": 42, "eye": Vector3(0.2, 2.5, 9.6), "at": Vector3(0.0, 1.5, 0), "cast": {"p": ["choir_prophet", 0.2, -1.2, 0], "e": ["lantern_echoes", -6.2, 0.8, 90], "d": ["director", 3.4, 0.4, -40]},
		"cues": [[0.0, "e", "go", -2.6], [0.6, "p", "cast"], [1.1, "e", "aim"], [1.4, "d", "aim"], [1.5, "e", "shot"], [1.62, "e", "shot"], [1.74, "e", "shot"], [2.2, "d", "shot"], [2.6, "p", "aim"], [3.0, "e", "hit"], [3.1, "d", "death"], [3.5, "p", "lower"], [3.6, "p", "death"], [4.2, "e", "death"]]},
	"engine": {"secs": 7.4, "fov": 40, "eye": Vector3(0.6, 4.4, 12.4), "at": Vector3(0.0, 1.8, 0), "cast": {"b": ["bore_engine", 0.0, -0.4, 22], "v": ["coolant_valve", -4.0, 1.4, 25]},
		"cues": [[0.6, "b", "cast"], [1.8, "b", "melee"], [3.2, "v", "death"], [3.5, "b", "aim"], [4.7, "b", "death"]]},
	"source": {"secs": 9.6, "fov": 44, "eye": Vector3(0.4, 4.2, 15.4), "at": Vector3(0.0, 2.8, 0), "cast": {"s": ["the_source", 0.0, -0.8, 4], "r": ["source_root", -5.2, 1.0, 30]},
		"cues": [[1.0, "s", "melee"], [1.0, "r", "melee"], [2.6, "s", "cast"], [4.0, "s", "stomp"], [5.4, "r", "death"], [5.6, "s", "aim"], [6.4, "s", "death"]]},
	"nests": {"secs": 5.0, "fov": 34, "eye": Vector3(0, 2.7, 7.4), "at": Vector3(0, 0.45, 0), "cast": {"h": ["hive_node", -1.9, -0.2, 20], "e": ["egg_sac", 0.6, 0.7, 10], "n": ["spore_nest", 2.3, 0.2, -10]},
		"cues": [[0.5, "h", "cast"], [1.0, "n", "cast"], [2.2, "e", "hit"], [2.6, "e", "death"], [2.9, "n", "death"], [3.0, "h", "death"]]},
	"brood": {"secs": 6.4, "fov": 42, "eye": Vector3(0.4, 2.4, 9.4), "at": Vector3(0.2, 1.2, 0), "cast": {"m": ["brood_mother", -5.4, -0.4, 90]},
		"cues": [[0.0, "m", "go", -1.0], [1.0, "m", "turn", 40], [1.2, "m", "cast"], [2.8, "m", "throw"], [3.7, "m", "melee"], [4.5, "m", "death"]]},
	"lost": {"secs": 7.0, "fov": 32, "eye": Vector3(0.0, 1.8, 7.0), "at": Vector3(0.0, 1.0, 0), "cast": {
		"t": ["trooper", -5.2, 0.9, 90, "idle", 0.0, {"gear": {"body": "plated_rig", "utility": "flare_launcher", "melee": "reaper_blade"}, "pockets": ["frag_grenade", "medkit"]}],
		"b": ["breacher", -6.6, -1.0, 90, "idle", 0.0, {"player": 2, "gear": {"body": "flame_coat", "head": "headhunter", "utility": "rig_breach"}, "pockets": ["demo_charge", "flashbang"]}],
		"m": ["medic", -4.0, -0.3, 90, "idle", 0.0, {"player": 1, "infection": 96, "gear": {"utility": "sentry_turret"}, "mutations": ["adrenal_surge", "chitin_plates"]}]},
		"cues": [[0.0, "t", "go", -0.9], [0.0, "b", "go", -2.0], [0.0, "m", "go", 1.2], [1.25, "t", "aim"], [1.5, "t", "shot"], [1.62, "t", "shot"], [1.74, "t", "shot"], [1.5, "m", "turn", 20], [2.1, "t", "lower"], [2.2, "m", "change"], [2.7, "t", "turn", 120], [2.8, "b", "turn", 80], [4.0, "m", "turn", -60], [4.0, "b", "aim"], [4.2, "m", "go", 0.2], [4.9, "m", "melee"], [5.25, "t", "hit"], [5.6, "b", "shot"], [5.72, "b", "shot"], [5.75, "m", "death"]]},
	"turned": {"secs": 5.0, "fov": 31, "eye": Vector3(0.2, 1.8, 6.6), "at": Vector3(0.0, 1.0, 0), "cast": {"f": ["fallen", -4.4, 0.7, 90], "s": ["sharpshooter", -6.0, -0.5, 90]},
		"cues": [[0.0, "f", "go", 1.0], [0.0, "s", "go", -1.0], [1.1, "f", "aim"], [1.2, "s", "turn", 50], [1.4, "s", "aim"], [1.6, "f", "shot"], [1.72, "f", "shot"], [1.84, "f", "shot"], [2.3, "s", "shot"], [2.7, "f", "melee"], [3.4, "f", "death"], [3.7, "s", "death"]]},
	"crew": {"secs": 5.0, "fov": 33, "eye": Vector3(0.4, 2.1, 8.4), "at": Vector3(0.2, 1.25, 0), "cast": {"p": ["sapper", -4.4, 1.2, 90], "c": ["carapace", -5.0, -0.2, 90], "u": ["hush", -6.6, 0.3, 90], "d": ["drifter", -2.8, -1.4, 90]},
		"cues": [[0.0, "p", "go", 1.2], [0.0, "c", "go", 0.2], [0.0, "u", "go", -1.6], [0.0, "d", "go", 2.6], [1.1, "c", "turn", 40], [1.1, "u", "turn", 25], [1.15, "d", "turn", 10], [1.2, "p", "throw"], [1.5, "u", "cast"], [1.8, "c", "melee"], [1.9, "d", "melee"], [3.0, "p", "death"], [3.2, "d", "death"], [3.3, "u", "death"], [3.5, "c", "death"]]},
}

## How fast the game moves a unit between tiles, metres a second.
const WALK := 5.0

var _opt := {}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		_opt[a.get_slice("=", 0)] = a.substr(a.find("=") + 1)
	root.size = Vector2i(int(_opt.get("w", "1600")), int(_opt.get("h", "900")))
	var v := _mission()
	for i in 4:
		await process_frame
	if _opt.has("film"):
		await _film(v, FILMS[_opt.film])
		quit()
		return
	for nm in String(_opt.get("shots", "tactical")).split(","):
		await _shoot(v, nm, SHOTS[nm])
	quit()


func _mission() -> MissionView:
	var s := MissionView.default_mission(int(_opt.get("seed", "1234")))
	Vision.disable(s)
	var v: MissionView = MAIN.instantiate()
	v.auto_start = false
	root.add_child(v)
	v.start(s, true)
	v.player.flush()
	for u in s.units:
		var uv := v.view_for(u.id)
		if uv != null:
			uv.visible = false
	for n in [v.hud, v.fog, v.intents]:
		if n != null:
			n.set("visible", false)
	return v


## The most open spot on the map: the cell with the most walkable flat ground round it.
func _spot(v: MissionView) -> Vector2i:
	var g: Grid = v.state.grid
	var best := Vector2i.ZERO
	var most := -1
	for y in range(4, g.height - 4):
		for x in range(4, g.width - 4):
			var n := 0
			for dy in range(-3, 4):
				for dx in range(-3, 4):
					var c := Vector2i(x + dx, y + dy)
					if g.is_walkable(c) and g.level(c) == g.level(Vector2i(x, y)):
						n += 1
			if n > most:
				most = n
				best = Vector2i(x, y)
	return best


## Clears the ground round `at` so nothing stands between the cast and a close camera.
func _clear(v: MissionView, at: Vector2i) -> void:
	var g: Grid = v.state.grid
	for dy in range(-7, 8):
		for dx in range(-7, 8):
			var c := at + Vector2i(dx, dy)
			if g.in_bounds(c):
				g.set_tile(c, Types.Tile.FLOOR)
				g.set_level(c, g.level(at))
	v.board.rebuild_tiles()


func _unit(v: MissionView, e: Array, at: Vector3) -> UnitView:
	var o: Dictionary = e[6] if e.size() > 6 else {}
	var u := Unit.new()
	u.kind = e[0]
	u.max_hp = 4
	u.hp = 4
	if e[0] != "civilian":
		u = UnitData.make(e[0], Types.Team.PLAYER if e[0] in ["trooper", "medic", "breacher", "hazmat", "vector", "reaper", "civilian"] else Types.Team.ENEMY)
	if UnitData.ENEMIES.get(u.kind, {}).get("flying", false):
		u.status["flying"] = true
	u.id = 900 + randi() % 90
	u.owner_player = int(o.get("player", 0)) if u.team == Types.Team.PLAYER else -1
	if u.team == Types.Team.PLAYER:
		u.status["weapon"] = str(o.get("gun", Weapons.id_for(u.kind)))
	u.infection = int(o.get("infection", 0))
	if o.has("gear"):   # {slot: item id}
		var worn := {}
		for slot in o.gear:
			worn[slot] = {"id": o.gear[slot]}
		u.status["gear"] = worn
	if o.has("pockets"):
		u.status["pockets"] = o.pockets.map(func(id): return {"id": id, "charges": 1})
	for key in ["mutations", "grafts"]:
		if o.has(key):
			var on := {}
			for id in o[key]:
				on[id] = id
			u.status[key] = on
	var uv := UnitView.new()
	v.add_child(uv)
	uv.build(u)
	EnemyBeats.dress(uv, u)
	uv.set_overlays_visible(false)
	uv.position = at + Vector3(e[1], 0, e[2])
	uv.set_yaw(deg_to_rad(float(e[3])))
	if o.get("turned", false):
		uv.set_turned()
	_act(uv, str(e[4]), float(e[5]))
	return uv


func _act(uv: UnitView, act: String, t: float) -> void:
	var fwd := uv.facing()
	match act:
		"run": uv.set_moving(true)
		"aim":
			uv.set_aim(1.0)
			uv.aim_at(uv.position + fwd * 6.0 + Vector3(0, 1.4, 0))
		"crouch": uv.set_statuses(false, true)
		"brace": uv.set_aim(1.0)
	if act in ["melee", "cast", "leap", "hit", "throw", "reload", "death", "blown", "recoil"]:
		for i in 10:
			uv.tick(1.0 / 30.0)
	match act:
		"change": uv.turn_into()
		"melee": uv.strike(0.5 if uv.kind == "breaker" else 0.35)
		"hit": uv.hit_react(uv.position + fwd * 2.0, 1.0)
		"cast": uv.cast()
		"throw": uv.throw()
		"reload": uv.reload()
		"death": uv.start_death(uv.position + fwd * 2.0)
		"blown": uv.start_death(uv.position + fwd * 2.0, true)
	var left := t
	while left > 0.0:
		uv.tick(minf(left, 1.0 / 60.0))
		left -= 1.0 / 60.0


func _shoot(v: MissionView, nm: String, d: Dictionary) -> void:
	var cell := _spot(v)
	var at := Board.cell_to_world(cell)
	var made: Array[UnitView] = []
	for e in d.get("cast", []):
		made.append(_unit(v, e, at))
	if d.has("strip"):
		var s: Array = d.strip
		for i in s[4]:
			made.append(_unit(v, [s[0], (i - (s[4] - 1) * 0.5) * s[6], 0.0, s[5], s[1], lerpf(s[2], s[3], i / float(s[4] - 1)), s[7] if s.size() > 7 else {}], at))
	v.camera_rig.set_process(true)
	if d.has("eye"):
		_clear(v, cell)
		v.camera_rig.cine(CameraRigScript.look_pose(at + d.eye, at + d.at), CameraRigScript.look_pose(at + d.eye, at + d.at), Vector2(1, 1) * float(d.get("fov", 35)))
		v.camera_rig.cine_progress(1.0)
	else:
		v.camera_rig.end_cinematic()
		v.camera_rig._target_dist = d.dist
		v.camera_rig.focus(at)
		v.camera_rig.snap()
	for i in 6:
		await process_frame
	var path := "%s/%s.png" % [_opt.get("out", "user://"), nm]
	root.get_texture().get_image().save_png(path)
	print("[shot_models] ", path)
	for uv in made:
		uv.queue_free()
	await process_frame


func _film(v: MissionView, d: Dictionary) -> void:
	var cell := _spot(v)
	var at := Board.cell_to_world(cell)
	_clear(v, cell)
	v.camera_rig.set_process(true)
	var pose = CameraRigScript.look_pose(at + d.eye, at + d.at)
	v.camera_rig.cine(pose, pose, Vector2(1, 1) * float(d.get("fov", 38)))
	v.camera_rig.cine_progress(1.0)
	var cast := {}
	var goal := {}
	var change := {}   # who -> seconds since they were lost
	for who in d.cast:
		cast[who] = _unit(v, d.cast[who] if d.cast[who].size() > 4 else d.cast[who] + ["idle", 0.5], at)
	var cues: Array = d.cues.duplicate()
	var dt := 1.0 / 24.0
	var from := int(_opt.get("from", "0"))
	RenderingServer.render_loop_enabled = from == 0
	for f in mini(int(float(d.secs) * 24.0), int(_opt.get("to", "9999"))):
		while not cues.is_empty() and cues[0][0] <= f * dt:
			var c: Array = cues.pop_front()
			var uv: UnitView = cast[c[1]]
			match c[2]:
				"go":
					goal[c[1]] = at.x + c[3]
					uv.set_moving(true)
				"turn": uv.face_towards(uv.position + Vector3(sin(deg_to_rad(c[3])), 0, cos(deg_to_rad(c[3]))) * 4.0)
				"lower": uv.set_aim(0.0)
				"shot": uv.recoil()
				"melee": uv.strike(0.5 if uv.kind == "breaker" else 0.35)
				"throw": uv.throw()
				"stomp": uv.stomp()
				"reload": uv.reload()
				"hit": uv.hit_react(uv.position + uv.facing() * 2.0, 1.0)
				"change":
					uv.turn_into()
					change[c[1]] = 0.0
				_: _act(uv, c[2], 0.0)
		for who in cast:
			var uv: UnitView = cast[who]
			if goal.has(who):
				uv.position.x = move_toward(uv.position.x, goal[who], WALK * dt)
				if is_equal_approx(uv.position.x, goal[who]):
					goal.erase(who)
					uv.set_moving(false)
			if change.get(who, 9.0) < 1.7:
				change[who] += dt
				uv.pulse_infection(clampf((change[who] / 1.7 - 0.3) / 0.45, 0.0, 1.0))
			uv.tick(dt)
		RenderingServer.render_loop_enabled = f >= from - 2
		await process_frame
		if f < from:
			continue
		root.get_texture().get_image().save_jpg("%s/%04d.jpg" % [_opt.get("out", "user://"), f], 0.93)


const CameraRigScript := preload("res://view/camera_rig.gd")

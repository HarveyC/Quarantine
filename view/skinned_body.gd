extends RefCounted
## Drives a skinned character: clips picked from the unit view's animation state, crossfaded, and
## advanced by hand from `tick` so slow motion in a shot cinematic slows them too. Armed bodies on
## the shared skeleton play the soldier clips made for them (assets/characters/sculpt/anims_soldier.glb,
## tools/sculpt/soldier_anims.py); unarmed ones the Universal Animation Library; creatures their own.
##
## The weapon sits on its own "gun" bone under the chest, and the soldier clips move it. After each
## advance it is raised from there to the shoulder as the soldier aims (with pitch and recoil), and
## both arms are bent by two-bone IK so the hands keep the grips the clips were made with.

const LIBS: Array[PackedScene] = [
	preload("res://assets/characters/anims_ual1.glb"),
	preload("res://assets/characters/anims_ual2.glb"),
	preload("res://assets/characters/sculpt/anims_soldier.glb"),
]
## Clips per pose (the importer drops the "_Loop" suffix and sets those clips looping).
const SOLDIER := {
	"idle": "Soldier_Idle", "walk": "Soldier_Run", "aim": "Soldier_Aim", "crouch": "Soldier_Crouch",
	"hit": "Soldier_Hit", "death": "Soldier_Death", "blown": "Soldier_Blown", "melee": "Soldier_Butt",
	"throw": "Soldier_Throw", "call": "Soldier_Call", "reload": "Soldier_Reload",
}
## Bodies with nothing in their hands: civilians and (with MELEE on top) the melee classes.
const UNARMED := {
	"idle": "Civilian_Idle", "walk": "Civilian_Run", "aim": "Civilian_Idle", "crouch": "Civilian_Cower",
	"hit": "Civilian_Hit", "death": "Soldier_Death", "blown": "Soldier_Blown", "melee": "Punch_Cross", "throw": "OverhandThrow",
	"call": "Idle_Rail_Call",
}
const FERAL := {
	"idle": "Zombie_Idle", "walk": "Zombie_Walk_Fwd", "aim": "Zombie_Idle", "crouch": "Crouch_Idle",
	"shoot": "Spell_Simple_Shoot", "hit": "Hit_Chest", "death": "Death01", "blown": "Hit_Knockback",
	"melee": "Zombie_Scratch", "throw": "OverhandThrow", "call": "Consume",
}
## Melee classes (view/melee_kit.gd) hold no rifle: the clips pose the arms, with a
## one-handed pistol stance to shoot, a strike or a shield bash for melee and (the
## Warden) a shield-up guard stance.
const MELEE := {
	"reaper": {"idle": "Reaper_Idle", "walk": "Reaper_Run", "crouch": "Reaper_Idle", "hit": "Reaper_Hit", "aim": "Reaper_Aim", "melee": "Reaper_Cleave", "throw": "Reaper_Throw"},
	"warden": {"aim": "Pistol_Aim_Neutral", "shoot": "Pistol_Shoot", "melee": "Shield_OneShot", "guard": "Idle_Shield"},
}
## Single-pose clips used as base loops (they would otherwise stop after one play).
const LOOPED := ["Soldier_Idle", "Soldier_Run", "Soldier_Aim", "Soldier_Crouch",
	"Reaper_Idle", "Reaper_Run", "Reaper_Aim", "Civilian_Idle", "Civilian_Run", "Civilian_Cower"]
const HELD := ["Pistol_Aim_Neutral", "Pistol_Idle", "Idle_Shield"]
## Warden aiming: where the shield hand is held (character space, riding the chest).
const SHIELD_BRACE := Vector3(-0.02, 1.08, 0.34)
const FADE := 0.18
## Weapon grip in character space (+Z forward, right hand at -X) when aimed: a long gun with its stock
## in the shoulder, a pistol out at arm's length.
const GUN_AIM := Transform3D(Basis.IDENTITY, Vector3(-0.105, 1.372, 0.245))
const PISTOL_AIM := Transform3D(Basis.IDENTITY, Vector3(-0.045, 1.42, 0.41))
## The aimed weapon pitches up or down about the shoulder to meet low and high targets.
const SHOULDER := Vector3(-0.1, 1.45, 0.0)
## How the hands sit on a gun, the same as in tools/sculpt/soldier_anims.py: where each wrist is (the
## right from the grip, the left from the "support" socket, in gun space) and how each hand is turned
## from the T-pose.
const WRIST := {"r": Vector3(-0.022, -0.034, -0.088), "l": Vector3(0.045, -0.046, -0.059)}
static var TURN := _hand_turns()
## Clips in which a hand leaves the gun.
const HAND_OFF := {"Soldier_Throw": "r", "Soldier_Call": "l", "Soldier_Reload": "l"}
## When the blow of a melee clip lands, seconds in (the caller plays it so that meets the hit).
const STRIKE_AT := {"Soldier_Butt": 0.35, "Runner_Attack": 0.36, "TheSource_Attack": 0.46, "BoreEngine_Attack": 0.42, "SourceRoot_Attack": 0.42, "Leaper_Attack": 0.36, "Brute_Attack": 0.42, "Bloater_Attack": 0.32, "Lurker_Attack": 0.36, "Burrower_Attack": 0.42, "Broodling_Attack": 0.26, "BroodMother_Attack": 0.48, "Broker_Attack": 0.44, "ColonelHale_Attack": 0.46, "Hooker_Attack": 0.38, "Stalker_Attack": 0.35, "Sapper_Attack": 0.34,
	"Carapace_Attack": 0.42, "Drifter_Attack": 0.34, "Cutter_Attack": 0.34, "Fence_Attack": 0.34, "Packrat_Attack": 0.44, "Shieldman_Attack": 0.36, "Emplacement_Attack": 0.06, "Netter_Attack": 0.38, "Collector_Attack": 0.36, "Sterilizer_Attack": 0.06, "Hound_Attack": 0.34, "Loader_Attack": 0.46, "Tender_Attack": 0.36, "ArcWelder_Attack": 0.34, "Breaker_Attack": 0.5, "Reaper_Cleave": 0.34, "Punch_Cross": 0.3, "Shield_OneShot": 0.3, "Zombie_Scratch": 0.5}
const RELEASE_AT := {"Soldier_Throw": 0.55, "Reaper_Throw": 0.55, "Breaker_Debris": 0.75, "Sapper_Throw": 0.5, "Torchman_Throw": 0.55, "Grenadier_Throw": 0.5, "BroodMother_Throw": 0.34, "Broker_Throw": 0.62, "ColonelHale_Throw": 0.78}
## Seconds into each jump or stomp when the foot is back on the ground.
const DOWN_AT := {"Leaper_Jump": 0.6, "BroodMother_Jump": 0.6, "ColonelHale_Stomp": 0.5, "TheSource_Stomp": 0.55}

static var _library: AnimationLibrary

var player: AnimationPlayer
var skel: Skeleton3D
var clips := UNARMED
var speed := 1.0          # walk cycle rate (fast movers run their loop quicker)
var armed := false        # has a gun bone to pose and hold
var melee := ""           # a melee class's kind: no rifle, its own clips
var aim_pitch := 0.0      # radians the aim drops below level (negative: above), see UnitView.aim_at
var _calm := UNARMED      # clips while not Turned
var _aim_pose := GUN_AIM
var _grip := {"l": 1.0, "r": 1.0}   # how firmly each hand holds the gun (0 = free, in HAND_OFF clips)
var _base := ""
var _shot := ""           # a one-shot playing over the base loop
var _shot_left := 0.0
var _dying := false
var _bones := {}          # name -> index, for IK and sockets
var sculpted := false     # a creature we made ourselves (tools/sculpt), with clips timed for this game
var single := false       # a creature rig whose walk and idle are the same clip (or it has no walk)


## Puts an AnimationPlayer on `model` (the imported character scene).
## Unarmed enemies lurch with the infected clips; the armed (turned snipers, Hale) and
## the squad move like soldiers.
func setup(model: Node3D, enemy: bool) -> void:
	skel = model.find_children("*", "Skeleton3D", true, false)[0]
	var own := model.find_children("*", "AnimationPlayer", true, false)
	if own.is_empty() and skel.find_bone("spine_03") < 0 and skel.find_bone("pelvis") < 0:
		# a creature rig with no clips at all: it stands in its rest pose and the unit view moves it
		player = AnimationPlayer.new()
		player.name = "Anim"
		model.add_child(player)
		clips = {}
		single = true
		return
	if not own.is_empty():
		# a creature on its own rig, with its own clips
		player = own[0]
		player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		clips = creature_clips(player)
		sculpted = _is_sculpted(model)
		single = clips.get("walk", "") == clips.get("idle", "x") or not clips.has("walk")
		play_base("idle")
		return
	player = AnimationPlayer.new()
	player.name = "Anim"
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	model.add_child(player)
	player.add_animation_library("", library())
	for b in ["upperarm_l", "lowerarm_l", "hand_l", "upperarm_r", "lowerarm_r", "hand_r", "gun", "support", "muzzle", "Head", "spine_03"]:
		_bones[b] = skel.find_bone(b)
	armed = _bones.gun >= 0 and _bones.support >= 0
	melee = str(model.get_meta("melee", ""))
	if MELEE.has(melee):
		armed = false
		_calm = UNARMED.merged(MELEE[melee], true)
	elif armed:
		_calm = SOLDIER
		if str(model.get_meta("gun_look", "")) == "sidearm":
			_aim_pose = PISTOL_AIM
	clips = FERAL if enemy and not armed and melee == "" else _calm
	play_base("idle")


static func _is_sculpted(model: Node3D) -> bool:
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var m := mi.mesh.surface_get_material(0)
		if m != null and m.resource_name.begins_with("sculpt_"):
			return true
	return false


## Radians of stride a second: half a turn for each footfall of the run clip.
func stride() -> float:
	return TAU / player.get_animation(clips.walk).length if sculpted and has_clip("walk") else 11.0


## Turned soldiers lurch like the infected.
func set_feral(on: bool) -> void:
	armed = armed and not on    # the rifle hangs forgotten
	clips = FERAL if on else _calm
	var pose := _base
	_base = ""
	play_base(_pose_of(pose))


## Pose -> clip for a creature's own clips ("..._Idle", "..._Walk", "..._Attack", ...).
static func creature_clips(ap: AnimationPlayer) -> Dictionary:
	var out := {}
	# the part of the clip name after the rig prefix ("SpiderArmature|Spider_Walk" -> "walk")
	var by := {"idle": ["idle", "aim", "crouch"], "walk": ["walk"], "run": ["walk"], "gallop": ["walk"],
		"debris": ["throw"], "throw": ["throw"], "attack": ["melee", "shoot"], "death": ["death"], "jump": ["leap"], "stomp": ["stomp"], "cast": ["call"],
		"idle_hitreact_left": ["hit"], "hitreact": ["hit"],
		"walk_f": ["walk"], "run_f": ["walk"], "atk_01": ["melee", "shoot"], "defence": ["hit"], "rise1": ["leap"]}
	for nm in ap.get_animation_list():
		var key := String(nm).get_slice("|", String(nm).get_slice_count("|") - 1).to_lower()
		for suffix in by:
			if key == suffix or key.ends_with("_" + suffix):
				for pose in by[suffix]:
					if not out.has(pose) or suffix == "walk":
						out[pose] = nm
				if suffix in ["idle", "walk", "run", "gallop"]:
					ap.get_animation(nm).loop_mode = Animation.LOOP_LINEAR
			if key.ends_with("_brace"):   # wound up for a run
				out["aim"] = nm
				ap.get_animation(nm).loop_mode = Animation.LOOP_LINEAR
			if key.ends_with("_shoot"):   # a body that both clubs and fires
				out["shoot"] = nm
	# one-clip rigs: that clip is every loop, the unit view adds the bob, lunge and topple
	if not out.has("idle") and out.has("walk"):
		for pose in ["idle", "aim", "crouch"]:
			out[pose] = out["walk"]
	elif out.has("idle") and not out.has("walk"):
		out["walk"] = out["idle"]
	return out


func _pose_of(clip: String) -> String:
	for k in _calm:
		if _calm[k] == clip or FERAL.get(k, "") == clip:
			return k
	return "idle"


## All clips from the animation libraries, with position tracks kept only for the root
## and pelvis so they fit any body's proportions.
static func library() -> AnimationLibrary:
	if _library != null:
		return _library
	_library = AnimationLibrary.new()
	for scene in LIBS:
		var root := scene.instantiate()
		var ap: AnimationPlayer = root.find_children("*", "AnimationPlayer", true, false)[0]
		for nm in ap.get_animation_list():
			if nm == "RESET":
				continue
			var a: Animation = ap.get_animation(nm).duplicate(true)
			for t in range(a.get_track_count() - 1, -1, -1):
				var bone := String(a.track_get_path(t)).get_slice(":", 1)
				if a.track_get_type(t) == Animation.TYPE_SCALE_3D:
					a.remove_track(t)
				elif a.track_get_type(t) == Animation.TYPE_POSITION_3D and bone not in ["root", "pelvis", "gun"]:
					a.remove_track(t)
			if nm in HELD or nm in LOOPED:
				a.loop_mode = Animation.LOOP_LINEAR
			_library.add_animation(nm, a)
		root.free()
	return _library


func has_clip(pose: String) -> bool:
	return clips.has(pose) and player.has_animation(clips[pose])


## Switches the looping pose (idle / walk / aim / crouch).
func play_base(pose: String) -> void:
	if clips.is_empty():
		return
	var clip: String = clips.get(pose, clips.get("idle", ""))
	if clip == _base or _dying:
		return
	_base = clip
	if _shot == "":
		player.play(clip, FADE)


## Plays a one-shot (shoot / hit / melee / throw), then fades back to the base loop.
func play_once(pose: String, rate := 1.0) -> void:
	if _dying or not has_clip(pose):
		return
	_shot = clips[pose]
	player.play(_shot, 0.08, rate)
	player.seek(0.0, false)
	_shot_left = player.current_animation_length / rate - FADE


## Plays the melee clip so that its blow lands `lead` seconds from now.
func strike(lead: float) -> void:
	if has_clip("melee"):
		var at: float = STRIKE_AT.get(clips.melee, player.get_animation(clips.melee).length * 0.45)
		play_once("melee", clampf(at / maxf(lead, 0.05), 0.55, 2.2))


## Plays the jump so that it lands `air` seconds from now.
func leap(air: float) -> void:
	if has_clip("leap"):
		play_once("leap", float(DOWN_AT.get(clips.leap, 0.6)) / air)


## Plays the stomp; returns the seconds until the foot comes down (0 with no such clip).
func stomp() -> float:
	if not has_clip("stomp"):
		return 0.0
	play_once("stomp")
	return float(DOWN_AT.get(clips.stomp, 0.5))


## Plays the throw; returns the seconds until the hand lets go (0 with no such clip).
func throw() -> float:
	if not has_clip("throw") or not RELEASE_AT.has(clips.throw):
		return 0.0
	play_once("throw", 1.5)
	return RELEASE_AT[clips.throw] / 1.5


## Seconds into each death clip when the body hits the floor; clips not listed land just past half way.
const LAND_AT := {"Death01": 0.95, "Hit_Knockback": 0.3, "SpiderArmature|Spider_Death": 0.5,
	"Soldier_Death": 0.8, "Soldier_Blown": 0.42, "Runner_Death": 0.72, "Breaker_Death": 1.75,
	"Spitter_Death": 0.72, "Leaper_Death": 0.52, "Shrieker_Death": 0.72, "Brute_Death": 0.92, "Bloater_Death": 0.62,
	"Lurker_Death": 0.48, "Burrower_Death": 0.8, "Broodling_Death": 0.36, "BroodMother_Death": 0.88, "Broker_Death": 0.8, "ColonelHale_Death": 1.42, "ChoirProphet_Death": 1.0, "Hooker_Death": 0.72, "Stalker_Death": 0.74, "Weaver_Death": 0.72,
	"Sapper_Death": 0.72, "Carapace_Death": 0.84, "Hush_Death": 0.72, "Drifter_Death": 0.6,
	"Cutter_Death": 0.8, "Torchman_Death": 0.8, "Fence_Death": 0.76, "Packrat_Death": 0.8, "Rigger_Death": 0.8,
	"Shieldman_Death": 0.76, "Grenadier_Death": 0.76, "Emplacement_Death": 0.7,
	"Netter_Death": 0.76, "Handler_Death": 0.8, "Sterilizer_Death": 0.8, "Collector_Death": 0.8, "Acolyte_Death": 0.72, "Cantor_Death": 0.72,
	"Hound_Death": 0.56, "Loader_Death": 1.1, "Tender_Death": 0.76, "ArcWelder_Death": 0.84, "Relay_Death": 0.98, "Carrier_Death": 0.72,
	"BoreEngine_Death": 1.45, "TheSource_Death": 1.7, "HiveNode_Death": 0.9, "EggSac_Death": 0.65, "SporeNest_Death": 0.6, "SourceRoot_Death": 1.05, "CoolantValve_Death": 0.62}
## Clips made for this game play at the speed they were made for, whatever the caller asks.
const OWN_PACE := {"Soldier_Death": 1.15, "Soldier_Blown": 1.0, "Runner_Death": 1.15}


## Death: plays a death clip from its start, advanced by `advance` like any other clip (so
## slow motion slows the fall), holding the last frame with the body on the floor. "collapse"
## crumples where it stands, "knockdown" (a heavy hit) is blown off its feet.
## Returns the seconds until the body lands at `rate`, or 0 if it has no death clip.
func start_death(style := "collapse", rate := 1.0) -> float:
	var clip: String = clips.get("blown", "") if style == "knockdown" else ""
	if clip == "" or not player.has_animation(clip):
		clip = clips.get("death", "")
	if clip == "" or not player.has_animation(clip):
		return 0.0
	_dying = true
	_shot = ""
	armed = false
	rate = OWN_PACE.get(clip, 1.0 if sculpted else rate)
	player.play(clip, 0.06, rate)
	player.seek(0.0, true)
	var length := player.get_animation(clip).length
	return float(LAND_AT.get(clip, length * 0.55)) / rate


## `aim` 0..1 from low ready to shouldered; `recoil` 0..1 kicks the weapon back.
func advance(delta: float, aim := 0.0, recoil := 0.0) -> void:
	if _shot != "":
		_shot_left -= delta
		if _shot_left <= 0.0:
			_shot = ""
			if not _dying:
				player.play(_base, FADE)
	if _dying:
		player.advance(delta)
		return
	if clips.is_empty():
		return
	var rate := speed if _base == clips.get("walk", "") and _shot == "" else 1.0
	player.advance(delta * rate)
	for side in _grip:
		_grip[side] = move_toward(_grip[side], 0.0 if HAND_OFF.get(_shot, "") == side else 1.0, delta * 8.0)
	if armed and _shot != "" and _shot != clips.get("hit", ""):
		aim = 0.0   # both arms are busy with the butt, the throw or the magazine
	_pitch_chest(aim, recoil)
	if melee == "warden" and aim > 0.3 and _shot != clips.get("melee", ""):
		# the revolver is one-handed: the shield stays braced low across the body
		_reach("l", SHIELD_BRACE + _global(_bones.spine_03).origin - skel.get_bone_global_rest(_bones.spine_03).origin, Vector3(1.0, -0.4, 0.2))
	if armed:
		_pose_gun(aim, recoil)
		_hold("r", "gun", Vector3(-1.0, -1.0, -0.3))
		_hold("l", "support", Vector3(1.0, -1.0, -0.3))


## Skeleton-space transform of a bone (or socket bone such as "muzzle").
func bone_pose(bone: String) -> Transform3D:
	var i: int = _bones.get(bone, skel.find_bone(bone))
	return _global(i) if i >= 0 else Transform3D.IDENTITY


## Skeleton-space pose composed from the local poses. The skeleton's own global pose
## cache only refreshes on its deferred update, which would leave the IK a frame behind.
func _global(i: int) -> Transform3D:
	var t := skel.get_bone_pose(i)
	var p := skel.get_bone_parent(i)
	while p >= 0:
		t = skel.get_bone_pose(p) * t
		p = skel.get_bone_parent(p)
	return t


## Bows (or leans back) the upper body towards the target while aiming, so pistols and
## spit held by the clips meet it too; a rifle gets the rest of the pitch in _pose_gun.
func _pitch_chest(aim: float, recoil := 0.0) -> void:
	var spine: int = _bones.get("spine_03", -1)
	var k := aim_pitch * clampf(aim, 0.0, 1.0) * (0.35 if armed else 0.8) - (recoil * 0.09 if armed else 0.0)
	if spine < 0 or absf(k) < 0.001:
		return
	var g_spine := _global(spine)
	var parent := _global(skel.get_bone_parent(spine))
	var bowed := Basis(Vector3.RIGHT, k) * g_spine.basis
	skel.set_bone_pose_rotation(spine, (parent.basis.inverse() * bowed).get_rotation_quaternion())


## Raises the weapon from where the clip has it to the shoulder; there it rides the chest's bob.
func _pose_gun(aim: float, recoil: float) -> void:
	var spine: int = _bones.spine_03
	var k := clampf(aim, 0.0, 1.0)
	if k < 0.001 and recoil < 0.001:
		return
	var chest := _global(spine)
	var g := _aim_pose
	if aim_pitch != 0.0:
		var pivot := Transform3D(Basis.IDENTITY, SHOULDER)
		g = pivot * Transform3D(Basis(Vector3.RIGHT, aim_pitch), Vector3.ZERO) * pivot.affine_inverse() * g
	g.origin += chest.origin - skel.get_bone_global_rest(spine).origin
	g = _global(_bones.gun).orthonormalized().interpolate_with(g, k)
	g.origin.z -= recoil * 0.07
	g.basis = g.basis * Basis(Vector3.RIGHT, -recoil * 0.22)
	var local := chest.affine_inverse() * g
	skel.set_bone_pose_position(_bones.gun, local.origin)
	skel.set_bone_pose_rotation(_bones.gun, local.basis.get_rotation_quaternion())


## Puts a hand on the gun at its socket, turned round the grip; eases off while a clip frees it.
func _hold(side: String, socket: String, pole: Vector3) -> void:
	var k: float = smoothstep(0.0, 1.0, _grip[side])
	if k <= 0.0:
		return
	var hand: int = _bones["hand_" + side]
	var free := _global(hand).orthonormalized()
	var gun := _global(_bones.gun).orthonormalized()
	var at: Vector3 = gun.translated_local(skel.get_bone_pose_position(_bones.support) if socket == "support" else Vector3.ZERO) * WRIST[side]
	var turned: Basis = gun.basis * TURN[side] * skel.get_bone_global_rest(hand).basis.orthonormalized()
	_reach(side, free.origin.lerp(at, k), pole)
	var q := free.basis.get_rotation_quaternion().slerp(turned.get_rotation_quaternion(), k)
	var fore := _global(skel.get_bone_parent(hand)).basis.orthonormalized()
	skel.set_bone_pose_rotation(hand, fore.get_rotation_quaternion().inverse() * q)


static func _hand_turns() -> Dictionary:
	var d := Vector3(-0.60, 0.20, 0.78).normalized()
	var u := (Vector3.UP - d * d.y).normalized()
	return {"l": Basis(d, -u, d.cross(-u)),
		"r": Basis.from_euler(Vector3(deg_to_rad(8.0), 0.0, deg_to_rad(6.0))) * Basis(Vector3(0, 0, -1), Vector3(-1, 0, 0), Vector3(0, 1, 0))}


## Two-bone IK on one arm: bend the upper arm and forearm so the hand lands on `target`
## (skeleton space), the elbow bending towards `pole`; the wrist is kept straight.
func _reach(side: String, target: Vector3, pole: Vector3) -> void:
	var up: int = _bones["upperarm_" + side]
	var lo: int = _bones["lowerarm_" + side]
	var hand: int = _bones["hand_" + side]
	if up < 0 or lo < 0 or hand < 0:
		return
	skel.set_bone_pose_rotation(hand, skel.get_bone_rest(hand).basis.get_rotation_quaternion())
	var g_up := _global(up)
	var g_lo := _global(lo)
	var g_hand := _global(hand)
	var a := g_up.origin
	var l1 := a.distance_to(g_lo.origin)
	var l2 := g_lo.origin.distance_to(g_hand.origin)
	var to := target - a
	if to.length() < 0.001:
		return
	var dir := to.normalized()
	var d := clampf(to.length(), absf(l1 - l2) + 0.01, l1 + l2 - 0.002)
	var cos_a := clampf((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0)
	var bend := pole - dir * pole.dot(dir)
	if bend.length() < 0.001:
		bend = Vector3.DOWN
	bend = bend.normalized()
	var e := a + (dir * cos_a + bend * sqrt(1.0 - cos_a * cos_a)) * l1
	var parent := _global(skel.get_bone_parent(up))
	var new_up := Transform3D(_turn(g_lo.origin - a, e - a) * g_up.basis, a)
	skel.set_bone_pose_rotation(up, (parent.basis.inverse() * new_up.basis).get_rotation_quaternion())
	var new_lo := new_up * skel.get_bone_pose(lo)
	var hand_now := new_lo * skel.get_bone_pose(hand).origin
	var fixed := _turn(hand_now - new_lo.origin, a + dir * d - new_lo.origin) * new_lo.basis
	skel.set_bone_pose_rotation(lo, (new_up.basis.inverse() * fixed).get_rotation_quaternion())


static func _turn(from: Vector3, to: Vector3) -> Basis:
	var f := from.normalized()
	var t := to.normalized()
	var axis := f.cross(t)
	if axis.length() < 1e-5:
		return Basis.IDENTITY
	return Basis(axis.normalized(), acos(clampf(f.dot(t), -1.0, 1.0)))

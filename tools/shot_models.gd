extends SceneTree
## Poses units on a real mission map under the game's own lighting and camera, to judge models and
## movement as the player sees them:
##   godot -s tools/shot_models.gd -- out=DIR shots=name[,name...]
## Needs a real renderer (xvfb-run ... --rendering-driver opengl3). Add a shot to SHOTS to look at
## something else. A cast entry is [kind, x, z, yaw, act, seconds, options]; act is one of the names
## in _act; a strip repeats one unit at even steps through its act.

const MAIN := preload("res://scenes/main.tscn")
const Board := preload("res://view/board.gd")
const UnitView := preload("res://view/unit_view.gd")

## name -> {dist, cast | strip: [kind, act, from, to, frames, yaw, gap, options], eye, at (close camera)}
const SHOTS := {
	"tactical": {"dist": 13.0, "cast": [["trooper", -2.0, 0.0, 135, "idle", 1.0], ["trooper", -1.0, 1.6, 135, "aim", 1.0, {"player": 1}], ["medic", -2.6, 2.4, 120, "idle", 1.7, {"player": 2}], ["breacher", -3.0, -1.4, 120, "run", 0.4, {"player": 3}],
		["runner", 2.0, -1.0, -45, "run", 0.3], ["runner", 1.4, 1.2, -60, "idle", 1.0], ["runner", 0.2, 0.2, -70, "melee", 0.3]]},
	"close": {"eye": Vector3(0, 1.7, 5.2), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -1.7, 0.0, 25, "idle", 0.4], ["trooper", -0.2, 0.0, -30, "aim", 1.0, {"player": 1}], ["runner", 1.5, 0.0, -30, "idle", 0.9]]},
	"squad": {"eye": Vector3(0, 1.8, 6.4), "at": Vector3(0, 0.95, 0), "cast": [["trooper", -2.7, 0.0, 20, "idle", 0.4], ["medic", -1.6, 0.0, 10, "idle", 1.4, {"player": 1}], ["breacher", -0.5, 0.0, 0, "aim", 1.0, {"player": 2}],
		["hazmat", 0.6, 0.0, -10, "idle", 0.2, {"player": 3}], ["vector", 1.7, 0.0, -10, "aim", 1.0], ["trooper", 2.8, 0.0, -30, "aim", 1.0, {"player": 1, "gun": "service_pistol"}]]},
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
	"runner_strip": {"eye": Vector3(0, 2.4, 8.6), "at": Vector3(0, 0.7, 0), "strip": ["runner", "run", 0.6, 1.05, 6, 80, 1.7]},
}

var _opt := {}


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		_opt[a.get_slice("=", 0)] = a.substr(a.find("=") + 1)
	root.size = Vector2i(int(_opt.get("w", "1600")), int(_opt.get("h", "900")))
	var v := _mission()
	for i in 4:
		await process_frame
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
	var u := UnitData.make(e[0], Types.Team.PLAYER if e[0] in ["trooper", "medic", "breacher", "hazmat", "vector", "reaper"] else Types.Team.ENEMY)
	u.id = 900 + randi() % 90
	u.owner_player = int(o.get("player", 0)) if u.team == Types.Team.PLAYER else -1
	if u.team == Types.Team.PLAYER:
		u.status["weapon"] = str(o.get("gun", Weapons.id_for(u.kind)))
	u.infection = int(o.get("infection", 0))
	var uv := UnitView.new()
	v.add_child(uv)
	uv.build(u)
	uv.set_overlays_visible(false)
	uv.position = at + Vector3(e[1], 0, e[2])
	uv.set_yaw(deg_to_rad(float(e[3])))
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
	if act in ["melee", "hit", "throw", "reload", "death", "blown", "recoil"]:
		for i in 10:
			uv.tick(1.0 / 30.0)
	match act:
		"melee": uv.strike(0.5 if uv.kind == "breaker" else 0.35)
		"hit": uv.hit_react(uv.position + fwd * 2.0, 1.0)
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


const CameraRigScript := preload("res://view/camera_rig.gd")

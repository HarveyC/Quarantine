extends RefCounted
## View side of the enemy roster (enemies/): animation beats and combat-log lines for the
## enemy events, and placeholder looks (scale, tint, hidden Lurkers) for the new kinds until
## the models workstream gives them their own rigs. Driven only by event data.

const Palette := preload("res://view/palette.gd")
const Board := preload("res://view/board.gd")
const BossBeats := preload("res://view/boss_beats.gd")
const FactionBeats := preload("res://view/faction_beats.gd")

const ELITE_SCALE := 1.2
## Seconds from the start of a big boss's blow to the hit: its lash or bite, and its rams (BoreEngine_Cast).
const LASH_LEAD := 0.45
const RAMS_LEAD := 0.34
## Meshes of its own model a boss drops at a phase change (UnitView.shed_part): kind -> {phase: [names]}.
const SHED := {"breaker": {2: ["plate_front"], 3: ["skirts"]}}


const EVENTS: Array[String] = ["spawned", "telegraph", "strike", "cover_destroyed", "spores",
	"reinforcements_incoming", "spore_exposure", "source_pulse", "revealed", "pinned", "released", "struggle",
	"regenerate", "immune", "untethered", "boss_phase", "boss_defeated", "burrowed", "lock_lost", "fell",
	"jammed", "slowed", "plated", "stalked", "braced", "stolen", "recovered", "fled", "loot", "stalled", "boss_aspect",
	"valve_cut", "core_open", "core_sealed", "echo_fell", "echo_taken", "burned", "exit_marked",
	"scrap", "snared", "snares_cut", "downed", "revived", "revive_broken"]


static func handles(ev: Dictionary) -> bool:
	return EVENTS.has(str(ev.get("type", ""))) or FactionBeats.handles(ev)


## Called by MissionView right after a UnitView is built.
static func dress(uv: Node3D, u: Unit) -> void:
	if u.status.get("elite", false):
		uv.scale = Vector3.ONE * ELITE_SCALE
	if _laid_open(u):
		uv.aim_now(1.0)
	if u.status.get("hidden", false):
		uv.visible = false
	if u.status.get("flying", false) and uv.get_child_count() > 0:
		(uv.get_child(0) as Node3D).position.y += 1.1   # placeholder: hover above the tile


## Whether a boss that hides its core has it showing now (its _Brace clip).
static func _laid_open(u: Unit) -> bool:
	return (u.kind == "the_source" and int(u.status.get("boss_phase", 1)) == 2) or (u.kind == "bore_engine" and int(u.status.get("window", 0)) > 0)


## The boss's own blow for a strike it marked a turn ago; returns the seconds until it lands.
static func _swing(view: Node, uv: Node3D, kind: String) -> float:
	match kind:
		"lash":   # every root on the map goes with it
			for r in view.unit_views.values():
				if r.kind == "source_root" and not r.dead and not r.dying:
					r.strike(LASH_LEAD)
			uv.strike(LASH_LEAD)
			return LASH_LEAD
		"bite":
			uv.strike(LASH_LEAD)
			return LASH_LEAD
		"piston":
			uv.cast()
			return RAMS_LEAD
		"core_slam":
			return uv.stomp()
	return 0.0


## A beat for an enemy-module event, or {} if the event isn't one of ours.
static func beat(ep: Node, ev: Dictionary) -> Dictionary:
	if FactionBeats.handles(ev):
		return FactionBeats.beat(ep, ev)
	var view: Node = ep.view
	var fx = view.fx
	var uv: Node3D = ep._uv(ev) if ev.has("unit") else null
	var head := func(n: Node3D) -> Vector3: return n.position + Vector3(0, 2.0 * n.scale.y, 0)
	match str(ev.get("type", "")):
		"spawned":
			var infected: bool = UnitData.ENEMIES.get(str(ev.get("kind", "")), {}).get("infects", true)
			if uv != null:
				uv.visible = true
				if infected:
					fx.puff(uv.position + Vector3(0, 0.3, 0), Palette.TEAL_DIM, 1.0, 0.9, 0.6)
					fx.burst(uv.position + Vector3(0, 0.2, 0), Vector3.UP, Palette.TEAL, 12, 2.0, true, 0.04)
				else:   # a drone bay opens: people and machines arrive in dust and sparks, not spores
					fx.puff(uv.position + Vector3(0, 0.3, 0), Color(0.62, 0.6, 0.55), 0.9, 0.8, 0.4)
					fx.burst(uv.position + Vector3(0, 0.2, 0), Vector3.UP, Palette.AMBER, 10, 2.5, true, 0.03)
					fx.floating_text(head.call(uv), "DEPLOYED", Palette.DANGER, 40)
				ep._focus(uv)
			if not infected:
				var bay: Node3D = view.view_for(int(ev.get("from", -1)))
				if bay != null:
					bay.cast()
			ep._sfx("sting_enemy" if infected else "gadget_deploy", -8.0 if infected else -4.0)
			return {"dur": 0.45}
		"telegraph":
			var text := {"burst": "SWELLING", "charge": "WINDING UP", "airstrike": "AIRSTRIKE CALLED", "core_slam": "THE CORE RISES",
				"leap": "CROUCHING TO LEAP", "snipe": "LASER SIGHT", "erupt": "TUNNELLING",
				"acid_rain": "ACID RAIN", "stomp": "STOMP", "hurl": "WRECKAGE INCOMING", "rockfall": "ROCKS INCOMING", "debris": "RUBBLE INCOMING", "danger_close": "DANGER CLOSE",
				"lash": "THE ROOTS LASH", "collapse": "THE FLOOR GIVES", "piston": "PISTONS", "bite": "THE ENGINE BITES",
				"hook": "HOOK LOCKED", "satchel": "SATCHEL DOWN", "firebomb": "FIREBOMB LOBBED", "crossfire": "CROSSFIRE", "frag": "FRAG LOBBED",
				"sterilize": "FLAME CONE", "bloom": "BLOOMING", "hush": "HUSH LOCKED", "retrieval": "RETRIEVAL CAGE"}
			if ev.get("kind", "") == "erupt":   # the boss is underground: label the ground that will break
				var cells: Array = ev.get("cells", [])
				if not cells.is_empty():
					fx.floating_text(Board.cell_to_world(cells[cells.size() / 2], 1.6), "ERUPTS HERE", Palette.DANGER, 44)
			elif uv != null:
				fx.floating_text(head.call(uv), text.get(ev.get("kind", ""), "DANGER"), Palette.DANGER, 44)
				if ev.get("kind", "") == "charge":
					uv.set_aim(1.0)   # it stays braced for the run until it goes
			_flash_cells(fx, ev.get("cells", []), Palette.DANGER)
			ep._sfx("alert", -6.0)
			return {"dur": 0.6}
		"strike":
			if ev.get("kind") == "collapse":   # the floor's own events (level_changed, fell) carry the show
				view.camera_rig.shake(1.4)
				ep._sfx("collapse")
				return {"dur": 0.6}
			if ev.get("kind") in ["crossfire", "sterilize"] and uv != null and not (ev.get("cells", []) as Array).is_empty():
				uv.face_towards(Board.cell_to_world(ev.cells[ev.cells.size() / 2]))
				uv.strike(0.0)   # the gun fires, not only the ground jumping
				if ev.kind == "sterilize":
					var from: Vector3 = uv.muzzle_world()
					for c in ev.cells:
						var to := Board.cell_to_world(c, 0.5)
						fx.burst(from.lerp(to, 0.35), (to - from).normalized(), FactionBeats.FLAME, 8, 9.0, true, 0.07)
						fx.puff(to, FactionBeats.FLAME, 0.8, 0.5, 0.45)
			var lead := _swing(view, uv, str(ev.get("kind", ""))) if uv != null else 0.0
			return BossBeats.timed(lead, 0.8, func() -> void:
				for c in ev.get("cells", []):
					var w := Board.cell_to_world(c)
					fx.burst(w + Vector3(0, 0.2, 0), Vector3.UP, Palette.AMBER if ev.get("kind") in ["airstrike", "stomp", "hurl", "rockfall", "danger_close", "satchel", "firebomb", "crossfire", "frag", "sterilize", "piston", "bite", "retrieval"] else Palette.TEAL, 6, 4.0, true, 0.05)
				if not (ev.get("cells", []) as Array).is_empty():
					var mid := Board.cell_to_world(ev.cells[ev.cells.size() / 2])
					fx.flash_light(mid + Vector3(0, 1.0, 0), Palette.AMBER, 8.0, 0.35, 6.0)
				view.camera_rig.shake(1.0)
				ep._sfx("breach"))
		"cover_destroyed":
			view.board.rebuild_tiles()
			var heavy := false
			var changes: Array = ev.get("changes", [])
			if changes.is_empty():   # older events: cover smashed to floor
				for c in ev.get("cells", []):
					changes.append({"cell": c, "kind": "clear"})
			for ch in changes:
				var at := Board.cell_to_world(ch.cell)
				match str(ch.get("kind", "")):
					"break":   # a wall comes down to a rubble heap
						fx.crumble(at, 2.0, Color("4a4d50"))
						heavy = true
					"clear":
						fx.crumble(at, 0.7)
					"crack":
						fx.burst(at + Vector3(0, 1.0, 0), Vector3.UP, Color("5d5a52"), 6, 2.0, false, 0.06)
					"open":   # a shut door swings open
						fx.burst(at + Vector3(0, 1.0, 0), Vector3.UP, Color("8a8478"), 4, 1.5, false, 0.05)
			ep._sfx("collapse" if heavy else "concrete", -2.0 if heavy else 0.0)
			if heavy:
				view.camera_rig.shake(0.6)
			return {"dur": 0.45 if heavy else 0.25}
		"spores", "reinforcements_incoming":
			_refresh_overlay(view)
			if ev.type == "reinforcements_incoming":
				_flash_cells(fx, ev.get("cells", []), Palette.AMBER)
				view.hud.banner("REINFORCEMENTS NEXT TURN", Palette.DANGER)
				return {"dur": 0.7}
			return {}
		"spore_exposure", "source_pulse":
			var ids: Array = ev.get("units", [ev.get("unit", -1)]) if ev.type == "source_pulse" else [ev.get("unit", -1)]
			for id in ids:
				var sv: Node3D = view.view_for(int(id))
				if sv != null:
					fx.puff(sv.position + Vector3(0, 0.5, 0), Palette.TEAL_DIM, 0.7, 0.8, 0.5)
			if ev.type == "source_pulse":
				view.hud.banner("THE SOURCE PULSES  +%d INFECTION" % int(ev.get("amount", 0)), Palette.TEAL)
			ep._sfx("infect", -6.0)
			return {"dur": 0.5}
		"revealed":
			if uv != null:
				uv.visible = true
				var digger: bool = uv.kind in ["brood_mother", "burrower"]
				if digger:   # they stay under the floor until their eruption beat lifts them
					return {}
				uv.set_sink(0.0)
				fx.floating_text(head.call(uv), "LURKER!" if uv.kind == "lurker" else "REVEALED", Palette.DANGER, 56)
				ep._focus(uv)
			ep._sfx("alert")
			return {"dur": 0.6}
		"burrowed":   # the dive itself (sinking, dust) is the "burrow" ability beat; this hides her for good
			if uv != null:
				uv.visible = false
				uv.set_sink(1.0)
			return {}
		"lock_lost":
			if uv != null:
				fx.floating_text(head.call(uv), "LOST THE SHOT", Color(0.8, 0.82, 0.8), 40)
			return {"dur": 0.3}
		"jammed":   # a Shrieker's scream through a soldier's Machine grafts
			if uv != null:
				fx.floating_text(head.call(uv), "GRAFTS JAMMED", Palette.DANGER, 40)
				fx.burst(uv.aim_point(), Vector3.UP, Color(0.75, 0.82, 0.86), 10, 2.2, true, 0.03)
				uv.flash(Color(0.75, 0.82, 0.86))
			ep._sfx("impact_shock", -6.0)
			return {"dur": 0.35}
		"slowed":   # a Heart knot's barbs in a melee attacker
			if uv != null:
				fx.floating_text(head.call(uv), "SLOWED", Palette.TEAL, 40)
				fx.pulse(uv.position, Palette.TEAL)
			ep._sfx("infect", -8.0)
			return {"dur": 0.3}
		"plated":   # a hit glances off a Carapace's front plate
			if uv != null:
				fx.floating_text(head.call(uv), "PLATED", Palette.AMBER, 40)
				fx.burst(uv.aim_point(), Vector3.UP, Color(0.85, 0.8, 0.66), 8, 2.5, false, 0.03)
			ep._sfx("plate_clang", -4.0)
			return {"dur": 0.3}
		"stalked":   # a Stalker's first hit out of the dark on a soldier alone
			var tv: Node3D = view.view_for(int(ev.get("target", -1)))
			if tv != null:
				fx.floating_text(head.call(tv), "CUT OFF", Palette.DANGER, 44)
			ep._sfx("alert", -6.0)
			return {"dur": 0.3}
		"stolen":   # a Cutter lifts an item off a soldier
			var sv: Node3D = view.view_for(int(ev.get("unit", -1)))
			if sv != null:
				fx.floating_text(head.call(sv), "ITEM STOLEN", Palette.DANGER, 48)
				fx.burst(sv.aim_point(), Vector3.UP, Palette.AMBER, 8, 2.5, false, 0.03)
			ep._sfx("alert", -6.0)
			return {"dur": 0.5}
		"recovered":
			var rv: Node3D = view.view_for(int(ev.get("unit", -1)))
			if rv != null:
				fx.floating_text(head.call(rv), "ITEM BACK", Palette.AMBER, 44)
			return {"dur": 0.3}
		"stalled":
			if uv != null:
				fx.floating_text(head.call(uv), "NO RELAY", Color(0.8, 0.82, 0.8), 44)
			return {"dur": 0.3}
		"fled":
			if uv != null:
				fx.floating_text(head.call(uv), "SLIPPED AWAY", Color(0.8, 0.82, 0.8), 40)
			return {"dur": 0.3}
		"burned":   # the Broker torches his hoard: those items are gone for the fight
			for id in ev.get("units", []):
				var bv: Node3D = view.view_for(int(id))
				if bv != null:
					fx.floating_text(head.call(bv), "ITEM BURNED", Palette.DANGER, 52)
					fx.explosion(bv.position, 0, "frag")
			if uv != null:
				fx.burst(uv.aim_point(), Vector3.UP, Color(1.0, 0.5, 0.15), 24, 3.5, true, 0.06)
			view.camera_rig.shake(0.8)
			ep._sfx("collapse", -2.0)
			return {"dur": 0.9}
		"exit_marked":   # the gate he is running for
			var gate := Board.cell_to_world(ev.cell, 1.6)
			fx.pulse(Board.cell_to_world(ev.cell, 0.1), Palette.AMBER, 1.2)
			fx.floating_text(gate, "EXIT", Palette.AMBER, 56, 1.6)
			ep._sfx("alert", -4.0)
			return {"dur": 0.5}
		"loot":
			if uv != null:
				fx.floating_text(head.call(uv), "LOOT +%d" % int(ev.get("supplies", 0)), Palette.AMBER, 48)
			return {"dur": 0.4}
		"scrap":   # a Packrat's loot armour takes a hit: a plate comes off and lands in a pile
			if uv != null:
				var left := int(ev.get("plates", 0))
				fx.floating_text(head.call(uv), "PLATE OFF" if left > 0 else "STRIPPED", Palette.AMBER, 44)
				fx.burst(uv.aim_point(), Vector3.UP, Color(0.72, 0.62, 0.42), 10, 3.0, false, 0.04)
				fx.crumble(Board.cell_to_world(uv.cell), 0.45, Color(0.5, 0.42, 0.3))
			ep._sfx("plate_clang", -3.0)
			return {"dur": 0.35}
		"snared":   # a Rigger's line pulls tight round a soldier's ankle
			var sv: Node3D = view.view_for(int(ev.get("unit", -1)))
			if sv != null:
				fx.floating_text(head.call(sv), "SNARED", Palette.DANGER, 48)
				fx.burst(sv.position + Vector3(0, 0.15, 0), Vector3.UP, Color(0.7, 0.62, 0.45), 8, 2.0, false, 0.03)
				sv.hit_react(sv.position + Vector3(0, 1, 0), 0.6)
				ep._focus(sv)
			_refresh_overlay(view)
			ep._sfx("grapple", -4.0)
			return {"dur": 0.5}
		"snares_cut":
			if uv != null:
				fx.floating_text(head.call(uv), "SNARES CUT", Palette.AMBER, 40)
			_refresh_overlay(view)
			return {"dur": 0.3}
		"downed":   # a Security goes down where a medic could still reach it
			if uv != null:
				fx.floating_text(head.call(uv), "DOWN", Color(0.8, 0.82, 0.8), 40)
			return {"dur": 0.2}
		"revived":   # the body gets up: the fallen one's old view goes, a fresh one takes the cell
			var bv: Node3D = view.view_for(int(ev.get("body", -1)))
			if bv != null:
				bv.visible = false
			if uv != null:
				uv.visible = true
				uv.set_hp(int(ev.get("hp", 0)))
				fx.floating_text(head.call(uv), "BACK UP", Palette.AMBER, 48)
				fx.puff(uv.position + Vector3(0, 0.3, 0), Color(0.62, 0.6, 0.55), 0.8, 0.7, 0.4)
				fx.pulse(uv.position, Palette.AMBER)
				ep._focus(uv)
			ep._sfx("heal", -4.0)
			return {"dur": 0.6}
		"revive_broken":
			if uv != null:
				fx.floating_text(head.call(uv), "REVIVE BROKEN", Palette.AMBER, 44)
			ep._sfx("plate_clang", -3.0)
			return {"dur": 0.4}
		"braced":   # a Carapace turns its plate toward the squad
			if uv != null and ev.get("facing") is Vector2i:
				uv.face_towards(Board.cell_to_world(uv.cell + ev.facing))
			return {}
		"fell":
			if uv != null:
				fx.floating_text(head.call(uv), "FELL", Palette.DANGER, 48)
				uv.hit_react(uv.position + Vector3(0, 1, 0), 1.0)
			return {"dur": 0.4}
		"struggle":
			if uv != null and not ev.get("freed", false):
				fx.floating_text(head.call(uv), "STILL PINNED", Palette.DANGER, 40)
				uv.hit_react(uv.position + Vector3(0, 1, 0), 0.5)
			return {"dur": 0.4}
		"pinned", "released":
			if uv != null:
				fx.floating_text(head.call(uv), ("NETTED" if ev.get("net", false) else "PINNED") if ev.type == "pinned" else "FREED", Palette.DANGER if ev.type == "pinned" else Palette.AMBER, 48)
			return {"dur": 0.5}
		"regenerate":
			if uv != null:
				fx.floating_text(head.call(uv), "+%d" % int(ev.get("healed", 0)), Palette.TEAL, 52)
				uv.set_hp(int(ev.get("hp", 0)))
			return {"dur": 0.4}
		"immune":
			if uv != null:
				fx.floating_text(head.call(uv), "ECHOES SHIELD IT" if ev.get("reason", "") == "echoes" else "IMMUNE", Color(0.8, 0.82, 0.8), 48)
				fx.pulse(uv.position, Palette.TEAL)
			return {"dur": 0.4}
		"untethered":
			if uv != null:
				fx.floating_text(head.call(uv), "TETHER BROKEN", Palette.AMBER, 44)
			return {"dur": 0.5}
		"boss_phase":
			if uv != null:
				ep._focus(uv)
				var machine: bool = SHED.has(str(ev.get("boss", "")))   # a rig sheds plating, it does not mutate
				var human: bool = not machine and not EnemyRoster.infects(view.state.get_unit(int(ev.get("unit", -1))))   # looters are not Infected
				if str(ev.get("boss", "")) == "the_source":
					uv.set_aim(1.0 if int(ev.get("phase", 2)) == 2 else 0.0)
				if not machine:
					if not uv.rooted:
						uv.scale *= 1.15
					if uv.has_method("set_bloom") and not human:
						uv.set_bloom(0.5 * int(ev.get("phase", 2)))
				if ev.has("max_hp"):
					uv.max_hp = int(ev.max_hp)
					uv.set_hp(int(ev.get("hp", 0)))
				if machine:
					for part in SHED[str(ev.boss)].get(int(ev.get("phase", 2)), []):
						uv.shed_part(part)
					fx.crumble(uv.position, 1.6, Color("6a6f6b"))
					fx.burst(uv.position + Vector3(0, 1.2, 0), Vector3.UP, Palette.AMBER, 30, 5.0, true, 0.06)
					fx.flash_light(uv.position + Vector3(0, 1.5, 0), Palette.AMBER, 6.0, 0.4, 6.0)
				else:
					fx.burst(uv.position + Vector3(0, 1.0, 0), Vector3.UP, Palette.AMBER if human else Palette.TEAL, 30, 4.0, true, 0.06)
			view.hud.banner(str(ev.get("text", "THE BOSS CHANGES")).to_upper(), Palette.DANGER)
			view.camera_rig.shake(1.2)
			ep._sfx("plate_clang" if str(ev.get("boss", "")) == "breaker" else "mutation")
			return {"dur": 1.4}
		"echo_fell":   # an Echo (or husk) collapses into spores and the floor takes the body
			if uv != null:
				var at := uv.position + Vector3(0, 0.3, 0)
				fx.burst(at, Vector3.UP, Palette.TEAL, 22, 3.0, true, 0.05)
				fx.puff(at, Palette.TEAL_DIM, 1.4, 1.2, 0.8)
				fx.floating_text(head.call(uv), "FALLS TO SPORES", Palette.TEAL, 44)
				uv.set_sink(1.0)
			ep._sfx("sting_enemy", -6.0)
			_refresh_overlay(view)
			return {"dur": 0.8}
		"echo_taken":   # the Source takes the fallen body: a teal thread from the Last Echo to the husk
			var boss_view: Node3D = view.view_for(int(ev.get("boss", -1)))
			if uv != null:
				uv.visible = true
				ep._focus(uv)
				fx.floating_text(head.call(uv), "TAKEN", Palette.TEAL, 52)
				fx.burst(uv.position + Vector3(0, 0.6, 0), Vector3.UP, Palette.TEAL, 18, 3.0, true, 0.05)
				if boss_view != null:
					fx.tracer(boss_view.position + Vector3(0, 1.4, 0), uv.position + Vector3(0, 1.0, 0), Palette.TEAL, 0.8)
			ep._sfx("mutation", -4.0)
			return {"dur": 1.0}
		"boss_aspect":
			if uv != null:
				ep._focus(uv)
				fx.pulse(uv.position, Palette.TEAL)
			view.hud.banner(("The Source: %s" % str(ev.get("text", ""))).to_upper(), Palette.TEAL)
			ep._sfx("sting_enemy", -4.0)
			return {"dur": 1.2}
		"valve_cut":   # the line vents and the platform under it is marked to fall
			if uv != null:
				fx.floating_text(head.call(uv), "VALVE CUT", Palette.AMBER, 52)
				fx.puff(uv.position + Vector3(0, 0.8, 0), Color(0.8, 0.85, 0.85), 1.4, 1.2, 0.7)
				fx.burst(uv.position + Vector3(0, 0.8, 0), Vector3.UP, Color(0.85, 0.9, 0.9), 14, 3.5, false, 0.05)
			var left := int(ev.get("left", 0))
			view.hud.banner("VALVE CUT  %d LEFT" % left if left > 0 else "LAST VALVE CUT", Palette.AMBER)
			view.camera_rig.shake(0.8)
			ep._sfx("breach", -2.0)
			return {"dur": 0.9}
		"core_open":   # the core glares through the plating, with the rounds it has left
			if uv != null:
				var left := int(ev.get("left", 0))
				ep._focus(uv)
				uv.set_aim(1.0)
				fx.floating_text(head.call(uv), "CORE OPEN  %d" % left, Palette.DANGER, 56)
				fx.pulse(uv.position, Palette.DANGER, 1.4)
				fx.flash_light(uv.position + Vector3(0, 2.6, 1.5), Palette.AMBER, 7.0, 0.5, 8.0)
			ep._sfx("alert", -2.0)
			return {"dur": 0.8}
		"core_sealed":
			if uv != null:
				ep._focus(uv)
				uv.set_aim(0.0)
				fx.floating_text(head.call(uv), "CORE SEALED", Palette.AMBER, 52)
				fx.puff(uv.position + Vector3(0, 1.5, 0), Color(0.7, 0.72, 0.74), 1.6, 1.4, 0.8)
				uv.set_hp(int(ev.get("hp", 0)))
			view.hud.banner("THE CORE SEALS  %d VALVES BACK" % int(ev.get("valves", 0)), Palette.DANGER)
			view.camera_rig.shake(1.0)
			ep._sfx("collapse", -3.0)
			return {"dur": 1.2}
		"boss_defeated":
			view.hud.banner("%s IS DOWN" % view.unit_name(int(ev.get("unit", -1))).to_upper(), Palette.AMBER)
			ep._sfx("victory", -4.0)
			return {"dur": 1.2}
	return {}


## Combat-log line for an enemy-module event, or "".
static func describe(ev: Dictionary, name_of: Callable) -> String:
	if FactionBeats.handles(ev):
		return FactionBeats.describe(ev, name_of)
	var who := func(key: String) -> String: return "[b]%s[/b]" % name_of.call(int(ev.get(key, -1)))
	var red := Palette.DANGER.to_html(false)
	match str(ev.get("type", "")):
		"spawned": return "%s emerges" % who.call("unit")
		"telegraph": return "[color=#%s]%s: %s next turn[/color]" % [red, who.call("unit"), str(ev.get("kind", "")).replace("_", " ")]
		"strike": return "[color=#%s]%s lands[/color]" % [red, str(ev.get("kind", "strike")).replace("_", " ").capitalize()]
		"cover_destroyed":
			var walls := 0
			var cover := 0
			for ch in ev.get("changes", []):
				if ch.get("kind") == "break":
					walls += 1
				elif ch.get("kind") == "clear":
					cover += 1
			if ev.get("changes", []).is_empty():
				return "Cover destroyed"
			if walls + cover == 0:
				return ""   # cracks only: the board shows them
			var parts: Array[String] = []
			if walls > 0:
				parts.append("%d wall%s down" % [walls, "" if walls == 1 else "s"])
			if cover > 0:
				parts.append("%d cover destroyed" % cover)
			return ", ".join(parts)
		"spores": return "Spores spread"
		"spore_exposure": return "%s breathes spores (+%d Infection)" % [who.call("unit"), int(ev.get("amount", 0))]
		"source_pulse": return "The Source pulses (+%d Infection to the squad)" % int(ev.get("amount", 0))
		"reinforcements_incoming": return "[color=#%s]Reinforcements arrive next turn (%d)[/color]" % [red, int(ev.get("count", 0))]
		"revealed": return "[color=#%s]%s was hiding![/color]" % [red, who.call("unit")]
		"pinned": return "[color=#%s]%s is %s by %s[/color]" % [red, who.call("unit"), "netted" if ev.get("net", false) else "pinned", who.call("by")]
		"released": return "%s breaks free" % who.call("unit")
		"struggle": return "%s struggles free" % who.call("unit") if ev.get("freed", false) \
			else "[color=#%s]%s struggles but %s holds on[/color]" % [red, who.call("unit"), who.call("by")]
		"regenerate": return "%s regenerates %d" % [who.call("unit"), int(ev.get("healed", 0))]
		"immune": return "%s is shielded by its Echoes" % who.call("unit") if ev.get("reason", "") == "echoes" \
			else "%s is immune (tethered)" % who.call("unit")
		"untethered": return "%s is no longer tethered" % who.call("unit")
		"boss_phase": return "[color=#%s]%s[/color]" % [red, str(ev.get("text", "The boss changes"))]
		"burrowed": return "%s burrows underground" % who.call("unit")
		"lock_lost": return "%s loses its target" % who.call("unit")
		"jammed": return "[color=#%s]%s's Machine grafts jam[/color]" % [red, who.call("unit")]
		"slowed": return "%s is slowed by %s's Heart knot" % [who.call("unit"), who.call("by")]
		"fell": return "[color=#%s]%s falls off the ledge (%d)[/color]" % [red, who.call("unit"), int(ev.get("damage", 0))]
		"plated": return "%s's plate turns the blow" % who.call("unit")
		"stolen": return "[color=#%s]%s has an item stolen[/color]" % [red, who.call("unit")]
		"recovered": return "%s gets the item back" % who.call("unit")
		"stalled": return "%s loses its signal and stalls" % who.call("unit")
		"fled": return "%s slips off the map%s" % [who.call("unit"), " with the loot" if ev.get("loot", false) else ""]
		"burned": return "[color=#%s]%d item%s burned for the rest of the fight[/color]" % [red, int(ev.get("count", 0)), "" if int(ev.get("count", 0)) == 1 else "s"]
		"exit_marked": return "%s is running for the exit gate" % who.call("unit")
		"loot": return "%s drops its loot (+%d Supplies)" % [who.call("unit"), int(ev.get("supplies", 0))]
		"scrap": return "%s loses a plate (%d left)" % [who.call("unit"), int(ev.get("plates", 0))]
		"snared": return "[color=#%s]%s is snared and loses an action[/color]" % [red, who.call("unit")]
		"snares_cut": return "%s's snares are cut" % who.call("unit")
		"downed": return "%s is down" % who.call("unit")
		"revived": return "[color=#%s]%s is back up on %d HP[/color]" % [red, who.call("unit"), int(ev.get("hp", 0))]
		"revive_broken": return "%s loses its patient" % who.call("unit")
		"stalked": return "[color=#%s]%s is cut off and takes a stalker's bonus hit[/color]" % [red, who.call("target")]
		"echo_fell": return "[color=#%s]%s collapses into spores[/color]" % [red, who.call("unit")]
		"echo_taken": return "[color=#%s]The Source takes the body: %s rises[/color]" % [red, who.call("unit")]
		"boss_aspect": return "[color=#%s]The Source: %s. %s[/color]" % [red, str(ev.get("text", "")), SourceBoss.ASPECT_RULES.get(str(ev.get("aspect", "")), "")]
		"valve_cut": return "[color=#%s]%s is cut (%d left)[/color]" % [red, who.call("unit"), int(ev.get("left", 0))]
		"core_open": return "[color=#%s]The core is open for %d more turn%s[/color]" % [red, int(ev.get("left", 0)), "" if int(ev.get("left", 0)) == 1 else "s"]
		"core_sealed": return "[color=#%s]The core seals again (%d valves)[/color]" % [red, int(ev.get("valves", 0))]
		"boss_defeated": return "[b]%s is defeated[/b]" % name_of.call(int(ev.get("unit", -1)))
	return ""


static func _flash_cells(fx, cells: Array, color: Color) -> void:
	for c in cells:
		fx.pulse(Board.cell_to_world(c), color, 0.9)


static func _refresh_overlay(view: Node) -> void:
	var ov: Node = view.get_node_or_null("World/IntentOverlay")
	if ov != null:
		ov.refresh()

class_name Ammo
extends RefCounted
## Magazines. A soldier's gun holds a few rounds; every shot spends one, and a Reload (one
## action) puts the magazine back to full. A gun with no rounds can't shoot, overwatch or
## Suppress until it is reloaded. Every fight starts with full magazines.
## Pure rules. The round count lives in `unit.status["ammo"]` (set by `setup`); a unit without
## it (enemies, Lapsed or Turned soldiers, quick-match test units) never
## runs dry. The gun's size is `mag` in Weapons.TABLE; nothing else moves it.
##
## Status keys owned here: "ammo" (rounds left), "ammo_free_turn" (turn the free reload was used).

const UNLIMITED := -1
const DEFAULT_MAG := 6
const SUPPRESS_ROUNDS := 2
const RELOAD_COST := 1
const BONE_SHOT_INFECTION := 5


## True when `u` has a magazine to run dry.
static func tracked(u: Unit) -> bool:
	return u != null and u.status.has("ammo") and not u.ai_controlled


## Rounds left, or UNLIMITED.
static func rounds(u: Unit) -> int:
	return int(u.status["ammo"]) if tracked(u) else UNLIMITED


static func can_fire(u: Unit) -> bool:
	return not tracked(u) or int(u.status["ammo"]) > 0 or Kit.awake(u, "bone_magazine")


## Full magazine size right now: the gun's own plus everything that adds rounds.
static func mag_size(u: Unit) -> int:
	return maxi(1, Weapons.mag_of(u))


## Gives a mission soldier a full magazine. Call after gear is stamped.
## Enemies stay unlimited.
static func setup(u: Unit) -> void:
	if u.team != Types.Team.PLAYER or not UnitData.SOLDIERS.has(u.kind):
		return
	u.status["ammo"] = mag_size(u)


## Sets the magazine to its (possibly new) full size.
static func refill(u: Unit) -> void:
	if tracked(u):
		u.status["ammo"] = mag_size(u)


## Bone Magazine: a shot from an empty magazine is paid for in Infection.
static func bone_shot(s: GameState, u: Unit) -> void:
	u.status.erase("k_bone_shot")
	if tracked(u) and int(u.status["ammo"]) <= 0 and Kit.awake(u, "bone_magazine"):
		u.status["k_bone_shot"] = true   # Kit.shot_damage reads it
		Infection.strain(s, u, BONE_SHOT_INFECTION)
		s.emit({"type": "perk", "unit": u.id, "perk": "bone_magazine"})


## Spends `n` rounds (never below 0). Returns the rounds actually spent.
static func spend(u: Unit, n: int = 1) -> int:
	if not tracked(u):
		return 0
	var had := int(u.status["ammo"])
	u.status["ammo"] = maxi(0, had - n)
	return had - int(u.status["ammo"])


## A kill that hands a round back (Close quarters), up to a full magazine.
static func give(u: Unit, n: int = 1) -> int:
	if not tracked(u):
		return 0
	var had := int(u.status["ammo"])
	u.status["ammo"] = mini(mag_size(u), had + n)
	return int(u.status["ammo"]) - had


## Rounds a Suppress spends.
static func suppress_rounds(_u: Unit) -> int:
	return SUPPRESS_ROUNDS


## True when the next Reload costs no action (Speed loader, once a turn).
static func reload_is_free(s: GameState, u: Unit) -> bool:
	return GearFx.free_reload(u) and int(u.status.get("ammo_free_turn", -1)) != s.turn


## "" if `u` may reload now, else why not.
static func reload_error(s: GameState, u: Unit) -> String:
	if not tracked(u):
		return "No magazine"
	if int(u.status["ammo"]) >= mag_size(u):
		return "Magazine is full"
	return ""


## A reload given for nothing (Field surgeon, overclocks): refills the magazine and runs
## every reload hook, costing no action.
static func free_reload(s: GameState, u: Unit, why: String) -> void:
	if not tracked(u) or rounds(u) >= mag_size(u):
		return
	var had := int(u.status["ammo"])
	refill(u)
	s.emit({"type": "reload", "unit": u.id, "ammo": int(u.status["ammo"]), "mag": mag_size(u), "had": had, "free": true, "why": why})
	GearFx.after_reload(s, u, had)


static func apply_reload(s: GameState, u: Unit) -> void:
	var free := reload_is_free(s, u)
	if free:
		u.status["ammo_free_turn"] = s.turn
	if not free:
		u.actions_left = maxi(0, u.actions_left - RELOAD_COST)
	var had := int(u.status["ammo"])
	refill(u)
	s.emit({"type": "reload", "unit": u.id, "ammo": int(u.status["ammo"]), "mag": mag_size(u), "had": had, "free": free})
	GearFx.after_reload(s, u, had)

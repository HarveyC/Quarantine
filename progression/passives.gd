class_name Passives
extends RefCounted
## Class passives, always on. OWNER: progression workstream. Kit runs them; this file is only data.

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


static func of(kind: String) -> Dictionary:
	return PASSIVES.get(kind, {})

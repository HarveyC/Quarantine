extends TestCase
## The line-art scenes behind the run's screens (tools/gen_scenes.py): every event has one.

const SceneArt := preload("res://ui/scene_art.gd")


func test_every_event_has_a_scene() -> void:
	for id in EventData.EVENTS:
		assert_true(SceneArt.has(id), "assets/scenes/%s.png" % id)


func test_the_other_screens_have_scenes() -> void:
	for id in ["depot", "hospital", "run_lost", "run_won", "last_broadcast", "source_signal"]:
		assert_true(SceneArt.has(id), "assets/scenes/%s.png" % id)

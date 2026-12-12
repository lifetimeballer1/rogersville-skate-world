extends Node3D
## Minimal Godot player proof: WASD/arrows move, gravity falls, a downward
## raycast snaps to the ground body. The shipped game would instance the
## Blender GLB, build StaticBody3D collision from its terrain/building
## meshes, and swap the box for the skate/bike/car rigs ported from web/game.js.

var speed := 8.0
var vy := 0.0
var frames := 0
var landed := false

@onready var player: Node3D = $Player


func _ready() -> void:
	print("PROTO_OK ready, player at ", player.position)
	get_tree().create_timer(3.0).timeout.connect(get_tree().quit)


func _physics_process(delta: float) -> void:
	frames += 1
	var dir := Vector3.ZERO
	if Input.is_action_pressed("ui_right"):
		dir.x += 1.0
	if Input.is_action_pressed("ui_left"):
		dir.x -= 1.0
	if Input.is_action_pressed("ui_up"):
		dir.z -= 1.0
	if Input.is_action_pressed("ui_down"):
		dir.z += 1.0
	player.position += dir.normalized() * speed * delta

	# Ground snap: raycast down from above the player onto real collision.
	var from := player.position + Vector3(0.0, 3.0, 0.0)
	var to := player.position + Vector3(0.0, -3.0, 0.0)
	var query := PhysicsRayQueryParameters3D.create(from, to)
	query.collide_with_bodies = true
	var space := get_world_3d().direct_space_state
	var hit := space.intersect_ray(query)
	if not hit.is_empty():
		vy = 0.0
		player.position.y = hit["position"].y
		if not landed:
			landed = true
			print("PROTO_LANDED at y=", player.position.y, " frame=", frames)
	else:
		vy -= 20.0 * delta
		player.position.y += vy * delta

	if frames % 60 == 0:
		print("PROTO_TICK frame=", frames, " pos=", player.position)

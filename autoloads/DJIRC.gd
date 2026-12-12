extends Node

var udp := PacketPeerUDP.new()
var sticks := [0.0, 0.0, 0.0, 0.0]
var last_msec := -100000
var csc_msec := -1


func _ready() -> void:
	var _err = udp.listen(9777, "127.0.0.1")


func _physics_process(_delta: float) -> void:
	while udp.get_available_packet_count() > 0:
		var p := udp.get_packet().get_string_from_utf8().split(",")
		if p.size() == 4:
			for i in range(4):
				sticks[i] = float(p[i])
			last_msec = OS.get_ticks_msec()


func active() -> bool:
	return OS.get_ticks_msec() - last_msec < 300


func csc_held() -> bool:
	var down: bool = sticks[0] < -0.85 and sticks[3] < -0.85 and abs(sticks[1]) > 0.85 and abs(sticks[2]) > 0.85
	if not down:
		csc_msec = -1
		return false
	if csc_msec < 0:
		csc_msec = OS.get_ticks_msec()
	return OS.get_ticks_msec() - csc_msec > 600

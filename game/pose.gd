extends RefCounted

const Art := preload("res://game/fort_art.gd")
var hips := []
var knees := []
var arms := []
var elbows := []

func _init(root):
	for s in [-1,1]:
		var hip = Art.new().segment(root,0)
		hip.position = Vector3(s*0.121,0.866,0)
		var knee = Art.new().segment(hip,1)
		knee.position.y = -0.432
		var arm = Art.new().segment(root,2)
		arm.position = Vector3(s*0.289,1.428,0)
		var elbow = Art.new().segment(arm,3)
		elbow.position.y = -0.303
		hips.append(hip)
		knees.append(knee)
		arms.append(arm)
		elbows.append(elbow)

func animate(time,amount,attack,guard,bow,weapon):
	for i in 2:
		var s := -1 if i==0 else 1
		var stride: float = s*sin(time)*amount
		var flex: float = maxf(0,s*cos(time))*amount
		hips[i].rotation = Vector3(0.06+stride*0.55+flex*0.3,0,s*0.04)
		knees[i].rotation.x = -0.11-flex*0.82
		arms[i].rotation = Vector3(-stride*0.45,0,s*0.15)
		elbows[i].rotation.x = 0.52+amount*0.35
	if guard:
		arms[0].rotation.x = 0.91
		elbows[0].rotation.x = 1.41
	if bow:
		arms[1].rotation = Vector3(1.32,0.23,0)
		elbows[1].rotation.x = 0.25
		arms[0].rotation = Vector3(0.64,-0.68,-0.1)
		elbows[0].rotation.x = 1.87
	elif attack>0:
		arms[1].rotation = Vector3(0.52+attack,0.5-attack*1.1,0.48)
		elbows[1].rotation.x = 0.43+attack*0.74
	else:
		arms[1].rotation.x = 0.25-stride_for_weapon(time,amount)
		elbows[1].rotation.x = 0.99
	weapon.position = arms[1].transform*(elbows[1].transform*Vector3(0,-0.305,0))

func stride_for_weapon(time,amount):
	return sin(time)*amount*0.22

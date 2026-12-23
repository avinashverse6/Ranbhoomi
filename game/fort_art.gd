extends RefCounted

# Batch vertex-coloured pieces into a single surface per static set or moving outfit.
var triangles := SurfaceTool.new()
var frame := Transform3D.IDENTITY
var cube := BoxMesh.new()
var drum := CylinderMesh.new()
var globe := SphereMesh.new()
var peak := CylinderMesh.new()

func _init():
	triangles.begin(Mesh.PRIMITIVE_TRIANGLES)
	drum.radial_segments = 10
	drum.rings = 0
	drum.height = 1
	globe.radial_segments = 10
	globe.rings = 4
	peak.radial_segments = 7
	peak.rings = 0
	peak.height = 1
	peak.top_radius = 0

func piece(mesh: PrimitiveMesh, pos: Vector3, size: Vector3, color: String, tilt := 0.0):
	var transform := frame * Transform3D(Basis(Vector3.FORWARD,tilt).scaled_local(size),pos)
	var normals := transform.basis.inverse().transposed()
	var data := mesh.get_mesh_arrays()
	triangles.set_color(Color(color))
	for index in data[Mesh.ARRAY_INDEX]:
		triangles.set_normal((normals*data[Mesh.ARRAY_NORMAL][index]).normalized())
		triangles.add_vertex(transform*data[Mesh.ARRAY_VERTEX][index])

func bake(parent: Node3D):
	var art := MeshInstance3D.new()
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 1
	art.material_override = paint
	art.mesh = triangles.commit()
	art.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(art)
	return art

func fort(parent: Node3D):
	for i in 4:
		frame = Transform3D(Basis(Vector3.UP,i*PI/2),Vector3.ZERO)
		pavilion()
		if i != 0:
			portal()
		# Long distant silhouettes stay outside the playable collision perimeter.
		for j in 6:
			var height := 21.0+sin(j*3.4+i)*6
			piece(peak,Vector3(j*20-50,height/2-2,-61),Vector3(48,height,39),"80939b" if j%2 else "687e86")
		for x in ([-13,-10,9,13] if i != 0 else []):
			piece(drum,Vector3(x,3,-23),Vector3(0.6,6,0.6),"654837")
			piece(globe,Vector3(x,6,-23),Vector3(5.8,3.8,5.4),"547347")
			piece(globe,Vector3(x+1,7,-23),Vector3(3.7,2.6,3.9),"79914a")
		# Decorative stone plinths exactly follow the existing cover.
		piece(cube,Vector3(-6,1.57,-7),Vector3(4.08,0.12,2.08),"efc683")
		for x in [-7.7,-6.0,-4.3]:
			piece(cube,Vector3(x,0.8,-7),Vector3(0.18,1.5,2.05),"ce744b")
		if i == 0:
			continue
		for x in range(-17,18,3):
			piece(cube,Vector3(x,2.3,-19.46),Vector3(0.23,0.92,0.12),"532d2b")
		piece(cube,Vector3(0,0.31,-19.44),Vector3(39,0.62,0.18),"893f32")
	# Compass rose around the last safe patch.
	for i in 16:
		frame = Transform3D(Basis(Vector3.UP,i*TAU/16),Vector3.ZERO)
		piece(cube,Vector3(0,0.015,-1.98),Vector3(0.79,0.015,0.14),"fff0c2")
		piece(cube,Vector3(0,0.014,-1.47),Vector3(0.16,0.016,0.66 if i%2 else 0.34),"ad5237")
	bake(parent)

func pavilion():
	for x in [-1.45,1.45]:
		for z in [-1.45,1.45]:
			piece(drum,Vector3(17+x,7.37,-17+z),Vector3(0.37,2.3,0.37),"ffd18a")
			piece(cube,Vector3(17+x,8.32,-17+z),Vector3(0.75,0.35,0.75),"cd764a")
	piece(cube,Vector3(17,8.6,-17),Vector3(4.9,0.3,4.9),"ffce87")
	piece(drum,Vector3(17,8.87,-17),Vector3(3.8,0.36,3.8),"964434")
	piece(globe,Vector3(17,9,-17),Vector3(3.5,2.8,3.5),"edb975")
	piece(peak,Vector3(17,10.6,-17),Vector3(0.7,1.3,0.7),"ffbc42")

func portal():
	piece(cube,Vector3(0,1.35,-19.36),Vector3(3.8,2.7,0.16),"603331")
	for side in [-1,1]:
		piece(cube,Vector3(2*side,1.45,-19.26),Vector3(0.38,2.9,0.32),"ffc17b")
		piece(cube,Vector3(side,3.14,-19.26),Vector3(2.45,0.38,0.32),"ffc17b",side*0.43)
		piece(cube,Vector3(3.5*side,2.55,-19.28),Vector3(0.82,2.25,0.12),"166073")
		piece(cube,Vector3(3.5*side,2.58,-19.18),Vector3(0.44,0.44,0.06),"ffd384",PI/4)
		for y in [0.5,1.7]:
			piece(cube,Vector3(side*0.94,y,-19.24),Vector3(1.7,0.14,0.1),"c5914e")

func band(y: float,h: float,lower: Vector2,upper: Vector2,tint: String):
	var profile := CylinderMesh.new()
	profile.radial_segments = 10
	profile.rings = 0
	profile.height = 1
	profile.bottom_radius = lower.x*0.5
	profile.top_radius = upper.x*0.5
	piece(profile,Vector3(0,y,0),Vector3(1,h,lower.y/lower.x),tint)

func outfit(parent: Node3D, ally: bool, choice := 0):
	var cloth: String = ["104e64","503477","1e6747"][choice] if ally else ["822746","9d442a","653456"][choice]
	var wrap: String = ["fa731b","f3dbc2","e64926"][choice] if ally else ["342034","bb5432","563459"][choice]
	var skin := "af643f"
	globe.radial_segments = 8
	globe.rings = 3
	# Flared tunic and tapered cuirass with overlapping waist lamellae.
	band(0.87,0.36,Vector2(0.54,0.39),Vector2(0.37,0.27),cloth)
	band(0.71,0.034,Vector2(0.56,0.4),Vector2(0.55,0.4),"e9ae53")
	band(1.25,0.43,Vector2(0.35,0.25),Vector2(0.56,0.36),cloth)
	for i in 3:
		var width := 0.398+0.028*i
		band(1.1+i*0.074,0.079,Vector2(width,0.28),Vector2(width+0.028,0.31),"36475a" if i%2 else "4d5861")
	band(1.04,0.1,Vector2(0.41,0.31),Vector2(0.41,0.31),wrap)
	band(1.0,0.045,Vector2(0.425,0.32),Vector2(0.425,0.32),"663521")
	piece(globe,Vector3(0,1.45,0),Vector3(0.56,0.17,0.36),cloth)
	piece(drum,Vector3(0,1.54,0),Vector3(0.17,0.16,0.16),skin)
	band(1.51,0.055,Vector2(0.26,0.22),Vector2(0.23,0.18),"e7ad57")
	for s in [-1,1]:
		piece(cube,Vector3(0,1.282,s*0.169),Vector3(0.085,0.58,0.034),"ac602d",0.76)
		piece(cube,Vector3(0,1.282,s*0.19),Vector3(0.042,0.58,0.016),"ffc068",0.76)
		piece(globe,Vector3(0.274*s,1.448,0),Vector3(0.245,0.215,0.33),"a46636")
		piece(drum,Vector3(0.282*s,1.411,0),Vector3(0.242,0.045,0.326),"eeb968",0.14*s)
		piece(globe,Vector3(0.175*s,1.01,-0.101),Vector3(0.06,0.07,0.04),"ffc96d")
	# Face looks down local -Z. The folded headwrap has a contrasting pin.
	piece(globe,Vector3(0,1.68,-0.015),Vector3(0.27,0.34,0.28),skin)
	piece(globe,Vector3(0,1.645,-0.151),Vector3(0.044,0.067,0.046),"c47a4e")
	for s in [-1,1]:
		piece(globe,Vector3(s*0.13,1.665,-0.01),Vector3(0.045,0.09,0.055),skin)
		piece(cube,Vector3(s*0.052,1.697,-0.146),Vector3(0.066,0.013,0.014),"382525",-0.16*s)
		piece(cube,Vector3(s*0.05,1.67,-0.148),Vector3(0.044,0.017,0.012),"f7e8d3")
		piece(cube,Vector3(s*0.049,1.67,-0.155),Vector3(0.018,0.019,0.01),"251d23")
		piece(globe,Vector3(s*0.139,1.626,-0.018),Vector3(0.021,0.045,0.026),"ffbc51")
		if choice != 1:
			piece(cube,Vector3(0.032*s,1.608,-0.142),Vector3(0.074,0.022,0.021),"352331",0.22*s)
	piece(cube,Vector3(0,1.59,-0.131),Vector3(0.062,0.012,0.02),"602e2d")
	piece(globe,Vector3(0,1.829,0),Vector3(0.361,0.213,0.38),wrap)
	for i in 3:
		piece(drum,Vector3(0,1.756+i*0.045,0),Vector3(0.358-i*0.01,0.055,0.392-i*0.009),wrap if i!=1 else "cd8b48",0.16 if i==1 else -0.14)
	piece(globe,Vector3(0,1.796,-0.199),Vector3(0.058,0.078,0.03),"ffe48b")
	piece(globe,Vector3(-0.109,1.748,0.15),Vector3(0.123,0.122,0.128),wrap)
	for i in 2:
		piece(cube,Vector3(-0.126-i*0.067,1.5-i*0.09,0.216),Vector3(0.069,0.48+i*0.14,0.027),wrap,-0.12-i*0.15)
	if choice==1:
		piece(globe,Vector3(0,1.285,0.212),Vector3(0.395,0.395,0.095),"a87542")
		piece(globe,Vector3(0,1.285,0.245),Vector3(0.307,0.307,0.072),"45375e")
	if choice==2:
		piece(peak,Vector3(0.095,1.961,0),Vector3(0.065,0.24,0.092),"f8cb7a",0.34)
	return bake(parent)

func segment(parent: Node3D,section: int):
	globe.radial_segments = 7
	globe.rings = 2
	match section:
		0:
			piece(globe,Vector3(0,-0.19,0),Vector3(0.23,0.52,0.234),"34334a")
			piece(drum,Vector3(0,-0.36,0),Vector3(0.168,0.115,0.176),"5a4150")
		1:
			piece(globe,Vector3(0,-0.148,0),Vector3(0.176,0.412,0.188),"613928")
			piece(drum,Vector3(0,-0.092,0),Vector3(0.185,0.048,0.193),"bd804b")
			piece(drum,Vector3(0,-0.31,0),Vector3(0.134,0.118,0.145),"422a25")
			piece(globe,Vector3(0,-0.363,-0.062),Vector3(0.17,0.146,0.302),"412828")
		2:
			piece(globe,Vector3(0,-0.145,0),Vector3(0.164,0.374,0.181),"9e5134")
			piece(drum,Vector3(0,-0.147,0),Vector3(0.164,0.043,0.18),"da9e51")
		3:
			piece(globe,Vector3(0,-0.13,0),Vector3(0.136,0.343,0.14),"754028")
			piece(drum,Vector3(0,-0.227,0),Vector3(0.136,0.066,0.146),"edb662")
			piece(globe,Vector3(0,-0.303,0),Vector3(0.127,0.157,0.135),"b36b49")
	return bake(parent)

func village(arena, battle):
	# All solid props supply the same footprint to physics and navigation.
	arena.box(arena,Vector3(0,-0.25,-33),Vector3(42,0.5,24),"a4ae5c",true)
	arena.box(arena,Vector3(0,1,-45),Vector3(42,2,1),"a57248",true)
	for side in [-1,1]:
		arena.box(arena,Vector3(20*side,1,-32),Vector3(1,2,25),"99613c",true)
		piece(cube,Vector3(11.5*side,0.01,-31),Vector3(13,0.015,8),"98703e")
		peak.radial_segments = 4
		for row in 10:
			for stalk in 16:
				var p := Vector3((6+row*1.2+0.09*sin(stalk))*side,0.19,-34.6+0.47*stalk)
				piece(peak,p,Vector3(0.85,0.69+0.17*sin(row*3+stalk),0.76),"d5bd50" if (row+stalk)%3 else "a3b342",0.14*side)
		for z in [-25,-39]:
			var home := Vector3(11*side,0,z)
			cover(arena,battle,home,Vector3(5,3,4),"ffd189")
			for face in [-1,1]:
				for pane in [-1,1]:
					piece(cube,home+Vector3(pane*0.73,1.68,face*2.06),Vector3(0.12,1.26,0.1),"713a27")
				piece(cube,home+Vector3(0,1.10,face*2.09),Vector3(1.72,0.14,0.24),"af5939")
				piece(cube,home+Vector3(0,2.29,face*2.09),Vector3(1.78,0.13,0.27),"b4633a")
				piece(cube,home+Vector3(0,1.67,face*2.06),Vector3(0.07,1.2,0.08),"bc884a")
			for slope in [-1,1]:
				piece(cube,home+Vector3(1.5*slope,3.5,0),Vector3(3.5,0.25,5),"ac472a",slope*0.45)
			piece(cube,home+Vector3(-2.52*side,1,0),Vector3(0.1,2,1.45),"5d3d32")
			for face in [-1,1]:
				piece(cube,home+Vector3(0,1.7,face*2.02),Vector3(1.3,0.95,0.08),"2e5054")
		for z in [-24,-36,-42]:
			var tree := Vector3(17*side,0,z)
			cover(arena,battle,tree,Vector3(0.8,3.5,0.8),"67402b")
			piece(globe,tree+Vector3(0,4,0),Vector3(5,3,4),"467047")
			piece(globe,tree+Vector3(1,5,0),Vector3(3,2.5,3),"749747")
		cover(arena,battle,Vector3(5*side,0,-34),Vector3(2,1.1,2),"997146")
		cover(arena,battle,Vector3(5*side,0,-26),Vector3(2,1.8,2),"ad784d")
		battle.drop(Vector3(3*side,0,-29),"Spear" if side>0 else "Armour")
		battle.drop(Vector3(6*side,0,-39),"Khanda" if side>0 else "Salve")
	arena.box(arena,Vector3(0,0.009,-32),Vector3(5,0.012,24),"dcb579")
	piece(cube,Vector3(0,0.018,-36),Vector3(31,0.006,1.5),"4098a8")
	for i in 8:
		piece(cube,Vector3(0,0.024,-37.05+0.30*i),Vector3(4,0.006,0.27),"84593d")
	for i in 10:
		piece(peak,Vector3(i*7-31,-0.2,-51),Vector3(16,13+i%4,12),"84904a")
	bake(arena)

func cover(arena,battle,foot: Vector3,size: Vector3,tint: String):
	arena.box(arena,foot+Vector3.UP*size.y/2,size,tint,true)
	battle.block(foot,size)

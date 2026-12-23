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

func outfit(parent: Node3D, ally: bool, choice := 0):
	var cloth: String = ["155164","514290","347047"][choice] if ally else "852938"
	var wrap: String = ["f9691d","f6dfa3","e7493b"][choice] if ally else "38283a"
	if ally and choice == 1:
		piece(cube,Vector3(0,1.26,0.285),Vector3(0.65,0.65,0.12),"644295")
	elif ally and choice == 2:
		piece(drum,Vector3(0,1.87,0),Vector3(0.64,0.09,0.62),"e9ae50")
	piece(drum,Vector3(0,1.1,0),Vector3(0.72,0.77,0.54),cloth)
	piece(drum,Vector3(0,0.78,0),Vector3(0.82,0.35,0.62),cloth)
	piece(drum,Vector3(0,0.63,0),Vector3(0.84,0.055,0.63),"efb451")
	piece(drum,Vector3(0,0.95,0),Vector3(0.79,0.16,0.6),"e6a542")
	piece(drum,Vector3(0,1.62,0),Vector3(0.43,0.43,0.42),"995431")
	piece(globe,Vector3(0,1.85,0),Vector3(0.57,0.32,0.56),wrap)
	piece(drum,Vector3(0,1.8,0),Vector3(0.59,0.105,0.58),wrap,0.14)
	piece(cube,Vector3(0,1.82,-0.29),Vector3(0.11,0.11,0.05),"ffcd5f",PI/4)
	piece(cube,Vector3(-0.15,1.52,0.28),Vector3(0.14,0.62,0.11),wrap,0.17)
	for side in [-1,1]:
		piece(globe,Vector3(0.4*side,1.39,0),Vector3(0.36,0.28,0.5),"bc814b")
		piece(drum,Vector3(0.44*side,1.15,0),Vector3(0.22,0.45,0.25),"995431")
		piece(drum,Vector3(0.44*side,1.03,0),Vector3(0.25,0.13,0.26),"e6a542")
		piece(cube,Vector3(0,1.22,0.27*side),Vector3(0.13,0.63,0.065),"efa946",0.8)

	return bake(parent)

func village(arena, battle):
	# All solid props supply the same footprint to physics and navigation.
	arena.box(arena,Vector3(0,-0.25,-33),Vector3(42,0.5,24),"a4ae5c",true)
	arena.box(arena,Vector3(0,1,-45),Vector3(42,2,1),"a57248",true)
	for side in [-1,1]:
		arena.box(arena,Vector3(20*side,1,-32),Vector3(1,2,25),"99613c",true)
		piece(cube,Vector3(11.5*side,0.01,-31),Vector3(13,0.015,8),"98703e")
		for row in 10:
			piece(cube,Vector3((6+row*1.2)*side,0.18,-31),Vector3(0.68,0.35,7.4),"d5bd50" if row%2 else "b9c74e")
		for z in [-25,-39]:
			var home := Vector3(11*side,0,z)
			cover(arena,battle,home,Vector3(5,3,4),"ffd189")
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
	piece(cube,Vector3(0,0.009,-32),Vector3(5,0.012,24),"dcb579")
	piece(cube,Vector3(0,0.018,-36),Vector3(31,0.006,1.5),"4098a8")
	for i in 8:
		piece(cube,Vector3(0,0.024,-37.05+0.30*i),Vector3(4,0.006,0.27),"84593d")
	for i in 10:
		piece(peak,Vector3(i*7-31,-0.2,-51),Vector3(16,13+i%4,12),"84904a")
	bake(arena)

func cover(arena,battle,foot: Vector3,size: Vector3,tint: String):
	arena.box(arena,foot+Vector3.UP*size.y/2,size,tint,true)
	battle.block(foot,size)

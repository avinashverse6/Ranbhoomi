extends RefCounted

const SIZE := 128
var tiles := {}

func tile(kind: String):
	if tiles.has(kind):
		return tiles[kind]
	var data := Image.create(SIZE,SIZE,false,Image.FORMAT_RGB8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 31415
	var rock := FastNoiseLite.new()
	rock.seed = 93
	rock.frequency = 0.048
	for y in SIZE:
		for x in SIZE:
			var n := rock.get_noise_2d(x,y)
			var grain := rng.randf_range(-0.065,0.065)
			var v := 0.89+n*0.24+grain
			if kind == "brick":
				var row := y>>4
				var col := (x+16*(row%2))%128
				v += sin(row*19+(col>>5)*9)*0.07
				if y%16==0 or col%32==0:
					v = 0.54+grain
				elif y%16==1 or col%32==1:
					v = 1.0
			elif kind == "grass":
				v += 0.12*rock.get_noise_2d(x*3.2,y*3.2)+grain
			elif absf(n)>0.56:
				v -= 0.1
			data.set_pixel(x,y,Color(v,v,v))
	data.generate_mipmaps()
	tiles[kind] = ImageTexture.create_from_image(data)
	return tiles[kind]

func surface(paint: StandardMaterial3D,tint: String):
	var kind := ""
	if tint in ["ae543b","914430","975338","99613c","a57248","ad784d","bd6947"]:
		kind = "brick"
	elif tint in ["deb678","ffd189","997146","dcb579"]:
		kind = "earth"
	elif tint=="a4ae5c":
		kind = "grass"
	if not kind.is_empty():
		paint.albedo_texture = tile(kind)
		paint.uv1_triplanar = true
		paint.uv1_world_triplanar = true
		paint.uv1_scale = Vector3.ONE*(0.37 if kind=="brick" else 0.22)
		paint.roughness = 1

func dressing(root):
	var art = preload("res://game/fort_art.gd").new()
	art.globe.radial_segments = 7
	art.globe.rings = 2
	art.peak.radial_segments = 4
	var rng := RandomNumberGenerator.new()
	rng.seed = 4251
	# Broken ridgelines and sandstone ledges beyond the playable boundary.
	for i in 55:
		var a := TAU*i/55
		var p := Vector3(cos(a)*39,-1,sin(a)*51-12)
		var high := rng.randf_range(9,25)
		if p.z < -35:
			p.z -= 6
		art.piece(art.globe,p,Vector3(17,high,15),["5b7953","80915d","827554"][i%3],rng.randf_range(-0.4,0.4))
	for s in [-1,1]:
		for z in [-24,-36,-42]:
			var tree := Vector3(17*s,0,z)
			for i in 6:
				var ang := i*TAU/6
				var crown := tree+Vector3(cos(ang)*1.6,rng.randf_range(3.2,5.2),sin(ang)*1.55)
				art.piece(art.globe,crown,Vector3(2.3,1.9,2.35),["345839","678038","8f9a41"][i%3])
			for i in 2:
				art.piece(art.drum,tree+Vector3(0.5-i,2.65,0),Vector3(0.23,2.7,0.24),"68412b",0.55-i*1.1)
		for i in 115:
			var p := Vector3(s*rng.randf_range(2.6,4.8),0.04,rng.randf_range(-43,-21))
			if absf(p.z+36)<1:
				continue
			if i%4==0:
				art.piece(art.globe,p,Vector3(0.36,0.15,0.31),"ab865b")
			else:
				for stem in [-1,1]:
					art.piece(art.peak,p,Vector3(0.10,rng.randf_range(0.21,0.57),0.08),"757e31" if stem>0 else "97a040",stem*rng.randf_range(0.1,0.65))
		for i in 90:
			var p := Vector3(s*rng.randf_range(5.3,17.4),0.39,rng.randf_range(-34.5,-27.5))
			art.piece(art.peak,p,Vector3(0.19,0.53,0.19),"ebbc55",0.16)
	for i in 115:
		var pos := Vector3(rng.randf_range(-2.3,2.3),0.017,rng.randf_range(-43,-21))
		if absf(pos.z+36)>1.25:
			art.piece(art.cube,pos,Vector3(rng.randf_range(0.06,0.49),0.004,rng.randf_range(0.04,0.18)),["c6975e","edc98e","d5a369"][i%3])
	art.bake(root)

# Original collision shapes stay put. Only the box visuals are instanced.
func batch(root: Node3D, groups: Dictionary):
	for tint in groups:
		var originals = groups[tint]
		if originals.size()<3:
			continue
		var instances := MultiMesh.new()
		instances.transform_format = MultiMesh.TRANSFORM_3D
		var unit := BoxMesh.new()
		unit.material = originals[0].material_override
		instances.mesh = unit
		instances.instance_count = originals.size()
		for i in originals.size():
			var visual = originals[i]
			var pose: Transform3D = root.global_transform.affine_inverse()*visual.global_transform
			pose.basis = pose.basis.scaled_local(visual.mesh.size)
			instances.set_instance_transform(i,pose)
			visual.hide()
		var cluster := MultiMeshInstance3D.new()
		cluster.multimesh = instances
		cluster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(cluster)
	groups.clear()

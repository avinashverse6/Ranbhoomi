extends AudioStreamPlayer

var bank := {}

func _ready():
	max_polyphony = 4
	# Original short decaying tones generated once at startup.
	for spec in [["pickup",620,910,0.15],["swing",250,65,0.13],["hit",138,45,0.16],["guard",1100,700,0.11],["roll",110,55,0.18]]:
		var clip := AudioStreamWAV.new()
		clip.mix_rate = 22050
		clip.format = AudioStreamWAV.FORMAT_16_BITS
		var samples := int(clip.mix_rate*spec[3])
		var bytes := PackedByteArray()
		bytes.resize(samples*2)
		var phase := 0.0
		for i in samples:
			var p := float(i)/samples
			phase += TAU*lerpf(spec[1],spec[2],p)/clip.mix_rate
			var level := minf(1,p*25)*(1-p)*(1-p)
			bytes.encode_s16(i*2,int(12500*level*(sin(phase)+0.28*sin(phase*2.04))))
		clip.data = bytes
		bank[spec[0]] = clip

func cue(key,level):
	if level > 0 and bank.has(key):
		stream = bank[key]
		volume_db = linear_to_db(level/100.0)
		play()

func _exit_tree():
	stop()

var music := AudioStreamPlayer.new()

func soundtrack():
	# Original 16-beat melody with an alternating drone and muted pulse.
	add_child(music)
	var track := AudioStreamWAV.new()
	track.format = AudioStreamWAV.FORMAT_16_BITS
	track.mix_rate = 12000
	track.loop_mode = AudioStreamWAV.LOOP_FORWARD
	var notes := [220,330,440,392,330,294,262,220,196,220,294,330,392,330,262,196]
	var bytes := PackedByteArray()
	var beat := 6000
	track.loop_end = beat*notes.size()
	bytes.resize(track.loop_end*2)
	for n in notes.size():
		for j in beat:
			var t := float(j)/track.mix_rate
			var f: int = notes[n]
			var env := minf(1,t*70)*pow(1-t*2,2)
			var pluck := sin(TAU*t*f)+0.21*sin(TAU*t*f*2)
			var drum := sin(TAU*t*(96-54*t))*exp(-t*18) if n%2 == 0 else 0.0
			var drone := sin(TAU*t*(110 if n<8 else 98))
			bytes.encode_s16((n*beat+j)*2,int(7900*env*(pluck+drum+0.28*drone)))
	track.data = bytes
	music.stream = track

func set_music(percent):
	if AudioServer.get_driver_name() == "Dummy":
		return
	if percent == 0:
		music.stop()
		return
	music.volume_db = linear_to_db(percent/100.0)
	if not music.playing:
		music.play()

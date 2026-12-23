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

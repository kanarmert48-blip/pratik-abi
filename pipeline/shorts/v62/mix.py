import json, subprocess, numpy as np, soundfile as sf
MK = json.load(open('/home/claude/s62/marks.json'))
T = MK['total']
v, sr = sf.read('/home/claude/s62/voice.wav')
# geri sayım tıkları (anlamlı efekt): 3 yumuşak tık
n = len(v); tk = np.zeros(n)
rng = np.random.default_rng(1)
for k in range(3):
    i = int((8.72 + k * 1.0) * sr)
    L = int(0.035 * sr)
    burst = rng.normal(0, 1, L) * np.exp(-np.linspace(0, 9, L))
    burst = np.convolve(burst, np.ones(6) / 6, 'same')
    tk[i:i + L] += burst * (0.10 if k < 2 else 0.14)
sf.write('/home/claude/s62/tick.wav', tk, sr)
fc = (f"[1:a]aresample=48000,atrim=0:{T:.2f},asetpts=N/SR/TB,volume=0.28,afade=t=in:d=0.4,afade=t=out:st={T - 1.2:.2f}:d=1.2[mus];"
      f"[0:a]aresample=48000,volume=4dB,asplit=2[vo][sc];"
      f"[mus][sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=500[duck];"
      f"[2:a]aresample=48000[tk];"
      f"[vo][duck][tk]amix=inputs=3:normalize=0:duration=first,apad=pad_dur=2,atrim=0:{T:.3f}[out]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/home/claude/s62/voice.wav', '-stream_loop', '-1', '-i', '/home/claude/s62/muzik.wav',
                '-i', '/home/claude/s62/tick.wav', '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '2', '/home/claude/s62/mix_raw.wav'], check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', '/home/claude/s62/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
js = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/home/claude/s62/mix_raw.wav', '-af',
                f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,apad=pad_dur=2,atrim=0:{T:.3f}",
                '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '/home/claude/s62/mix.m4a'], check=True)
print('mix ok', js['input_i'])

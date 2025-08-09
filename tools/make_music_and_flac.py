# tools/make_music_and_flac.py
import wave, math, os, shutil, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MUSIC = ROOT / "assets" / "music"
MUSIC.mkdir(parents=True, exist_ok=True)
sr = 22050; length_sec = 24.0; fade_sec = 1.0; nframes = int(sr * length_sec)
def triangle_wave(phase): return 4*abs(phase-0.5)-1
def note(freq, t): x = (t*freq) % 1.0; return triangle_wave(x)
def envelope(t, total_len): a = min(1.0, t / fade_sec); out = min(1.0, (total_len - t) / fade_sec); return max(0.0, min(1.0, a*out))
chords = [[220.00,277.18,329.63],[196.00,246.94,293.66],[164.81,207.65,246.94],[174.61,220.00,261.63]]
bpm = 96.0; beat = 60.0/bpm; bar = beat*4
wav_path = MUSIC / "intro.wav"
with wave.open(str(wav_path), "w") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
    for i in range(nframes):
        t = i / sr; bar_i = int((t // bar) % len(chords)); chord = chords[bar_i]
        sixteenth = int((t / (beat/2)) % 6); freq = chord[sixteenth % len(chord)]
        bass = 0.22 * note(chord[0]/2, t) * envelope(t, length_sec)
        arp = 0.34 * note(freq, t) * envelope(t % (beat/2), beat/2) * envelope(t, length_sec)
        pad = 0.10 * (note(chord[1], t*0.5) + note(chord[2], t*0.5)) * envelope(t, length_sec)
        L = max(-1,min(1, bass + arp + pad)); R = max(-1,min(1, bass + arp + pad*0.9))
        wf.writeframesraw(int(L*32767).to_bytes(2,"little",signed=True)+int(R*32767).to_bytes(2,"little",signed=True))
flac_path = MUSIC / "intro.flac"
ffmpeg = shutil.which("ffmpeg") or shutil.which("ffmpeg.exe")
if ffmpeg:
    try:
        subprocess.check_call([ffmpeg, "-y", "-i", str(wav_path), "-compression_level", "5", str(flac_path)])
        try: os.remove(wav_path)
        except: pass
        print("Created intro.flac (and removed intro.wav).")
    except Exception as e:
        print("ffmpeg conversion failed:", e); print("Keeping WAV. Game will still run; it prefers FLAC if present.")
else:
    print("ffmpeg not found. Keeping WAV. Install ffmpeg and re-run to create FLAC.")

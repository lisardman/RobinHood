[![Build Windows EXE](https://github.com/<ditt-användarnamn>/PygameRobinHood/actions/workflows/windows-build.yml/badge.svg)](https://github.com/<ditt-användarnamn>/PygameRobinHood/actions/workflows/windows-build.yml)

# Robin Hood — Pygame (v13)

Pygame-arcade med **animerat intro**, **timed mode (120s)**, **headshots**, **dash + i-frames**, **highscores**, **maskad icke-spelbar yta** och **FLAC-musik** (fallback WAV).

## Kör lokalt
```bash
pip install -r requirements.txt
python main.py
```

## Musik (FLAC först)
```bash
python tools/make_music_and_flac.py
```
Skapar `assets/music/intro.wav` och försöker konvertera till `intro.flac` via ffmpeg (om installerad). Spelet använder FLAC om den finns, annars WAV.

## Bygg Windows EXE lokalt
```powershell
.\build_windows_exe.ps1
```

## CI/CD
- **GitHub Actions** bygger automatiskt en Windows-EXE på push till `main`.
- **Release** skapas automatiskt när du pushar en tag som matchar `v*.*.*` (t.ex. `v13.0.0`) och laddar upp `RobinHood.exe`.

## Struktur
```
assets/
  sprites/   # figurer, djur, pilar, intro-frames & träd
  sfx/       # ljudeffekter (små WAV)
  music/     # intro.flac/intro.wav (skapas via tools)
tools/
  make_music_and_flac.py
.github/workflows/windows-build.yml
README.md, LICENSE, .gitignore
requirements.txt
main.py, settings.py, entities.py, ui.py
build_windows_exe.ps1
```

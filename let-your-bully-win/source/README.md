Source of `first-20s.mp4` (1920x1080, 24 fps).

- `shots20.py` (shots), `arena.py`, `toon.py`, `hero_src.py` (characters: hero, Brock, Krag): Blender via `pip install bpy==5.3.1`
- `rend.py` renders frames, `comp.py` + `final.py` do the edit and captions, `audio.py` does the sound
- Paths expect this layout: `work/` (scripts, `plan.json`), `vo/` (narration, timing), `sfx/crowd.wav`, `fonts/` (Luckiest Guy, Anton, Permanent Marker from Google Fonts)
- Narrator: Chatterbox default voice. Crowd: "Small crowd reactions" by IENBA, CC0, https://freesound.org/people/IENBA/sounds/488472. All other sounds and the music are generated in `audio.py`

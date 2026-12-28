# How the reference video is made (checked frame by frame, 30 fps)

The first 15 seconds = 450 frames. There is **no cut**: it is one camera flying through one 3D set.

## Camera (measured, one position per frame, in `cams.npz`)
| Frames | Time | Move |
|---|---|---|
| 0-16 | 0.0-0.5 s | Starts close on the right character, fast pull-back that slows down, shows the emperor |
| 17-77 | 0.6-2.6 s | Almost still, slow drift |
| 78-90 | 2.6-3.0 s | Pulls back and tilts up: the whole letter board is visible |
| 90-262 | 3.0-8.7 s | Almost still. The board and hands do the acting |
| 262-300 | 8.7-10 s | Rises and flies over the top of the wall, with motion blur |
| 300-352 | 10-11.7 s | Comes down into the hall, pushes in to the sun and the nearest person, holds |
| 353-375 | 11.8-12.5 s | Fast move back, up and sideways to a high angle on the row of people |
| 375-450 | 12.5-15 s | Almost still. The light warms up and the name plate pops up |

Lens: about 54 degrees tall field of view (vertical), always the same.

## Animation
- Board: 10 cubes in 2 rows of 5. Each cube rolls **down** a quarter turn in about 6-7 frames.
  First word: one cube every 3 frames, from frame 115. Second word: top row from frame 187, bottom row from 199, one cube per frame.
- Heads turn slowly toward whoever is being talked about (about 25-30 frames per turn).
- Emperor's hand opens, palm up, on the "but..." line (frame 205-224).
- Something new moves on screen every 1-3 seconds.

## Look
- Faceless smooth mannequins with detailed clothes (heavy folds, gold trim).
- Travertine stone, worn navy tiles, raised gold letters, warm lit curtain, dark red counter.
- Hall: navy walls, coffered ceiling with gold stars, fluted columns, window on the sea, mosaic map on the floor, hammered gold sun.
- Warm key light against dark blue. Motion blur and a little depth of field.

## Captions
Montserrat ExtraBold, white, capitals, soft shadow, about 76% down the screen, 1-4 words, hard change with the voice.

## Files
1. `python3 geo.py` builds the characters, `tex.py` the map and sky, `scene.py` the full Blender scene.
2. `full.py 0 1` renders all frames. `voice.py` and `audio.py` make the sound. `compose.py out.mp4` joins everything.
The map uses `land-50m.json` from the free `world-atlas` npm package (Natural Earth, public domain).
Needs: `pip install bpy scikit-image scipy opencv-python-headless fonttools kokoro-onnx soundfile`. The scripts use a scratch folder path at the top; change it to yours.

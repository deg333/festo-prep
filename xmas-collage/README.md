# Christmas paper-collage film (10 s, 16:9, stop-motion cut paper)

`christmas-collage.mp4` – 1280x720, 24 fps, drawn on twos (12 poses/s), stereo audio.

Everything is generated in code; nothing is a bitmap asset.

| file | role |
|---|---|
| `paper.py` | paper-piece system: procedural stocks (sugar, kraft, newsprint w/ abstract type, graph, marbled, tissue, magazine halftone, origami, foil, flocked), scissor-cut (faceted) / hand-torn (white deckle) edges, curl, edge highlight |
| `render.py` | puppet nodes (jointed, brad-fastened), multiplane camera (pan + push-in + flatten), contact shadows that grow/soften with lift, per-pose jitter, rostrum finish (lamp falloff, lens softness, exposure flicker, grain, dust) |
| `scene_set.py` | the winter set from the reference photo: waterfall, icicles, pines, hanging baubles, pearl garland, two reindeer puppets, flocked tree + gifts, foreground branches, tape and pins |
| `scene_main.py` | dove puppet -> feathers become carrier plates -> fan -> tree; gears, racks, 8 heaters, linkage arms + bells (real 2-bar linkage solved per pose), cut-paper letters, corner tape, timeline, camera, sound-event list |
| `audio.py` | music-box tune (original) + paper foley + bell jingles, all driven by the same event list/strike times as the animation |
| `make_film.py` | renders poses in parallel, writes frames, muxes with ffmpeg |
| `stills.py` | dev helper: contact sheet of chosen times |

Rebuild: `python3 make_film.py out.mp4 /path/to/frames_dir` (needs numpy, Pillow, ffmpeg; ~80 s on 4 cores).

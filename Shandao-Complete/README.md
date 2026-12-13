# shāndào 山道   /   The Red Leaf

**Six studies · 84 seconds · 2,016 frames · 24 fps · 1080 × 1920**

A train crosses an empty street. A calico watches a parcel. By the time Maomao lifts the glass to the light, the same train fits inside a vial. The leaf opens onto a mountain pass and the camera finds its way home.

## Start here

Unzip the project on your Mac. Open the extracted Shandao-Complete folder in Codex alongside your existing server instructions. The task is in CODEX.md. The ZIP, earlier kits, chat screenshots and review videos can stay out of the attachment box. The project is self-contained for rendering. Keep server details separate.

Start with reference/Storyboard.pdf. The final three pages cover the three movements of Study 06. Frame numbers start at 1 in each scene. The full-size JPEGs in reference/Detail are visual comparisons for the server proofs. The four-second reference/Loop-check.mp4 joins the end to the beginning at 00:02 in the preview.

## Cut map

| Seconds | Study | Where to look |
|---|---|---|
| 00–12 | 01 Rainbell III | Existing movie. The sun in the gate blooms into the apothecary window. |
| 12–24 | 02 The apothecary | Four hanging bundles with separate pivots. At F126, cut to the corked leaf. Train light crosses the bottle near F220. |
| 24–36 | 03 The crossing | An open carriage window with a moving village, rain, wires and bridge supports at three distances. At F160 the camera turns toward the red knot. |
| 36–48 | 04 The keeper | Rain on the approach, wisteria and lanterns. At F94 the packet reappears. The calico closes its eyes at F191–197. |
| 48–60 | 05 Afterimage | An updraft carries a folded red leaf past the street portrait. At F137, cut to Maomao. From F211 small train windows move across the glass. The bell returns. |
| 60–84 | 06 Beyond the Mountain | A vein becomes a river. Follow the train across the viaduct. Clear the roof, descend past the silk and glide into the first shot. |

Rainbell III is the approved opening master with its packed Blender source. Studies 02–05 are illustrated 2.5D sets with moving planes, atmosphere, lights, a keyed hair strand, a modeled leaf and cat eyelids. The views were composed specifically for this camera. A new character performance or reverse angle would need more drawings or a rig.

Study 06 is a modeled 3D environment. The new mountain set joins the original Rainbell geometry. The train, bridge, camera, swifts, river, ribbons, mist layers and terrain can be edited. The film uses the original stylized materials and distant scenery. In Blender use Numpad 0 for camera view. Use F12 for the authored shading. The finished light effects and music are added in the edit.

## Camera and score for Study 06

| Local frames | Lens | Action |
|---|---|---|
| 1–109 | 85 mm | Focus through the glass onto the glowing ribs. Push through the leaf. |
| 110–257 | 45 → 29.5 mm | Match the fork in the vein to the river. Pitch up from the ravine as the camera descends. |
| 258–326 | 89 mm | Hold the railway between temple roofs and pan with the train. The long view hides the drop. |
| 327–405 | 21 mm | Cut on the drum to look up from beneath the tracks. Rise above the train as the swifts scatter. |
| 406–576 | 21 → 29.5 mm | Continue over the roofs. Dip under the drying line and match Rainbell’s original position, rotation, focal length and forward motion. |

F577 is reserved for comparison with Rainbell F1. Omit it from every export. The release of the bell continues for one second under the opening of the full movie. Individual clips have short audio fades. The full film also has a light bloom at 12 seconds, a glint from the glass at 60 seconds and another at the change of scale near 64.54 seconds. Assemble from frames and the supplied soundtracks to preserve these transitions.

## Preflight

Use Python 3.9 or newer and Blender. The packed scenes were built and tested here in Blender 4.3.2. Run the proofs on the server’s own Blender version before starting the queue. Finishing needs FFmpeg with libx264 and ffprobe on the same machine as the frame copies. No external Python packages are needed for the production commands. Use a private working directory and the assigned server limits. The Blender launcher uses at most six CPU render threads. It accepts --threads 1 through 6 and --blender followed by an executable path.

```sh
# Run from the root of the extracted project
umask 077
sha256sum -c SHA256SUMS
# On macOS use shasum -a 256 -c SHA256SUMS instead
python3 render.py proof
python3 render.py detail
```

Proof renders 20 stills at 540 × 960, four samples. Detail renders five full-size frames using the production baseline of 12 samples, fixed sampling and no denoising. Compare the bottle edge, moving steel, lanterns, tiny reflected train and the bridge against reference/Detail. For a storage estimate, multiply the largest detail PNG by 1,728 new frames, then allow extra for exports and temporary files. Allow roughly 15 GB free if the largest frames are 6 MB. Use the per-study frame times in out/detail to estimate duration. CPU speed and shot complexity vary.

## Optional moving-edge test

Compare the same eight frames of the train in motion before deciding to raise the sample count. Keep the baseline if there is no visible improvement at playback speed. For Studies 02, 03, 04 or 05, substitute the study number throughout and change the starting frame to 185, 78, 159 or 241 respectively.

```sh
python3 render.py motion --study 06 --out test12
python3 render.py motion --study 06 --out test24 --samples 24
for root in test12 test24; do
  ffmpeg -n -threads 2 -framerate 24 -start_number 303 -i "$root/motion/06/%04d.png" -vf 'loop=loop=5:size=8:start=0,setpts=N/(24*TB),scale=out_color_matrix=bt709,format=yuv420p' -frames:v 48 -threads 3 -c:v libx264 -crf 15 "$root/review.mp4"
done
```

## Produce the six films and the continuous edit

```sh
python3 render.py master
python3 export.py master
```

The first command renders 02–06 sequentially. The second generates Shandao-Exports with the preserved 01 movie, five standalone clips, the continuous film, a four-second loop check, full-size proof copies when available, timings and checksums. Each movie uses H.264, yuv420p and 48 kHz AAC stereo with a fast-start index. The export script reads the original edit and checks all new frame hashes before encoding. To make a lightweight rehearsal from scratch use preview for both commands and specify another --dest folder for export.py. The standalone original 01 always retains its original size.

A per-study command such as `python3 render.py master --study 06 --samples 24` can replace the default for that entire study if needed. In this case run each study separately using its selected sample count, then use the same export command. Each fresh take should have a unique --out directory for both rendering and export and a fresh --dest for the movies. To finish elsewhere, copy the project and the complete out/master and out/detail folders including JSON files. On the finishing machine run export.py alone.

## Individual operations

Use these as alternatives to the complete export. Choose unused filenames for all output.

```sh
python3 render.py master --study 06
python3 finish.py master Mountain.mp4 --study 06
python3 verify.py Mountain.mp4 --seconds 24
# Once all five new sequences are available
python3 finish.py master Full.mp4
python3 verify.py Full.mp4 --seconds 84
python3 tools/loop_check.py Full.mp4 Check.mp4
python3 verify.py Check.mp4 --seconds 4
```

The 72-second assembly of 02–06 is available with --new-only on finish.py. For a preview check use --preview on verify.py. The loop check places the last 48 frames directly before the first 48. Watch the willow and listen at second two. A player that stops at the end of a file can add its own gap.

## Recovery and source

- Repeat a render command unchanged to resume that study. Each study has job.json, hashes.json and blender.log. In-progress frames are written as rendering.png before renaming. Avoid running two processes in the same output directory. If encoding was interrupted, preserve the partial .encoding.mp4 under a new name before resuming. Existing verified exports can be reused with an unchanged configuration.
- A fresh source build is optional. Use Blender 4.3.2 from the project root. `blender -b --factory-startup --disable-autoexec --python-exit-code 9 -P tools/mountain.py -- NewMountain.blend` builds a new finale from the original village. `blender -b --factory-startup --disable-autoexec --python-exit-code 9 -P tools/rebuild.py -- 02 rebuilt02` uses the packed illustrations to rebuild an earlier study in a new directory.
- The original village construction tools and texture maps are in source/rainbell. To use its old standalone run.py, first put a copy of Shandao-Village-V3.blend beside it. The main job uses the movie at the project root.
- The mix uses film/bridge.m4a from second 11 and film/summit.m4a from second 59. Optional sound source tools/score.py and tools/return_score.py use NumPy and SciPy to produce WAV files. The encoded tracks are included.
- Keep the kit, access details and renders private. The scripts operate on disk. They do not connect to a server or publish media.

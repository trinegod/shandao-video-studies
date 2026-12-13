# Rainbell III — single-frame server comparison

Completed December 12, 2026 (America/Phoenix). Only frame 121 was rendered; no animation was started or queued. No shared server settings were changed.

## Connection check

Tailscale was installed from the Mac App Store and authenticated to Steven's existing account. The shared `frylock-vds` machine was online. After Steven ran the supplied login command, the kit's strict-host-key, batch-mode connection check passed using the existing Shandao SSH key as `steve@100.77.5.18`. No private-key contents were read, copied, or printed. SSH configuration was not edited.

Verified workspace: `/home/steve/renders`. Blender: **4.5.17 LTS**. CPU model reported by the VM: AMD EPYC 7282. The account's inherited cgroup limits were **six CPU equivalents**, **24 GiB RAM**, **zero swap**, and **512 tasks (processes and threads combined)**. The VM's larger visible CPU count was not used to bypass the account quota.

The user's manual login succeeded; an independent confirmation of the server fingerprint with Nicholas and a personal password change were not observed by the agent. Remote desktop and remote Codex sign-in were outside this test.

## Render test

Ran the supplied, checksum-verified `/bin/bash mac-test.sh proof` exactly once from the original Mac kit. Only the packed blend, `run.py`, `tools/cycles.py`, and checksum list were uploaded.

| Setting or result | Observed |
|---|---|
| Frame | 121 only |
| Renderer | Cycles CPU |
| Threads | 6 |
| Resolution | 1080 × 1920 |
| Samples | 12; denoising disabled by supplied script |
| Packed maps | 6 |
| Frame render-and-save call | 12.636 seconds |
| Blender subprocess wall time | 13.541 seconds; excludes upload/download |
| PNG size | 6,233,367 bytes |
| Blender internal peak memory reported | 466.44 M |
| Account memory high-water mark after run | 1,183,670,272 bytes ≈ 1.10 GiB |
| Memory-limit / OOM / OOM-kill events | 0 / 0 / 0 |
| Active Blender processes after completion | 0 |

Account memory includes its other processes and is not isolated Blender RSS. The observed peak is far below the cap; memory across the full timeline remains untested.

The script's payload checksums and downloaded PNG/report checksums passed. Result fields, PNG dimensions, PNG chunk CRCs, output frame hash, and one-frame-only result were checked. The complete Blender log contains no warning, error, traceback, missing-asset, or unsupported-feature messages.

## Image comparison

| Original reference — Blender 4.3.2 per kit | Server test — Blender 4.5.17 LTS |
|---|---|
| ![Original frame 121](<../../Rainbell-Mac/reference/Frame-121.png>) | ![Server frame 121](<../../Rainbell-Mac/results/rainbell-v3-20261213T035332Z-50230/blue-0121.png>) |

The composition, pink 山道 lettering, blue mist, fine leaves, wet-stone reflections, and circular gate appear preserved. At the displayed size, the images look nearly indistinguishable. This is a strong compatibility result for this frame, not proof of animation-wide compatibility or temporal stability.

Decoded RGB comparison (no resizing or color adjustment): average absolute channel difference **0.5200 / 255**, RMSE **0.8247 / 255**, PSNR **49.81 dB**. **99.842%** of channel values differ by at most two 8-bit levels. **71.163%** of pixels have at least one changed channel, mostly tiny changes; the largest isolated channel difference is **62**. The images are close, not pixel-identical. Pixel differences cannot be attributed solely to Blender version from this single run.

The source PNG records 12 samples and 14.74 seconds, but its original hardware is unknown, so that is not a controlled server speed comparison. Fine-detail noise and animation flicker cannot be approved from a still alone.

## Full-animation estimate — not executed

The supplied scene and scripts specify **288 frames at 24 fps**, a **12-second portrait animation**. At unchanged CPU/thread/resolution/sample settings:

- 288 × 12.636 seconds = **60.65 minutes** of frame render-and-save time.
- Charging the measured 13.541-second Blender startup/run/exit wall time to every frame gives **65.00 minutes**.
- 288 PNGs at this frame's size would total about **1.80 GB decimal** (1.67 GiB), before video encoding and other files.

Thus **roughly one hour (61–65 minutes by simple extrapolation)** is the measured baseline, not a confidence interval or reliable full-film benchmark. Shared CPU contention, different frames, persistent-data behavior, higher sample counts, and transfers/encoding can change the total. A continuous run may amortize startup; other frames may take longer.

The full sequence's audio/MP4 finishing is untested. `ffmpeg` and `ffprobe` were absent from the server PATH, and neither was found in the Mac tool-shell PATH. No packages were installed on the server. The still-rendering workflow is compatible; video assembly would need a separate plan after review.

## Saved evidence

- [Downloaded PNG](<../../Rainbell-Mac/results/rainbell-v3-20261213T035332Z-50230/blue-0121.png>)
- [Original result.json](<../../Rainbell-Mac/results/rainbell-v3-20261213T035332Z-50230/result.json>)
- [Render log](./blender.log)
- [Pixel comparison metrics](./pixel-comparison.json)
- [Resource checks](./resource-check.json)

Server job retained privately at `/home/steve/renders/rainbell-v3-20261213T035332Z-50230`. The source Downloads kit remains intact. A hash-verified copy of the complete supplied kit and completed proof is preserved under `Rainbell-Mac/` in this repository. No finished video was supplied in that kit. Work stops here for Steven's next scene instructions.

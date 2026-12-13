# Shāndào video studies

Rainbell III is preserved here as the baseline for the next Maomao/Shāndào environment studies. Work is waiting for Steven's instructions for four further scenes. Do not start additional renders from this saved checkpoint without those instructions.

## Saved locally

- [Complete supplied Rainbell Mac kit](Rainbell-Mac/START-HERE.md), including the packed Blender scene, audio, render scripts, and original reference images.
- [New server-rendered frame 121](Rainbell-Mac/results/rainbell-v3-20261213T035332Z-50230/blue-0121.png).
- [Original reference frame 121](Rainbell-Mac/reference/Frame-121.png).
- [Comparison and performance report](reports/rainbell-frame-121/comparison.md), with timing, resource checks, pixel metrics, and Blender log.
- [Nicholas's setup guide](docs/steve-blender-server-setup-mac.md).
- [Copy verification manifest](reports/rainbell-frame-121/preservation-manifest.json).

The provided kit did **not** contain a finished animation/video file. This session rendered exactly one still image; it did not create an MP4. Steven's existing finished video will need to be identified or supplied before it can be preserved here.

The original files in Downloads are intact. No SSH private key, passphrase, account password, or Tailscale invitation is included in this repository.

## Verified server result

The existing Shandao SSH key connected successfully through Tailscale. Blender 4.5.17 LTS rendered frame 121 at 1080 × 1920, Cycles CPU, six threads, and 12 samples. The frame render/save took 12.636 seconds; the Blender process took 13.541 seconds. All six packed maps loaded and the downloaded checksums passed.

The server enforces a six-CPU quota, 24 GiB memory, zero swap, and 512 tasks (processes and threads). The account's observed memory peak after the test was about 1.10 GiB. No shared server settings were changed. No other render was started or queued by this session.

The 288-frame, 12-second animation would take roughly 61–65 minutes by simple single-frame extrapolation at these settings, excluding transfers and video assembly. This is not a full-animation benchmark or a demonstrated speedup over Steven's Mac.

## GitHub status at preservation

This folder was an empty local Git repository with no commits or remote configured. The preserved study is being recorded in local Git only. It has not been uploaded to GitHub, and no GitHub repository was created.

## Next work

Keep the current scene as the established visual reference. Wait for Steven's four scene briefs and any accompanying files before changing the artwork or starting a render. The proposed apothecary interior was a discussion idea; it is not a prepared next-scene kit.

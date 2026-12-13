# Shāndào — The Red Leaf: production validation

Completed 13 December 2026. Six individual films and the continuous 84-second film are delivered at 1080 × 1920, 24 fps, H.264/yuv420p with 48 kHz stereo AAC. The supplied original score and authored optical transitions are included.

## Rendering and resources

The server production job took **3 h 18 min 45 s** (05:45:09–09:03:54 UTC). Local assembly and full-file verification took **10 min 26 s**, excluding transfer and subsequent picture review/backup.

| Study | Duration | Frames | Blender render time |
|---|---:|---:|---:|
| 01 Rainbell III | 12 s | 288 | Existing approved master reused |
| 02 Apothecary | 12 s | 288 | 19 min 18 s |
| 03 Crossing | 12 s | 288 | 14 min 30 s |
| 04 Keeper | 12 s | 288 | 13 min 30 s |
| 05 Afterimage | 12 s | 288 | 11 min 30 s |
| 06 Beyond the Mountain | 24 s | 576 | 2 h 19 min 48 s |
| Complete film | 84 s | 2,016 | Assembly of the above |

Blender 4.5.17 LTS loaded the supplied packed scenes, authored for 4.3.2. Production used one CPU renderer at a time, six threads, 12 fixed samples, no denoising and no GPU. The account's enforced limits remained six CPU equivalents, 24 GiB RAM and zero swap. Observed account memory peak was 4.79 GiB, including cache; no memory-limit or OOM events occurred. Shared server settings and prior jobs were unchanged.

## Integrity and compatibility

- All supplied source checksums passed before and after production. Original Downloads files and packed scene files remain unchanged.
- All 1,728 new PNG frames passed exact frame-range/settings/source checks, PNG CRC/decompression validation and server-manifest SHA-256 comparison after transfer. Recoverable PNGs total 7.10 GB and remain on the Mac and authorized server.
- Each study's production detail witness is pixel-identical to its approved full-size proof.
- All six clips, the full film and the 4-second loop check passed complete video/audio decoding and the supplied verifier: expected frame counts, 24 fps, exact durations and zero starts, 1080 × 1920, H.264/yuv420p and stereo AAC 48 kHz.
- Standalone 01 is byte-identical to the supplied Rainbell III MP4. Its appearance is retained in the full edit, with the authored bloom and soundtrack overlap at the transition.
- Finale frame 577 was comparison-only and is absent from every production sequence/export. The complete movie has exactly 2,016 frames; the loop check has exactly 96.

## Picture and sound review

38 still/detail/boundary proofs and 48 matched motion-test frames were checked. The 12/24-sample comparisons did not show a material visible gain that justified doubling render time. The final resolution has 6.25 times the pixels of the 432 × 768 preview described by Steven; the earlier complete preview file was not supplied for direct pixel comparison.

Independent final review covered the apothecary, carriage/parcel cut, calico approach and blink, and Maomao portrait/glass reflection. Main review covered the full-film order, mountain progression and train/arch passage; optical transitions at 12, 60 and approximately 64.54 seconds; and all 12 decoded frames surrounding the loop-check join at second 2. No new material render/encoding defect was found. The final apothecary export is byte-identical to the independently reviewed full clip.

The comparison-only finale F577 camera exactly matches original Rainbell F1; rendered RGB differs only negligibly. The final loop-check sequence preserves spatial alignment across the join, with the supplied camera easing retained.

The encoded full film contains 4,032,000 decoded samples per channel over 84 seconds. Sample peak is 0.8487 of full scale, with no full-scale samples and no entirely silent one-second blocks. Numerical comparison confirms the supplied mix, including the wrapped bell tail. The loop-boundary sample step is below the mix's 99.9th-percentile ordinary adjacent-sample step.

## Known limitations and review scope

Visible straight/diagonal cloud-layer boundaries around **74 and 80 seconds** are already present in the supplied storyboard and finite sky/cloud geometry. They are an authored scenery limitation, not a Blender 4.5 regression; higher samples would not remove them. The approved take is preserved. Extending/fading those surfaces would require a separate artwork-polish revision and another camera/loop check.

Visual review used decoded-frame sequences and native-size PNG proofs; it does not establish human real-time playback or physical-phone testing. The model could not hear audio: timing, mix agreement, decoding and sample peaks were checked numerically. `Review/Loop-check.mp4` is provided for human viewing/listening around second 2. Sample-peak checks are not an oversampled true-peak measurement.

## Delivery

The six individual MP4s, `Shandao-Film.mp4`, full-size detail frames, loop check, timing CSV, production metadata and this report are in Shandao-Exports. `SHA256SUMS` covers the complete delivery. Editable sources, scripts and detailed evidence are retained in the separate private shandao-video-studies repository; final videos and the complete delivery ZIP are repository release attachments. Render PNG caches remain local/server for recovery rather than in Git history.

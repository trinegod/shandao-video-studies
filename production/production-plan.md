# Shāndào full-film production plan

Source: the checksum-verified Shandao-Complete kit supplied by Steven. Original Downloads kit and prior Rainbell work remain unchanged. All new work is in a fresh private server folder recorded in run-state.json.

## Authorized deliverables

Preserve the original Study 01 master. Render 02–05 at 288 frames each and 06 at 576 frames. Assemble six individual H.264 films and the continuous 84-second / 2,016-frame film at 1080 × 1920, 24 fps with the supplied original soundtracks and authored optical transitions. Keep frame 577 as comparison-only. Return Shandao-Exports locally. Steven additionally requested a private GitHub repository and push after completion, overriding the kit's earlier no-push instruction for this task.

## Resource and preflight checks

Blender 4.5.17 LTS; Python 3.12.3; tmux available. Strict host-key checking and the existing Shandao key are in use. One Blender render process at a time; six threads; inherited account quota six CPU equivalents, 24 GiB RAM, zero swap, 512 tasks. No shared settings, packages, or earlier render jobs changed. About 366.7 GB decimal free on server and 527 GiB locally. Allow 15 GB for PNGs/exports/temporary files; conservative frame estimate is 10.77 GB.

All supplied SHA256SUMS entries passed locally, in the working copy, and on the server. Original opening passed the supplied full decode verifier: 288 frames, 12 s, 1080 × 1920, 24 fps, stereo AAC 48 kHz.

## Quality gates

Completed 20 reduced proofs, five full-size detail frames, and 13 additional full-size boundary/character proofs. Strong PNG validation checks chunk CRCs, IDAT decompression, dimensions, row filters, and supplied hashes. Extra boundary proofs are separate from production and do not change the kit.

Inspect Maomao's eye, hair and glass reflection; seven principal leaf veins; registered junction at 109/110; telephoto cut at 258; under-track cut at 327 followed by rise at 342/388; ribbon/bell sightline at 512/576. At F110 the supplied art retains amber channels in blue terrain; do not recolor. Preserve the source choreography despite CODEX/board wording differences around F327.

Compare eight-frame 12/24-sample trials for Studies 03, 05, 06. Keep 12 unless normal-speed review shows a meaningful stability improvement. No global denoising/sharpening/interpolation/reframing. Use one sample rate per study.

## Queue estimate

Representative full-size frames measured 2.946, 3.515, 2.673, 2.522 and 14.891 seconds for Studies 02–06. Direct extrapolation gives 198.9 minutes of rendering at 12 samples. This is an approximate baseline, excluding proofs, transfers and encoding; frame complexity and shared load vary. Do not present it as a guaranteed completion time or a Mac speed comparison.

## Finishing and validation

Server lacks FFmpeg/FFprobe. Finish locally using project-local FFmpeg/FFprobe downloaded from the macOS distributor linked by https://ffmpeg.org/download.html (https://evermeet.cx/ffmpeg/). Do not change shared server software.

Use a fresh export destination. Preserve and hash-check the standalone opening. Validate all PNGs before export, then use export.py master and explicitly run verify.py on the newly created loop check as well. Verify all six individual videos and full-film tracks, frame counts, duration, dimensions and complete decoding. Check the 60-second cut, train/arch passage, and finale-to-opening seam. Preserve recoverable PNGs locally and remotely.

The model cannot perceive returned audio input in this session. Do not claim to have listened to the soundtrack. Check audio timing, samples, peak/clipping and seam numerically and provide the loop-review movie for human listening.

## Independent reviews

Production script audit: frame/assembly counts and audio timing consistent. Supplement missing proof frames, strengthen interrupted PNG recovery validation, explicitly verify a new loop check, and verify prior export checksums before any reuse. Storyboard audit: all eight pages reviewed; protect the approved spatial relationships and detailed continuity cues. Actual proof and final-film reviews are complete; see the review reports in this directory.

## GitHub delivery index

Steven confirmed that the repository should offer both the complete 84-second film and separate links for Studies 01–06. The final root README will link to each private release video and one complete export ZIP. Verify every asset and its checksum before marking the links ready. Keep the repository private; viewing the release requires authorized GitHub access.

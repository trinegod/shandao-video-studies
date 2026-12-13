# Rainbell III · Steve’s Mac and Nicholas’s server

## First test

Open this **extracted folder** as a local project in Codex on Steve’s Mac. You can leave the setup guide beside it for reference. The project contains the packed Blender scene, the one-frame test and a reference PNG. No other Shāndào downloads are needed.

Connect Tailscale on the Mac and accept Nicholas’s invitation to **frylock-vds** if you haven’t already. Keep the app connected during the test.

Paste this in local Codex.

> Read START-HERE.md. I authorize the single-frame workflow below on Nicholas’s server. Start with the connection check. If I need to log in, show me one exact Mac Terminal command with this folder’s path, then wait for me. After connection and first-login setup, run the single test, bring the PNG back here, compare it with the reference and stop. No full render.

## Local Codex instructions

1. Work on Steve’s Mac, in this folder. Inspect mac-test.sh and the payload scripts. Use `/bin/bash mac-test.sh check`. That tests the host, username, workspace and Blender version. The shell uses the dedicated key via OpenSSH. Never open, copy or print the private key. No changes to SSH configuration are required.
2. If the host key is unknown, the key is locked, or Steve still needs first-login setup, give him a Mac Terminal command built from the actual absolute project path and `/bin/bash mac-test.sh login`. He types credentials in Terminal himself. If a saved host key has changed, stop and contact Nicholas. Do not remove host entries. For timeouts, have Steve check the Tailscale share and connection. If a local sandbox blocks SSH, give Steve the same script command for Terminal.
3. Once the check passes and Steve has completed any first-login steps, run `/bin/bash mac-test.sh proof` once on the Mac. It uploads only the packed scene, two CPU render scripts and their checksum list. Each run creates a new private folder under /home/steve/renders and records the path locally. It requests exactly frame 121 in Blender 4.5 LTS with Cycles CPU, six threads, 12 samples, 1080 × 1920 and a 600-second Blender timeout. Respect the account’s 24 GB RAM limit, no swap and 512-process ceiling. Never use sudo, alter shared software or start another render concurrently.
4. Return the downloaded PNG and timing report under results. Check result.json for one frame numbered 121, six packed maps, Blender version, CPU, dimensions, samples and time. Show the server image next to reference/Frame-121.png. Look at the pink lettering, mist, fine leaves, wet-stone reflections and gate. The reference used Blender 4.3.2. Version differences can change the pixels. One frame establishes a visual check and approximate speed, not a reliable full-film estimate.
5. Stop. No publishing, full animation, remote Codex sign-in or extra uploads. On disconnect after submission, check the recorded server folder for proof/result.json or proof/blender.log before trying again. If the frame completed, retrieve it instead of rendering twice.

## First login in Mac Terminal

From the extracted folder, run `/bin/bash mac-test.sh login`. It adds the existing Shāndào key to the Mac SSH agent and opens a terminal session as steve. At the first connection, compare the server fingerprint with Nicholas through a trusted channel before accepting it. This is the server’s fingerprint, distinct from your personal SSH fingerprint.

Type the key passphrase privately on the Mac. For a first login run `passwd` in the remote shell as Nicholas requested. Enter the temporary server password he gives you privately, then a new server password twice. Terminal hides the characters. Type `exit` to return to the Mac and tell Codex to continue. If you already changed the temporary password, skip the password change.

If Codex cannot reach the Mac SSH agent, use `/bin/bash mac-test.sh proof` yourself in the same local Terminal and ask Codex to review the results. Run the proof only once.

## What’s in this folder

- **reference/Frame-121.png** is the original V3 image from five seconds into the shot. **reference/Sequence.jpg** gives the wider context.
- **payload/Shandao-Village-V3.blend** is the complete 3D scene from the original film. All six texture maps are packed. It opens directly without the earlier 4.3-only builder.
- **payload/run.py** and **payload/tools/cycles.py** render using one to six CPU threads. The original stereo track, finishing and validation scripts stay on the Mac during this test.
- **results** is created for your server output. Each test has its own folder.

If you decide to render the full sequence later, keep the same packed file on the host. The owner’s guide covers tmux for a long-running session. Only after deciding on quality, timing and storage should you start a full job. This kit does not start one automatically.

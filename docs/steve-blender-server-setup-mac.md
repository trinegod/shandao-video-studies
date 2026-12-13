# Blender Server Access: Mac Setup Guide for Steve

This guide is for Steve, on a MacBook Air, or the AI agent helping him get connected to Nicholas's Blender server. The server side is already set up, so these are only the steps on the Mac.

**Steve's login password comes from Nicholas separately.** It is never written in this document.

## What this is

- A Linux server (Ubuntu 24.04) that Nicholas is sharing with Steve for Blender.
- **Blender 4.5 LTS** is installed. The `blender` command works from any terminal on the server.
- **No GPU.** Everything renders on the CPU. The Blender interface works for setting up scenes and light modeling, but it gets choppy on heavy scenes. Final renders are where this server shines.
- **Steve's account:** username `steve`, with no admin rights.
- **Steve's limits:** 6 CPU cores, 24 GB RAM, no swap, and 512 processes max. Jobs that go over 24 GB get killed.
- **Steve's files:** `/home/steve`, with a `renders/` folder ready. His files are private from other users.

There are two ways to use the server:
1. **Terminal (SSH):** fast and lightweight, for uploading files and running renders headless.
2. **Remote desktop:** the full Linux desktop with Blender's normal interface, streamed to the Mac.

## Step 1: Install Tailscale and accept the share

The server isn't reachable from the public internet. Everything goes through Tailscale.

1. Install **Tailscale** from the Mac App Store and open it. It lives in the menu bar.
2. Sign in with **stevenadkins917@gmail.com**.
3. Open the share invite email from Nicholas and accept it. It shares one machine, `frylock-vds`.
4. Click the Tailscale menu bar icon and confirm that `frylock-vds` is listed.
5. Test it in **Terminal** (Spotlight: `Cmd+Space`, type "Terminal"):
   ```
   ping -c 4 100.77.5.18
   ```
   Replies mean you're connected.

## Step 2: Terminal access (SSH)

Steve's SSH key is already installed on the server, so terminal login uses the key, not a password.

```
ssh steve@100.77.5.18
```

- The first time, type `yes` to trust the server.
- If the key isn't the default `~/.ssh/id_ed25519`, point to it with `ssh -i ~/.ssh/YOUR_KEY steve@100.77.5.18`.
- Optional shortcut: add this to `~/.ssh/config` on the Mac, then just type `ssh blender`:
  ```
  Host blender
    HostName 100.77.5.18
    User steve
    IdentityFile ~/.ssh/id_ed25519
  ```

**Change the password on your first login.** It only matters for the remote desktop:
```
passwd
```
Type the password Nicholas gave you, then your new one twice. Nothing shows on screen while you type, which is normal.

## Step 3: Using Blender's interface on the server (remote desktop)

Follow this when you want to see and use Blender itself, not just render from the terminal.

### One-time setup
1. Install **Windows App** (Microsoft's free Remote Desktop app, formerly "Microsoft Remote Desktop") from the Mac App Store.
2. Open it, click **+**, and choose **Add PC**.
3. **PC name:** `100.77.5.18`
4. **Friendly name:** `Blender Server`
5. Under **Display**:
   - Uncheck **Optimize for Retina displays**. Otherwise everything is tiny and slow.
   - Set the resolution to **1920 × 1080**, or 1440 × 900 if it feels laggy.
   - Set colors to **High Color (16 bit)** for a snappier connection.
6. Under **Devices & Audio**, check **Clipboard** so copy and paste work between the Mac and the server.
7. Save.

### Every time you connect
1. Make sure Tailscale is on (menu bar icon → Connected).
2. Double-click **Blender Server** in Windows App.
3. If it warns about a certificate, click **Continue**. That's expected on a private server.
4. On the login screen:
   - **Session:** leave it on **Xorg**.
   - **Username:** `steve`
   - **Password:** your password (the one from Nicholas, or the new one you set).
5. You'll land on a Linux desktop (XFCE).
6. Open Blender: **Applications** menu (top left) → **Graphics** → **Blender**.

### When you're done
- Use **Applications → Log Out** inside the desktop to end the session and free up memory.
- Closing the window without logging out leaves the session running in the background. You'll reconnect to it next time, which is handy mid-project, but log out when you're finished.

### Making Blender usable over remote desktop
- **Ctrl, not Cmd:** inside the server desktop, shortcuts use **Ctrl** (`Ctrl+C`, `Ctrl+V`, `Ctrl+S`), because it's Linux.
- **Mouse:** Blender wants a 3-button mouse. Plug one in if you can. With the trackpad, go to **Edit → Preferences → Input** and enable **Emulate 3 Button Mouse** (Option + click to orbit). Also enable **Emulate Numpad**, since the MacBook Air has no numpad.
- **Speed:** set the viewport to **Solid** shading while you work, and only use Rendered/Material Preview briefly. With no GPU, live render preview is slow.
- **Saving:** save your work in `/home/steve` or `~/renders`. Files there stay on the server between sessions.
- **Final renders:** for long renders, use the terminal method below. It's faster and keeps going even if the remote desktop disconnects.

## Using Codex on the server (Codex app over SSH)

Codex (CLI version 0.177) is already installed on the server, and `codex` is on Steve's PATH. The Codex desktop app can connect to the server over SSH, so its chats run commands and edit files directly in Steve's server account, inside his 6-core / 24 GB limits.

### One-time setup
1. **Do Step 1 (Tailscale) and Step 2 (SSH) first.** Codex needs key-based SSH that works without a password prompt.
2. **Add the host alias** to `~/.ssh/config` on the Mac, if you haven't already. Create the file if it doesn't exist:
   ```
   Host blender
     HostName 100.77.5.18
     User steve
     IdentityFile ~/.ssh/id_ed25519
   ```
   Use the path to the private key that matches the public key sent to Nicholas.
3. **Check it** in Mac Terminal: `ssh blender` should log straight in with no password.
4. **Sign Codex in on the server**, once, from inside that SSH session:
   ```
   codex login --device-auth
   ```
   It shows a link and a code. Open the link on the Mac, sign in with your ChatGPT account, and enter the code. If `--device-auth` isn't recognized, run `codex login` and follow the prompt.
5. **Connect the Codex app:** open the Codex app on the Mac → **Settings → Connections** → enable the **blender** SSH host → choose a project folder on the server, such as `/home/steve/renders` or a new `/home/steve/projects`.
6. Start a chat on that remote project. A good first test: *"Run `pwd`, `whoami`, and `blender -b --version` and tell me the output."* You should see `/home/steve/...`, `steve`, and `Blender 4.5`.

### Tips
- Codex can write and run Blender Python scripts headless for you, for example: *"Write a script that batch-renders every .blend in ~/renders to PNG with Cycles on the CPU, 6 threads."*
- Codex runs as `steve`, so it has the same limits and no admin rights. It can't install system packages; ask Nicholas for those.
- If **Settings → Connections** isn't in the app, update the Codex app to the latest version.
- If the connection fails but `ssh blender` works, run `ssh blender 'bash -lc "which codex"'` and make sure it prints `/usr/bin/codex`.

## Moving files between the Mac and the server

In Mac Terminal (run these on the Mac, not inside an SSH session):

Upload a .blend file:
```
scp ~/Desktop/myscene.blend steve@100.77.5.18:~/renders/
```

Download the finished renders:
```
scp -r steve@100.77.5.18:~/renders/output ~/Desktop/
```

Drag-and-drop option: **Cyberduck** (free). Make a new connection with **SFTP**, server `100.77.5.18`, username `steve`, and his SSH private key (`~/.ssh/id_ed25519`).

## Headless rendering (the fastest way)

SSH in, then use `tmux` so the render keeps running even if you close the laptop:

```
ssh steve@100.77.5.18
tmux new -s render
cd ~/renders

# Render the whole animation using the settings saved in the .blend
blender -b myscene.blend -a

# Render a single frame (frame 1) to PNG
blender -b myscene.blend -o //output/frame_#### -F PNG -f 1

# Render frames 1-250 with Cycles on the CPU using all 6 allowed cores
blender -b myscene.blend -E CYCLES -o //output/frame_#### -s 1 -e 250 -t 6 -a -- --cycles-device CPU
```

- Detach and leave it running with `Ctrl+B`, then `D`.
- Check on it later: `ssh steve@100.77.5.18`, then `tmux attach -t render`.
- Output lands in `~/renders/output/`, and you can download it with `scp` as shown above.

## Rules and etiquette

- This is Nicholas's server, and Steve has a capped share of it. Don't try to get around the limits or get admin access.
- Clean up old renders and big files when you're done. Disk space is shared.
- Don't share the login, the SSH key, or the Tailscale invite with anyone.
- If something's broken, tell Nicholas instead of trying to change server settings.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ping 100.77.5.18` gets no reply | Tailscale is off, or the share wasn't accepted. Check the menu bar icon and that `frylock-vds` is listed. |
| SSH: "Permission denied (publickey)" | The Mac is using the wrong key. Use `ssh -i ~/.ssh/YOUR_KEY steve@100.77.5.18` with the key that matches the public key sent to Nicholas. |
| Windows App can't connect | Make sure Tailscale is connected, then try again. The PC name must be exactly `100.77.5.18`. |
| Login screen rejects the password | Session must be **Xorg**, and the username is `steve`. If the password still fails, ask Nicholas to reset it. |
| Black screen after logging in | You're probably still logged into another session. Log out there, or ask Nicholas to clear it, then reconnect. |
| Everything is tiny or blurry | Edit the PC in Windows App → Display → uncheck **Optimize for Retina** and set 1920×1080. |
| Copy/paste doesn't work | Windows App → edit the PC → Devices & Audio → check **Clipboard**. Use **Ctrl+C/V** inside the server. |
| Can't orbit in Blender | Preferences → Input → enable **Emulate 3 Button Mouse**, or use a real mouse. |
| Render says "Killed" | It went over the 24 GB RAM limit. Lower the resolution, texture sizes, or subdivision, or render in parts. |
| Codex app can't connect | `ssh blender` must work with no password first. Then sign Codex in on the server with `codex login`. |
| Viewport is very slow | Normal without a GPU. Use Solid shading, and do final renders headless from the terminal. |

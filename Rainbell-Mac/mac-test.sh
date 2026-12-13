#!/bin/bash
# Run on the Mac with /bin/bash. Each proof is one frame in a new, private job.
set -eu
umask 077
cd "$(dirname "$0")"
mode=${1:-check}
host=steve@100.77.5.18
key="$HOME/.ssh/id_ed25519_shandao"
if [[ ! -f "$key" ]]; then echo "On Steve's Mac, make sure the existing Shandao key is available to SSH." >&2; exit 1; fi
common=(-o IdentitiesOnly=yes -o ForwardAgent=no -o ClearAllForwardings=yes -o ConnectTimeout=15 -o ControlMaster=no -o ControlPath=none -i "$key")
case "$mode" in
  login)
    echo "Only run login yourself in Mac Terminal. Type the key passphrase privately."
    /usr/bin/ssh-add "$key"
    echo "Compare any NEW host fingerprint with Nicholas before accepting. At first login run passwd, then exit."
    exec /usr/bin/ssh "${common[@]}" -o StrictHostKeyChecking=ask "$host" ;;
  check|proof) ;;
  *) echo "Use login, check, or proof." >&2; exit 2 ;;
esac
# Batch mode cannot accept a new host or prompt for credentials.
common+=(-o BatchMode=yes -o StrictHostKeyChecking=yes -o ServerAliveInterval=15 -o ServerAliveCountMax=4)
remote() { /usr/bin/ssh "${common[@]}" "$host" "$@"; }
echo "Checking the assigned render account and Blender version."
remote 'set -eu
test "$(id -un)" = steve
test "$HOME" = /home/steve
cd /home/steve/renders
test "$(pwd -P)" = /home/steve/renders
test -w .
whoami
pwd
command -v python3
command -v sha256sum
command -v blender
v=$(blender --version | head -n 1)
echo "$v"
case "$v" in "Blender 4.5."*) ;; *) echo "Unexpected Blender version. Ask Nicholas before proceeding." >&2; exit 2 ;; esac
df -h .
for p in ffmpeg ffprobe tmux; do command -v "$p" || echo "$p missing, optional for this proof"; done'
if [ "$mode" = check ]; then echo "Connection verified. No upload or render."; exit 0; fi
files=(Shandao-Village-V3.blend run.py tools/cycles.py SHA256SUMS)
for f in "${files[@]}"; do
  [[ -f "payload/$f" && ! -L "payload/$f" ]] || { echo "Missing or invalid payload file $f"; exit 1; }
done
(cd payload && /usr/bin/shasum -a 256 -c SHA256SUMS)
tag="rainbell-v3-$(date -u +%Y%m%dT%H%M%SZ)-$$"
folder="/home/steve/renders/$tag"
mkdir -p results
mkdir "results/$tag"
dest="results/$tag"
printf '%s\n' "$folder" > "$dest/server-folder.txt"
echo "Creating $folder on the server."
remote "set -e; umask 077; mkdir '$folder'; mkdir '$folder/tools'"
/usr/bin/scp "${common[@]}" payload/Shandao-Village-V3.blend payload/run.py payload/SHA256SUMS "$host:$folder/"
/usr/bin/scp "${common[@]}" payload/tools/cycles.py "$host:$folder/tools/"
echo "Rendering the lane on the server. One frame only."
remote "set -eu; umask 077; cd '$folder'; sha256sum -c SHA256SUMS; python3 run.py --device CPU --threads 6 --seconds 600 --mode sample --frame 121 --samples 12 --out proof; cd proof; sha256sum blue-0121.png result.json > downloads.sha256"
for f in blue-0121.png result.json downloads.sha256; do
  /usr/bin/scp "${common[@]}" "$host:$folder/proof/$f" "$dest/"
done
(cd "$dest" && /usr/bin/shasum -a 256 -c downloads.sha256)
echo "Server proof downloaded to $PWD/$dest/blue-0121.png"
echo "Compare against $PWD/reference/Frame-121.png"
echo "The job is complete. No other frames are queued."

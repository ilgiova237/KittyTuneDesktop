#!/bin/bash
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
manager=${1:?AM or AppMan required}
root="$RUNNER_TEMP/kittytune-$manager-test"
mkdir -p "$root" "$HOME/.config/KittyTune"
sentinel="$HOME/.config/KittyTune/manager-smoke.txt"
test ! -e "$sentinel"
printf 'preserve\n' > "$sentinel"
sudo apt-get update
sudo apt-get install -y desktop-file-utils curl wget python3
case "$manager" in
  am)
    curl --fail --location --retry 3 https://raw.githubusercontent.com/ivan-hc/AM/main/INSTALL -o "$root/install-am.sh"
    sudo bash "$root/install-am.sh"
    cli=/usr/local/bin/am
    prefix=/opt/kittytune
    launcher=/usr/local/bin/kittytune
    desktop=/usr/local/share/applications/kittytune-AM.desktop
    ;;
  appman)
    cli="$root/appman"
    curl --fail --location --retry 3 https://raw.githubusercontent.com/ivan-hc/AM/main/APP-MANAGER -o "$cli"
    chmod +x "$cli"
    mkdir -p "$HOME/.config/appman" "$root/apps"
    printf '%s\n' "$root/apps" > "$HOME/.config/appman/appman-config"
    prefix="$root/apps/kittytune"
    launcher="$HOME/.local/bin/kittytune"
    desktop="$HOME/.local/share/applications/kittytune-AM.desktop"
    ;;
  *) exit 2 ;;
esac
arch=$(uname -m)
trap '"$cli" -y -r kittytune || true' EXIT
timeout 20m "$cli" -y -i "$GITHUB_WORKSPACE/packaging/am/programs/$arch/kittytune"
test -x "$prefix/kittytune"
test -x "$prefix/launch"
test "$(readlink -f "$launcher")" = "$prefix/launch"
desktop-file-validate "$desktop"
python3 - "$prefix" <<'PY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]);metadata=json.loads((root/'release.json').read_text())
assert metadata['tag_name']=='v2.0.0', metadata
assert hashlib.sha256((root/'kittytune').read_bytes()).hexdigest()==metadata['sha256']
PY
# Exercise the manager's actual updater hook as well as install/removal.
timeout 20m "$cli" -y -u kittytune
test -x "$prefix/kittytune"
"$cli" -y -r kittytune
trap - EXIT
test ! -e "$prefix"
test ! -e "$launcher"
test ! -e "$desktop"
grep -Fx preserve "$sentinel"
echo "PASS: actual $manager install, update, removal, path rewriting and data preservation"

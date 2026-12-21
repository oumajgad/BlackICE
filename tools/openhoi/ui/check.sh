#!/usr/bin/env bash
# Parse-checks a scene generator's GDScript without running the game: writes its script to a .gd and asks Godot, headless,
# to check it. Prints nothing when it parses.
#
# Usage: bash tools/openhoi/ui/check.sh make_diplo_scenes
# Godot 4.7 is found as $GODOT, else as `godot` on the PATH.
set -uo pipefail
M=${1:-make_diplo_scenes}
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
G=${GODOT:-$(command -v godot || true)}
if [ -z "$G" ]; then
	echo "Set GODOT to Godot 4.7's executable, or put it on the PATH as godot." >&2
	exit 2
fi
D=$(mktemp -d)
trap 'rm -r "$D"' EXIT
python3 - "$HERE" "$M" "$D" <<'PY'
import importlib
import re
import sys
sys.path.insert(0, sys.argv[1])
m = importlib.import_module(sys.argv[2])
# A generator with several scripts (SCRIPTS, by kind) has each checked, one file each.
scripts = getattr(m, 'SCRIPTS', {'page': m.SCRIPT})
for i, (kind, script) in enumerate(scripts.items()):
    src = re.sub(r'@([A-Z]+)@', lambda g: '[]' if g.group(1) in ('SORTS', 'TOTALS', 'FOLDERS', 'GROUPS') else (kind if g.group(1) == 'KIND' else ('1' if g.group(1) in ('TAB', 'W') else 'x')), script)
    open(sys.argv[3] + '/check%d.gd' % i, 'w').write(src)
PY
for f in "$D"/check*.gd; do
	(cd "$D" && timeout 120 "$G" --headless --check-only -s "$f" 2>&1 | grep -E "ERROR|WARNING" | head -20)
done
exit 0

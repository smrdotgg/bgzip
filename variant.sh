# variant.sh NAME 'python code that edits text s of file p' FILE: build build/NAME from a changed source
set -e
cp "$3" "$RUNNER_TEMP/keep"
python3 - "$3" "$2" <<'P'
import sys
p, code = sys.argv[1:]; s = open(p).read(); before = s
env = {"s": s}; exec(code, env); assert env["s"] != before, "nothing changed"; open(p, "w").write(env["s"])
P
blood build --symbols -o build/$1 2>&1 | tail -3
cp "$RUNNER_TEMP/keep" "$3"

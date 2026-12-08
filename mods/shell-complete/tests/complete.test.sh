#!/usr/bin/env bash
set -u

SCRIPT="$(cd "$(dirname "$0")/.." && pwd)/scripts/complete.bash"
failures=0
BASH_BIN=/bin/bash
for b in /opt/homebrew/bin/bash /usr/local/bin/bash; do [ -x "$b" ] && BASH_BIN="$b" && break; done

has() {
  local name="$1" line="$2" want="$3"
  if "$BASH_BIN" "$SCRIPT" "$line" | grep -qx -- "$want"; then
    echo "ok   $name"
  else
    echo "FAIL $name: '$line' did not offer '$want'"
    failures=$((failures + 1))
  fi
}

empty() {
  local name="$1" line="$2"
  if [ -z "$("$BASH_BIN" "$SCRIPT" "$line")" ]; then
    echo "ok   $name"
  else
    echo "FAIL $name: '$line' offered something"
    failures=$((failures + 1))
  fi
}

tmp="$(mktemp -d)"
mkdir -p "$tmp/somedir"
touch "$tmp/somefile.txt"

has "command names" "gre" "grep"
has "git subcommands" "git chec" "checkout"
has "git flags" "git commit --amen" "--amend"
has "directories end with a slash" "ls $tmp/some" "$tmp/somedir/"
has "files" "cat $tmp/somef" "$tmp/somefile.txt"
empty "nothing for an unknown word" "zzqqxx-no-such-command"

rm -rf "$tmp"
exit "$failures"

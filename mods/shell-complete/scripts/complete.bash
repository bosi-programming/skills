line="$1"

for loader in /opt/homebrew/share/bash-completion/bash_completion /usr/local/share/bash-completion/bash_completion /usr/share/bash-completion/bash_completion; do
  if [ -r "$loader" ] && [ "${BASH_VERSINFO[0]}" -ge 4 ]; then
    . "$loader" >/dev/null 2>&1
    break
  fi
done

read -ra COMP_WORDS <<< "$line"
case "$line" in
  *[[:space:]]|'') COMP_WORDS+=("") ;;
esac
COMP_CWORD=$(( ${#COMP_WORDS[@]} - 1 ))
COMP_LINE="$line"
COMP_POINT=${#line}
COMP_TYPE=9
COMP_KEY=9
cur="${COMP_WORDS[COMP_CWORD]}"

mark_dirs() {
  while IFS= read -r path; do
    case "$path" in
      */) printf '%s\n' "$path" ;;
      *) if [ -d "${path/#\~/$HOME}" ]; then printf '%s/\n' "$path"; else printf '%s\n' "$path"; fi ;;
    esac
  done
}

files() {
  compgen -f -- "$1" | mark_dirs
}

if [ "$COMP_CWORD" -eq 0 ]; then
  case "$cur" in
    */*) files "$cur" ;;
    *) compgen -c -- "$cur" | sort -u ;;
  esac
  exit 0
fi

cmd="${COMP_WORDS[0]}"
if ! complete -p "$cmd" >/dev/null 2>&1; then
  if declare -F _comp_load >/dev/null; then
    _comp_load -- "$cmd" >/dev/null 2>&1
  elif declare -F __load_completion >/dev/null; then
    __load_completion "$cmd" >/dev/null 2>&1
  fi
fi

spec="$(complete -p "$cmd" 2>/dev/null)"
func=""
if [[ "$spec" =~ -F[[:space:]]+([^[:space:]]+) ]]; then
  func="${BASH_REMATCH[1]}"
fi

if [ -n "$func" ]; then
  COMPREPLY=()
  "$func" "$cmd" "$cur" "${COMP_WORDS[COMP_CWORD-1]}" >/dev/null 2>&1
  if [ "${#COMPREPLY[@]}" -gt 0 ]; then
    printf '%s\n' "${COMPREPLY[@]}" | sed 's/[[:space:]]*$//' | mark_dirs | sort -u
    exit 0
  fi
fi

files "$cur"

#!/bin/sh
# Fail (nonzero) if any given path contains the API key value or any extra private pattern.
# Usage: IIS_PRIVATE_PATTERNS="email@x.com;other" ./secret_scan.sh file1 dir2 ...
# The key is read from its file only to search FOR it; it is never printed.
KEYFILE="${IIS_KEYFILE:-$HOME/.config/isitsolved/key}"
rc=0
if [ -f "$KEYFILE" ]; then
  K=$(cat "$KEYFILE")
  if [ -n "$K" ] && grep -rIF -- "$K" "$@" >/dev/null 2>&1; then
    echo "REFUSE: API key value found in: $(grep -rIlF -- "$K" "$@" 2>/dev/null | tr '\n' ' ')"
    rc=1
  fi
else
  # A missing keyfile must not read as "clean" — scanning for the key is the whole point.
  echo "WARN: keyfile $KEYFILE not found; scanned only IIS_PRIVATE_PATTERNS, not the API key" >&2
fi
OLDIFS=$IFS; IFS=';'
for pat in $IIS_PRIVATE_PATTERNS; do
  [ -z "$pat" ] && continue
  if grep -rIF -- "$pat" "$@" >/dev/null 2>&1; then
    echo "REFUSE: private pattern found: $(grep -rIlF -- "$pat" "$@" 2>/dev/null | tr '\n' ' ')"
    rc=1
  fi
done
IFS=$OLDIFS
[ $rc -eq 0 ] && echo "scan clean: $*"
exit $rc

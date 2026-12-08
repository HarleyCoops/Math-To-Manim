#!/usr/bin/env bash
# Optional re-verification tool. Downloads Levent Alpöge's statements_only.tar.gz
# over https, checks the tarball sha256, and confirms that every committed file in
# ./statements/ is byte-identical to the original after stripping our 6-line header.
# Usage: ./fetch.sh            (verify only; leaves nothing behind)
#        ./fetch.sh --keep DIR (also keep the pristine unpacked originals in DIR)
set -euo pipefail
URL="https://alpo.ge/statements_only.tar.gz"   # https only; plain http returns 500
TARBALL_SHA256="8320c39d8c43ba74d4ba5d3b2e3bb87a6340764d1c2e5d923d3f99f848636796"
HEADER_LINES=6
here="$(cd "$(dirname "$0")" && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT

curl -fsSL "$URL" -o "$tmp/statements_only.tar.gz"
got="$(sha256sum "$tmp/statements_only.tar.gz" | cut -d' ' -f1)"
if [ "$got" != "$TARBALL_SHA256" ]; then
  echo "WARNING: tarball sha256 changed (got $got, expected $TARBALL_SHA256)." >&2
  echo "The author may have updated the bundle; committed files reflect the 2026-12-07 version." >&2
  status=1
else
  echo "tarball sha256 OK"; status=0
fi
mkdir "$tmp/x"; tar xzf "$tmp/statements_only.tar.gz" -C "$tmp/x"
src="$tmp/x/statements_only"
bad=0
for f in "$here"/statements/*.lean; do
  b="$(basename "$f")"
  if [ ! -f "$src/$b" ] || ! tail -n +$((HEADER_LINES+1)) "$f" | cmp -s - "$src/$b"; then
    echo "DIFFERS from upstream: $b"; bad=1
  fi
done
(cd "$here" && sha256sum -c --quiet SHA256SUMS.original --ignore-missing 2>/dev/null) || true
(cd "$src" && sha256sum -c --quiet "$here/SHA256SUMS.original") && echo "upstream files match SHA256SUMS.original" || bad=1
[ "$bad" = 0 ] && echo "all $(ls "$here"/statements/*.lean | wc -l) committed files match upstream bodies"
if [ "${1:-}" = "--keep" ] && [ -n "${2:-}" ]; then mkdir -p "$2"; cp "$src"/*.lean "$2"/; echo "originals copied to $2"; fi
exit $(( bad || status ))

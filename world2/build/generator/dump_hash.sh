#!/usr/bin/env bash
# Hash the data-only plain dump of world2. pg_dump 16.10+ writes a random \restrict key;
# it is fixed here with --restrict-key so the output is byte-stable. Sorted hash also printed.
set -euo pipefail
OUT=${1:-/tmp/world2_dump.sql}
pg_dump -h 127.0.0.1 -p 5433 -U postgres --data-only --format=plain --restrict-key=world2hash world2 > "$OUT"
echo "dump_sha256        $(sha256sum < "$OUT" | cut -c1-64)  ($(wc -c < "$OUT") bytes)"
echo "dump_sorted_sha256 $(LC_ALL=C sort "$OUT" | sha256sum | cut -c1-64)"

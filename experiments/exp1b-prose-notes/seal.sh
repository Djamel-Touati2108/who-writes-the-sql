#!/bin/bash
# Seal: move gold answers and Experiment 1's notes and answers into an encrypted archive.
# Usage: SEAL_KEY=... ./seal.sh seal     |   SEAL_KEY=... ./seal.sh unseal
# The key is never written to disk.
set -euo pipefail
cd /home/claude
ARCH=/home/claude/exp1b/sealed.tar.gz.enc
ITEMS="exp1/exam exp1/run exp1/notes exp1/RESULTS.md exp1/independent_check.md indep_check"
: "${SEAL_KEY:?SEAL_KEY not set}"
case "$1" in
  seal)
    tar czf - $ITEMS | openssl enc -aes-256-cbc -pbkdf2 -salt -pass env:SEAL_KEY -out "$ARCH"
    # verify the archive opens and lists every item before deleting anything
    openssl enc -d -aes-256-cbc -pbkdf2 -pass env:SEAL_KEY -in "$ARCH" | tar tzf - > /tmp/seal_list.txt
    for i in $ITEMS; do grep -q "^$i" /tmp/seal_list.txt || { echo "missing $i in archive"; exit 1; }; done
    sha256sum "$ARCH"
    rm -rf $ITEMS
    echo sealed: $(wc -l < /tmp/seal_list.txt) entries ;;
  unseal)
    openssl enc -d -aes-256-cbc -pbkdf2 -pass env:SEAL_KEY -in "$ARCH" | tar xzf -
    echo unsealed ;;
esac

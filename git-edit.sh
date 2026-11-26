#!/bin/bash
# Interactively edit N commits, or rebase onto the supplied revision.
set -euo pipefail
if [[ $# -ne 1 || -z $1 || $1 == -* ]]; then
    echo "Usage: git-edit <positive commit count|revision>" >&2
    exit 2
fi
git rev-parse --git-dir >/dev/null
revision=$1
if [[ $revision =~ ^[0-9]+$ ]]; then
    if [[ $revision =~ ^0+$ ]]; then
        echo "Commit count must be positive." >&2
        exit 2
    fi
    revision="HEAD~$revision"
fi
git rev-parse --verify --end-of-options "${revision}^{commit}" >/dev/null
exec git rebase --interactive --autostash "$revision"

#!/usr/bin/env bash
# Which jobs a change can break. Each list in .github/reads names the files one
# group of jobs reads: tests, tuner and binaries.
#
#   what-changed.sh                 print <list>=true or false for each list
#   what-changed.sh keep LIST...    leave only those lists' files checked out
#
# A job keeps only its lists' files, so a file missing from them fails that job
# instead of being skipped unseen. Only a pull request skips anything: it is
# checked out as its merge into master, whose first parent is master.
set -euo pipefail
reads="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/reads"

if [ "${1:-}" = keep ]; then
  shift
  patterns="$(cd "$reads" && cat -- "$@" | sed 's#^#/#')"
  git sparse-checkout set --no-cone --stdin <<<"$patterns"
  exit
fi

for list in tests tuner binaries; do
  changed=true
  if [ "${GITHUB_EVENT_NAME:-}" = pull_request ]; then
    paths=()
    while IFS= read -r path; do paths+=("$path"); done < "$reads/$list"
    # Any failure of the comparison reads as a change.
    if git diff --quiet --no-renames HEAD^1 HEAD -- "${paths[@]}"; then changed=false; fi
  fi
  echo "$list=$changed"
done

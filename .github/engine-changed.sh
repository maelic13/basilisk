#!/usr/bin/env bash
# Prints engine=false when a pull request changes only documents and scripts
# that no engine job reads, else engine=true. A pull request is checked out as
# its merge into master, whose first parent is master.
set -euo pipefail
engine=true
if [ "${GITHUB_EVENT_NAME:-}" = pull_request ]; then
  files="$(git diff --name-only HEAD^1 HEAD)"
  echo "$files" >&2
  documents='^(docs|analysis|agents)/|^[^/]+\.md$|^tools/(diag|colosseum|spsa_configs)/|^tools/[^/]+\.(py|ps1|md|json|jsonl|epd|txt)$'
  used='^tools/(game_cohort_v1\.epd|diag/(suite_v2\.epd|verify_isa\.py|check_universal\.py))$'
  if ! grep -qvE "$documents" <<<"$files" && ! grep -qE "$used" <<<"$files"; then
    engine=false
  fi
fi
echo "engine=$engine"

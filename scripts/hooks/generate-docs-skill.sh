#!/bin/bash
# Pre-commit hook: keep skills/memoranexus-docs/ in sync with memoranexus-docs/
# sources. CI's verify-generated-files job regenerates and fails the build on
# drift; this hook catches it locally first so PR authors don't ship a commit
# that needs a follow-up "regenerate docs skill" patch.

set -e

REPO_ROOT="$(git rev-parse --show-toplevel)"

"$REPO_ROOT/scripts/generate-docs-skill.sh" >/dev/null

if ! git diff --quiet -- skills/memoranexus-docs/; then
    echo ""
    echo "  ❌ skills/memoranexus-docs/ was out of sync with memoranexus-docs/ sources."
    echo "     The generator just refreshed it — stage the regen and re-commit:"
    echo "       git add skills/memoranexus-docs/"
    echo ""
    git diff --stat -- skills/memoranexus-docs/ | sed 's/^/         /'
    echo ""
    exit 1
fi

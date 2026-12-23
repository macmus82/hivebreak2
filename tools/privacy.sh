#!/bin/bash
# Run before every push: no private name, email, home path or time zone may be in the files or in the commits.
# As a hook: ln -s ../../tools/privacy.sh .git/hooks/pre-push
cd "$(git rev-parse --show-toplevel)"; me=$(id -un); bad=0; full=$(id -F 2>/dev/null || true)
for w in "$me" "/Users/" "$full" "$(git config --global user.email)"; do [ -z "$w" ] && continue
  git grep -Iil -e "$w" -- ':!tools/privacy.sh' && { echo "found in files"; bad=1; }
  for f in $(git ls-files | grep -E '\.(gbc|png|mp4|gif|jpg)$'); do grep -aqiF -- "$w" "$f" && { echo "$f holds something private"; bad=1; }; done
  git log --all --format='%an %ae %cn %ce %B' | grep -qiF -- "$w" && { echo "found in commits"; bad=1; }; done
git log HEAD --format='%ad %cd' --date=format:%z | grep -qv '^+0000 +0000$' && { echo "a commit tells the time zone: commit with TZ=UTC"; bad=1; }
git log HEAD --format='%ae%n%ce' | grep -qv 'noreply' && { echo "a commit holds a real address"; bad=1; }
[ $bad = 0 ] && echo "clean"; exit $bad

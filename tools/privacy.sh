#!/bin/bash
# Run before every push: no private name, email or home path may be in the files or in the commits.
cd "$(dirname "$0")/.."; me=$(id -un); bad=0; full=$(id -F 2>/dev/null || true)
for w in "$me" "/Users/" "$full" "$(git config --global user.email)"; do [ -z "$w" ] && continue
  git grep -Iil -e "$w" -- ':!tools/privacy.sh' && { echo "found in files"; bad=1; }
  for f in $(git ls-files | grep -E '\.(gbc|png|mp4|gif|jpg)$'); do grep -aqiF -- "$w" "$f" && { echo "$f holds something private"; bad=1; }; done
  git log --all --format='%an %ae %cn %ce %B' | grep -qiF -- "$w" && { echo "found in commits"; bad=1; }; done
[ $bad = 0 ] && echo "clean"; exit $bad

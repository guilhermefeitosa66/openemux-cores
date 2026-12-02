#!/bin/sh
# fetch_source.sh DIR : check out the pinned PokeDaisy commit (upstream.json) into DIR, with the
# submodules the libretro cores are built from. Refuses when the tag no longer points at the commit.
set -eu
dir=$1
here=$(cd "$(dirname "$0")/.." && pwd)
read_json() { python3 -c "import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])" "$here/upstream.json" "$1"; }
repo=$(read_json repository)
tag=$(read_json tag)
commit=$(read_json commit)

# A tag can be moved upstream; the commit is what was reviewed. Both must still agree.
refs=$(git ls-remote "$repo.git" "refs/tags/$tag" "refs/tags/$tag^{}")
tagged=$(printf '%s\n' "$refs" | awk -v t="refs/tags/$tag^{}" '$2 == t {print $1}')
[ -n "$tagged" ] || tagged=$(printf '%s\n' "$refs" | awk -v t="refs/tags/$tag" '$2 == t {print $1}')
if [ "$tagged" != "$commit" ]; then
  echo "::error::$tag points at '${tagged:-nothing}', upstream.json pins $commit" >&2
  exit 1
fi

git init -q "$dir"
cd "$dir"
git remote add origin "$repo.git"
git fetch -q --depth 1 origin "$commit"
git checkout -q --detach FETCH_HEAD
[ "$(git rev-parse HEAD)" = "$commit" ]
# Only what the three cores build from: mGBA (GB/GBC), armGBA + zlib (GBA), dsperate-lr with
# DSperate inside (DS on Linux) and melonDS (DS on Windows).
git submodule update -q --init third_party/mgba third_party/armgba third_party/zlib third_party/melonds
git submodule update -q --init --recursive third_party/dsperate-lr
git submodule status --recursive

#!/usr/bin/env bash
set -euo pipefail

last_tag=$(git tag --merged HEAD --sort=-version:refname \
    | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' \
    | sed -n '1p' || true)

if [ -z "$last_tag" ]; then
    last_tag="v0.0.0"
    commits=$(git log --format=%s HEAD)
else
    commits=$(git log --format=%s "$last_tag"..HEAD)
fi

version=${last_tag#v}
IFS='.' read -r major minor patch <<< "$version"

if grep -Eq '^feat(\([^)]*\))?!:' <<< "$commits"; then
    major=$((major + 1))
    minor=0
    patch=0
elif grep -Eq '^feat(\([^)]*\))?:' <<< "$commits"; then
    minor=$((minor + 1))
    patch=0
elif grep -Eq '^fix(\([^)]*\))?:' <<< "$commits"; then
    patch=$((patch + 1))
else
    exit 0
fi

echo "v$major.$minor.$patch"
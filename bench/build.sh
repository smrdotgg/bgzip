#!/bin/bash
# Build bgzip as build/bgzip, and each branch or commit in $BASE as build/other-NAME.
set -eu
top=$PWD
# shellcheck disable=SC2086
blood build ${FLAGS:-} -o build/bgzip
for ref in ${BASE:-}; do
    commit=$(git rev-parse --verify -q "origin/$ref" || git rev-parse --verify "$ref")
    git worktree add --detach "../other/$ref" "$commit"
    # shellcheck disable=SC2086
    (cd "../other/$ref" && blood build ${FLAGS:-} -o "$top/build/other-$ref")
done

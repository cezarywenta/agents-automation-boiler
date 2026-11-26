#!/bin/sh
set -eu
umask 077
job=$(mktemp -d /tmp/toolhub.XXXXXX)
trap 'rm -rf "$job"' EXIT HUP INT TERM
cd "$job"
tar -xf -
# Commands come only from the operator-owned catalog.
timeout 600 sh -c "$1"

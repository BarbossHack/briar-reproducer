#!/usr/bin/env bash
set -e
set -x

apt-get install -y --no-install-recommends \
	build-essential \
	devscripts \
	dh-make

#!/usr/bin/env bash
set -e
set -x

apt-get install -y --no-install-recommends \
	git \
	openjdk-17-jdk-headless \
	fuse \
	disorderfs \
	unzip \
	curl \
	wget

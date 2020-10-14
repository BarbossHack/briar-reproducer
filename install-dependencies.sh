#!/usr/bin/env bash
set -e
set -x

apt-get install -y --no-install-recommends \
	git \
	openjdk-8-jdk-headless \
	fuse \
	disorderfs \
	unzip \
	wget \
        binutils-multiarch

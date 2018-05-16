#!/usr/bin/env bash
set -e
set -x

apt-get install -y --no-install-recommends \
	git \
	unzip \
	wget

apt-get install -y --no-install-recommends -t jessie-backports \
	openjdk-8-jdk-headless \
	fuse \
	disorderfs

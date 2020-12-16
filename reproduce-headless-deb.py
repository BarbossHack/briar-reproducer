#!/usr/bin/env python3

import atexit
import os
import sys
from subprocess import call, check_call, check_output
from verify_deb import verify_deb
from utils import fail

REPO_DIR = "briar-debian"
REFERENCE_HEADLESS_DEB_URL = 'https://briarproject.org/deb/briar-headless-%s.deb'
REFERENCE_JAR_URL = 'https://briarproject.org/jar/briar-headless-%s.jar'
HEADLESS_DEB_PATH= "briar-headless.deb"
BUILD_DIR = "briar-build"


def main():
    if len(sys.argv) > 2:
        fail("Usage: %s [tag]" % sys.argv[0])
    tag = sys.argv[1] if len(sys.argv) > 1 else None

    # clone/reset repo and checkout tag
    tag = prepare_briar_repo(tag)

    # use non-deterministic file system for building the app to detect issues
    if not os.path.exists(BUILD_DIR):
        os.makedirs(BUILD_DIR)
    check_call(['disorderfs', '--shuffle-dirents=yes', REPO_DIR, BUILD_DIR])
    atexit.register(unmount)

    # download reference binaries (before building to detect missing file early on)
    jar_url = REFERENCE_JAR_URL % version
    jar = "briar-headless.jar"
    if version >= "1.2.10":
        check_call(['wget', '--no-verbose', jar_url, '-O', jar], cwd=BUILD_DIR)

    headless_deb_url = REFERENCE_HEADLESS_DEB_URL % version
    reference_headless_deb = "briar-headless-%s.deb" % version
    if version >= "1.2.10":
        check_call(['wget', '--no-verbose', headless_deb_url, '-O', reference_headless_deb])

    # build the headless deb
    check_call(["debuild"], cwd=BUILD_DIR)

    # check if both headless debs match
    if version >= "1.2.10":
        deb = os.path.join(BUILD_DIR, HEADLESS_DEB_PATH)
        if not verify_deb(reference_headless_deb, deb):
            sys.exit(1)

    print("Version '%s' was built reproducible! :)" % tag)


def prepare_repo(tag):
    if os.path.isdir(REPO_DIR):
        # get latest commits and tags from remote
        repo_call(['git', 'fetch', 'origin'])
        # checkout to latest master HEAD
        repo_call(['git', 'checkout', '-f', 'master'])
    else:
        # clone repo
        check_call(['git', 'clone', os.environ.get("HEADLESS_DEB_REPO_URL"), REPO_DIR])

    # undo all changes
    repo_call(['git', 'reset', '--hard'])

    # clean all untracked files and directories (-d) from repo
    repo_call(['git', 'clean', '-dffx'])

    # use latest tag if none given
    if tag is None:
        result = check_output(['git', 'describe', '--abbrev=0', '--tags'], cwd=REPO_DIR)
        tag = result.decode().rstrip()  # strip away line-break

    # checkout tag
    repo_call(['git', 'checkout', tag])

    # return the tag that was used for the checkout
    return tag


def repo_call(command):
    check_call(command, cwd=REPO_DIR)


def unmount():
    call(['fusermount', '-u', BUILD_DIR])


if __name__ == "__main__":
    main()

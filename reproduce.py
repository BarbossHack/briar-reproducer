#!/usr/bin/env python3

import os
import sys
from subprocess import call, check_call, check_output

REPO_DIR = "briar"
REFERENCE_URL = 'https://briarproject.org/apk/briar-%s.apk'
GRADLE_TASK = "briar-android:assembleRelease"
APK_PATH = "briar-android/build/outputs/apk/official/release/" + \
           "briar-android-official-release-unsigned.apk"
OLD_APK_PATH = "briar-android/build/outputs/apk/release/briar-android-release-unsigned.apk"
BUILD_DIR = "briar-build"


def main():
    if len(sys.argv) > 2:
        fail("Usage: %s [tag]" % sys.argv[0])
    tag = sys.argv[1] if len(sys.argv) > 1 else None

    # clone/reset repo and checkout tag
    tag = prepare_repo(tag)

    # download reference binary (before building to detect missing file early on)
    # version = tag.split('-')[1]
    # url = REFERENCE_URL % version
    # reference_apk = "briar-%s.apk" % version
    # check_call(['wget', '--no-verbose', url, '-O', reference_apk])
    version = "1.2.0"
    reference_apk = "briar-1.2.0.apk"

    # use non-deterministic file system for building the app to detect issues
    if not os.path.exists(BUILD_DIR):
        os.makedirs(BUILD_DIR)
    check_call(['disorderfs', '--shuffle-dirents=yes', REPO_DIR, BUILD_DIR])

    # build the app
    check_call(["./gradlew", "--no-daemon", GRADLE_TASK], cwd=BUILD_DIR)

    # check if both APKs match
    apk = os.path.join(BUILD_DIR, APK_PATH if version >= "1.1.0" else OLD_APK_PATH)

    print(os.path.abspath(apk))
    check_call(["sha256sum", apk])
    print(os.path.abspath(os.path.join(REPO_DIR, APK_PATH)))
    check_call(["sha256sum", os.path.abspath(os.path.join(REPO_DIR, APK_PATH))])

    if call(['./verify-apk.py', reference_apk, apk]) == 0:
        print("Version '%s' was built reproducible! :)" % tag)
        sys.exit(0)
    else:
        sys.exit(1)


def prepare_repo(tag):
    if os.path.isdir(REPO_DIR):
        # get latest commits and tags from remote
        repo_call(['git', 'fetch', 'origin'])
        # checkout to latest master HEAD
        repo_call(['git', 'checkout', '-f', 'master'])
    else:
        # clone repo
        check_call(['git', 'clone', os.environ.get("REPO_URL"), REPO_DIR])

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


def fail(msg=""):
    sys.stderr.write(msg + "\n")
    sys.exit(1)


if __name__ == "__main__":
    main()

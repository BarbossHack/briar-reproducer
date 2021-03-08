#!/usr/bin/env python3

import atexit
import os
import sys
from subprocess import call, check_call, check_output
from verify_apk import verify_apk
from verify_jar import verify_jar
from utils import fail

REPO_DIR = "briar"
REFERENCE_APK_URL = 'https://briarproject.org/apk/briar-%s.apk'
REFERENCE_JAR_URL = 'https://briarproject.org/jar/briar-headless-%s.jar'
GRADLE_APK_TASK = "briar-android:assembleRelease"
GRADLE_JAR_TASK = "briar-headless:%s"
APK_PATH = "briar-android/build/outputs/apk/official/release/" + \
           "briar-android-official-release-unsigned.apk"
OLD_APK_PATH = "briar-android/build/outputs/apk/release/briar-android-release-unsigned.apk"
JAR_PATH= "briar-headless/build/libs/briar-headless-%s.jar"
BUILD_DIR = "briar-build"

JAR_FLAVOURS = [
                   {
                       "task": "x86LinuxJar",
                       "file": "linux-x86_64"
                   },
                   {
                       "task": "aarch64LinuxJar",
                       "file": "linux-aarch64"
                   },
                   {
                       "task": "armhfLinuxJar",
                       "file": "linux-armhf"
                   }
               ]


def main():
    if len(sys.argv) > 2:
        fail("Usage: %s [tag]" % sys.argv[0])
    tag = sys.argv[1] if len(sys.argv) > 1 else None

    # clone/reset repo and checkout tag
    tag = prepare_repo(tag)

    # download reference binaries (before building to detect missing file early on)
    version = tag.split('-')[1]
    apk_url = REFERENCE_APK_URL % version
    reference_apk = "briar-%s.apk" % version
    check_call(['wget', '--no-verbose', apk_url, '-O', reference_apk])

    reference_jars = list()
    if version >= "1.2.17":
        for flavour in JAR_FLAVOURS:
            suffix = flavour['file'] + "-" + version
            jar_url = REFERENCE_JAR_URL % suffix
            reference_jar = "briar-headless-%s.jar" % suffix
            reference_jars.append(reference_jar)
            if version >= "1.2.10":
                check_call(['wget', '--no-verbose', jar_url, '-O', reference_jar])
    else:
        jar_url = REFERENCE_JAR_URL % version
        reference_jar = "briar-headless-%s.jar" % version
        reference_jars.append(reference_jar)
        if version >= "1.2.10":
            check_call(['wget', '--no-verbose', jar_url, '-O', reference_jar])

    # use non-deterministic file system for building the app to detect issues
    if not os.path.exists(BUILD_DIR):
        os.makedirs(BUILD_DIR)
    check_call(['disorderfs', '--shuffle-dirents=yes', REPO_DIR, BUILD_DIR])
    atexit.register(unmount)

    # build the app
    if version >= "1.2.17":
        tasks = list()
        for flavour in JAR_FLAVOURS:
            tasks.append(GRADLE_JAR_TASK % flavour["task"])
        check_call(["./gradlew", "--no-daemon", GRADLE_APK_TASK, *tasks], cwd=BUILD_DIR)
    else:
        gradle_jar_task = "briar-headless:assemble"
        check_call(["./gradlew", "--no-daemon", GRADLE_APK_TASK, gradle_jar_task], cwd=BUILD_DIR)

    # check if both APKs match
    apk = os.path.join(BUILD_DIR, APK_PATH if version >= "1.1.0" else OLD_APK_PATH)
    if not verify_apk(reference_apk, apk):
        sys.exit(1)

    # check if jars match pairwise
    if version >= "1.2.10":
        if version >= "1.2.17":
            for i in range(len(JAR_FLAVOURS)):
                flavour = JAR_FLAVOURS[i]
                jar = os.path.join(BUILD_DIR, JAR_PATH % flavour["file"])
                if not verify_jar(reference_jars[i], jar):
                    sys.exit(1)
        else:
            jar = os.path.join(BUILD_DIR, "briar-headless/build/libs/briar-headless.jar")
            if not verify_jar(reference_jars[0], jar):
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


def unmount():
    call(['fusermount', '-u', BUILD_DIR])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3

import os
import subprocess
import sys
from utils import calc_hash, fail


def main():
    if len(sys.argv) != 3:
        fail("Usage: %s reference_jar built_jar" % sys.argv[0])
    if not verify_jar(sys.argv[1], sys.argv[2]): sys.exit(1)


def verify_jar(reference_jar, built_jar):
    if not os.path.isfile(reference_jar):
        sys.stderr.write("Cannot verify: Reference jar '%s' does not exist" % reference_jar)
        return False

    if not os.path.isfile(built_jar):
        sys.stderr.write("Cannot verify: Built jar '%s' does not exist" % built_jar)
        return False

    if calc_hash(reference_jar) != calc_hash(built_jar):
        sys.stderr.write("Mismatch detected. Trying to find reason...\n")
        subprocess.call(['diffoscope', reference_jar, built_jar])
        sys.stderr.write("Files do NOT match! :(")
        return False
    else:
        print("Files match! :)")
        return True


if __name__ == "__main__":
    main()

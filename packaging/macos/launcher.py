"""Finder entry point, including the subprocess used by Compare travel routes."""

import multiprocessing
import sys


if __name__ == "__main__":
    multiprocessing.freeze_support()
    if sys.argv[1:3] == ["-m", "scrib3.vpype_worker"]:
        from scrib3.vpype_worker import main

        del sys.argv[1:3]
    elif sys.argv[1:] == ["--check"]:
        from bundle_check import main
    else:
        from scrib3.__main__ import main
    main()

"""Quick state check of a VI while Mahesh edits it in LabVIEW.

usage: python lv_check.py "<full path to .vi>" [control name ...]

Prints the file's last save time, size and age, plus the in-memory ExecState over COM
(needs pywin32 and LabVIEW running). With control names, it also prints their current values.
"""
import os
import re
import sys
import time

STATES = {0: "BROKEN", 1: "idle (runnable)", 2: "running (top level)", 3: "running (as subVI)"}


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    path, controls = argv[1], argv[2:]
    if re.match(r"^/[a-zA-Z]/", path):  # Git Bash style /f/... -> F:\...
        path = path[1] + ":" + path[2:]
    path = os.path.abspath(path.replace("/", os.sep))  # COM needs a backslash Windows path
    if not os.path.isfile(path):
        print(f"file not found: {path}")
        return 1
    st = os.stat(path)
    age = (time.time() - st.st_mtime) / 60
    print(f"now {time.strftime('%H:%M')} | saved {time.strftime('%H:%M', time.localtime(st.st_mtime))}"
          f" ({age:.0f} min ago) | {st.st_size // 1024} KB")
    try:
        import win32com.client
        lv = win32com.client.Dispatch("LabVIEW.Application")
        vi = lv.GetVIReference(path)
        vi._FlagAsMethod("GetControlValue")
        s = vi.ExecState
        print(f"ExecState {s}: {STATES.get(s, 'unknown')}")
        for name in controls:
            try:
                print(f"  {name} = {vi.GetControlValue(name)!r}")
            except Exception as e:  # control missing or renamed: say so instead of failing
                print(f"  {name}: not readable ({e.__class__.__name__})")
    except Exception as e:
        print(f"COM check unavailable: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

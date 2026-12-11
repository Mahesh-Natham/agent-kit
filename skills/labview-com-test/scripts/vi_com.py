"""Run a LabVIEW VI from Python over COM: set inputs, run it, print outputs. No screenshots needed.

CLI:   python vi_com.py "<full path to .vi>" [--set "Label=value" ...] [--get "Label" ...] [--norun]
       values are parsed as Python literals: 1.5, True, "text", (1, 2.0, "x") for clusters, [1, 2] for arrays
Import: from vi_com import open_vi, run_vi
        vi = open_vi(path); out = run_vi(vi, {"G (W/m2)": 1000.0}, ["V (V)", "I (A)"])

Needs pywin32 and LabVIEW running with the ActiveX server enabled.
Run() uses front-panel values and ignores the connector pane, so also check the connector
(Context Help) before trusting a subVI that passes here.
"""
import ast
import os
import sys

STATES = {0: "BROKEN", 1: "idle", 2: "running (top level)", 3: "running (as subVI)"}


def open_vi(path):
    import win32com.client
    if len(path) > 2 and path[0] == "/" and path[2] == "/":  # Git Bash /f/... -> F:\...
        path = path[1] + ":" + path[2:]
    path = os.path.abspath(path.replace("/", os.sep))
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    lv = win32com.client.Dispatch("LabVIEW.Application")
    vi = lv.GetVIReference(path)
    vi._FlagAsMethod("Run", "SetControlValue", "GetControlValue")  # pywin32 late-binding quirk
    return vi


def run_vi(vi, inputs=None, outputs=(), run=True):
    """Set inputs, run once (blocking), return {label: value} for outputs. Raises if the VI is broken."""
    if vi.ExecState == 0:
        raise RuntimeError("VI is broken (ExecState 0): open its Error List")
    for k, v in (inputs or {}).items():
        vi.SetControlValue(k, v)
    if run:
        vi.Run()
    return {k: vi.GetControlValue(k) for k in outputs}


def _val(s):
    try:
        return ast.literal_eval(s)
    except (ValueError, SyntaxError):
        return s  # plain text without quotes


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    sets, gets, mode = {}, [], None
    for a in argv[2:]:
        if a in ("--set", "--get"):
            mode = a
        elif a == "--norun":
            continue
        elif mode == "--set":
            k, _, v = a.partition("=")
            sets[k] = _val(v)
        elif mode == "--get":
            gets.append(a)
    vi = open_vi(argv[1])
    print(f"ExecState {vi.ExecState}: {STATES.get(vi.ExecState, '?')}")
    for k, v in run_vi(vi, sets, gets, run="--norun" not in argv).items():
        print(f"{k} = {v!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

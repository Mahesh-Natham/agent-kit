---
name: labview-com-test
description: Tests and debugs LabVIEW VIs from Python over COM (pywin32 ActiveX), without screenshots. It sets inputs, runs the VI, reads outputs and compares them against an independent Python reference model with a tolerance, and it finds a bug by running each stage of the real chain with the real inputs. Use it whenever a subVI needs checking ("is my VI correct", "check this VI", "test the curve VI", milestone acceptance tests), when a value is wrong, NaN, zero or stuck, when a VI "runs once then stops", or before telling Mahesh a VI works. Prefer this to reading wires from screenshots, even if they only say "check it".
---

# Test LabVIEW VIs over COM

Screenshots of a block diagram are expensive and easy to misread. In the PV Emulator work, misreading a wire led to a wrong claim, and Mahesh had to say "you are hallucinating". Running the VI and reading numbers is cheap and can't be misread.

## Basics

```python
import win32com.client
lv = win32com.client.Dispatch("LabVIEW.Application")
vi = lv.GetVIReference(r"F:\...\PV Module Solve.vi")      # backslash Windows path
vi._FlagAsMethod("Run", "SetControlValue", "GetControlValue")  # pywin32 needs this
vi.SetControlValue("G (W/m2)", 1000.0)                      # exact label text, including units
vi.Run()                                                     # blocking, uses front-panel values
V = vi.GetControlValue("V (V)")
```

- **Clusters** are tuples in cluster order, nested for nested clusters. For example: `vi.SetControlValue("SessionData", (module, (Nm, Ns), (T, G, shading)))`. Map an output cluster with `dict(zip(FIELDS, vi.GetControlValue("IVCurve")))`.
- **ExecState:**
  - 0 = broken: get the Error List text from the user
  - 1 = idle
  - 2 or 3 = running
- **`Run()` ignores the connector pane.** A VI can pass here and still be wired wrong where it's called. Check the connector with Context Help, or have the user hover it.
- **Error clusters:** read `error out` and fail the test if its status is True.
- **Labels** must match exactly. If `GetControlValue` fails, the label was renamed: ask, or list the panel controls.
- LabVIEW must be running with the ActiveX server on. If `GetVIReference` returns null, the path is wrong (use a backslash Windows path) or LabVIEW isn't open.
- **Loading can block.** `GetVIReference` on a VI that isn't in memory yet can pop a LabVIEW dialog (missing subVI, version conversion), and the call then blocks forever.
  - Run COM calls with a timeout (background, or `Start-Job` + `Wait-Job -Timeout 40`).
  - If one hangs, ask the user to look at LabVIEW for a dialog, or to open the VI once first.
  - If `Run()` raises a COM exception or "ClassFactory cannot supply requested class", stop. Don't retry in a loop. Ask the user whether a dialog is open or the main VI holds that subVI, and whether you can run the check with the main VI closed.
- **Never** run the main application VI this way while the user has it running, and never run anything that switches hardware outputs unless the user asked.

`scripts/vi_com.py` wraps this, both as a CLI for quick checks and as an import:

```
python scripts/vi_com.py "F:\...\Profile Interp.vi" --set "t (s)=125.0" --get "G" "T" "done"
```

## Pattern: reference model + one check script per VI

1. **`tools/<domain>_reference.py`** implements the spec's equations **independently** in Python (numpy), the same way the spec describes them. It is not a port of the VI. Write it once per project; it also produces `tests/reference/*.csv`.
2. **`tools/check_<vi name>.py`**, one per VI under test:
   - loops over the reference cases (conditions × modules, every shipped profile …)
   - sets the inputs and runs the VI
   - computes the same metrics from both
   - prints **one line per case** and a final `WORST error x.xxx % -> PASS/FAIL (Tn <= tol)`. The tolerance and test ID come from the spec's verification section.
3. Run it after every change to that VI, and report the WORST line to the user, not the whole table.

This exact set kept the PV model honest: `pv_reference.py` plus `check_module_solve.py`, `check_string_curve.py`, `check_array_curve.py` and `check_profiles.py`.

## Debugging: run the chain, don't read the picture

When the user reports a symptom (NaN, a value that never changes, "done = 1 on the second tick", a test that stops at once):

1. **Get the real inputs:**
   - the user's session file (LastSession.ini), the profile CSV they used, or `GetControlValue` on the main VI's front panel
   - not made-up defaults
2. **Run each stage separately with those inputs,** in the order the data flows. For example: profile load → interpolation → curve → load line → control step. Find the **first** stage whose output is wrong. Tell the user what you ruled out as you go: "The I-V curve is clean at every G; next I'm checking load line."
3. If every stage is clean on its own, the bug is in the **wiring between them inside the main loop**: shift-register seeds, a constant on the wrong wire, a value reset in one event case. COM can't see inside a running loop, so ask the user for **2–3 probe values** at named places. Don't ask for a screenshot.
4. When the user brings their own analysis, test it first. Mahesh found the NaN on their own: Start test reset the previous V/I to 0. Confirm it with a run, then give the fix.
5. Keep a quick check script for that bug so it can be re-run after the fix.

## Common causes found this way

- **CSV header and comment lines** read as rows of zeros. Skip the header rows.
- **Zero seeds** in a shift register feeding a division or a log, which gives NaN that then sticks through the shift register.
- **Constants wired to the wrong wire** of the same type and colour: four orange DBL wires look the same.
- **Profile path not reaching the VI,** so it opens a file dialog.
- **Config path resolving to the wrong folder,** so defaults are used silently.

## Report

Keep the report short: which VI, which cases, the WORST error and PASS/FAIL, plus anything not covered (the connector pane, hardware I/O). If something fails, name the first stage that is wrong and the input that triggers it.

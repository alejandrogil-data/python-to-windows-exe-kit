# Python to Windows .exe kit

Turn a command-line Python script into a small Windows program with a window, packaged as a single `.exe`, without touching the script's logic. Built for the recurring request "compile my Python program for Windows and give it a window".

What you get:

- **A window** (tkinter, ships with Python, no extra dependency): one field per input (file pickers, folders, text, numbers, checkboxes), a Run button, a live log pane that shows everything your script prints, a progress indicator and a status bar. The job runs in a background thread, so the window never freezes.
- **A one-file `.exe`** built with PyInstaller, by `build.bat` on any Windows machine or by the included GitHub Actions workflow on a clean Windows runner (the `.exe` appears as a downloadable artifact of the run).
- **Tests** that run without a display, so the wiring is checked before every build.

![The generated window: file pickers, a number field, a checkbox, Run and Clear log buttons, a progress bar and a live log pane](docs/window.png)

<sub>Screenshot taken by the GitHub Actions workflow on a clean Windows runner right after building the .exe, so it always shows the current code.</sub>

## Adapt it to your script (one file)

Edit `job.py` and nothing else:

```python
FIELDS = [
    ("input_csv", "Input file", "file", ""),      # (key, label, kind, default)
    ("output_csv", "Output file", "save", ""),    # kinds: file, save, folder, text, int, float, bool
    ("min_rows", "Minimum rows", "int", 1),
    ("verbose", "Verbose log", "bool", True),
]

def run_job(values, log):
    from my_script import main_function          # your code
    main_function(values["input_csv"], values["output_csv"], ...)
    log("Done")
```

`values` arrives already converted (ints are ints, checkboxes are booleans). Anything your script `print()`s shows up in the window's log. Raise an exception and the user sees an error dialog with the message.

If your script only has a `main(argv)` with argparse, build the argv list in `run_job` and call it; the example in `example/sample_script.py` shows both styles (a function and a CLI around it).

## Build

On Windows (Python 3.10+ installed):

```
build.bat            ->  dist\My tool.exe   (no console window)
build.bat console    ->  keeps the console (handy while debugging)
```

Or push the repository to GitHub: `.github/workflows/build-windows.yml` runs the tests, builds the `.exe` on `windows-latest`, starts it once to make sure it opens, and uploads `dist\*.exe` as the artifact `windows-exe` (Actions tab → the run → Artifacts). No Windows machine needed on your side.

Rename the program in two places: `APP_TITLE` in `job.py` (window title) and `My tool` in `build.bat` / the workflow (file name). To add an icon, put `icon.ico` next to `app_gui.py` and add `--icon icon.ico` to the PyInstaller command.

## Things clients ask

- **"Windows says the file is unrecognized / SmartScreen."** Unsigned executables get that warning on first run; "More info → Run anyway" opens it. Signing certificates cost money and are the only way to remove the warning; for internal tools people usually live with it.
- **"The antivirus flags it."** One-file PyInstaller builds are sometimes flagged by heuristics. Building on a clean machine (the workflow) and avoiding UPX compression (not used here) reduces it; a false positive can be reported to the vendor.
- **32-bit Windows.** PyInstaller builds for the Python it runs on; use a 32-bit Python to produce a 32-bit `.exe`. The workflow builds 64-bit.
- **Size.** Expect 10–15 MB for a tkinter app; more with pandas/numpy. That is normal for a bundled Python runtime.
- **Dependencies.** List them in `requirements.txt`; `build.bat` and the workflow install them before building.

## Tests

```
python -m unittest discover -s tests -v
```

## License

MIT.

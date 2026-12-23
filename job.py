"""THE ONLY FILE YOU NEED TO EDIT to wrap your own script.

1. Describe the inputs your script needs in FIELDS.
2. Call your script from run_job() with those values.
Then build the .exe with build.bat (Windows) or push to GitHub and download it from the Actions tab.
"""
from __future__ import annotations

APP_TITLE = "My tool"      # window title; the .exe gets the same name (see build.bat / the workflow)
WINDOW_SIZE = "720x520"

# One entry per input: (key, label, kind, default)
# kind: "file" (open), "save" (save-as), "folder", "text", "int", "float", "bool"
FIELDS = [
    ("input_csv", "Input file", "file", ""),
    ("output_csv", "Output file", "save", ""),
    ("min_rows", "Minimum rows", "int", 1),
    ("verbose", "Verbose log", "bool", True),
]


def run_job(values: dict, log) -> None:
    """Replace the body with a call to your script.

    `values` has one entry per FIELDS key, already converted (int/float/bool/str).
    `log(text)` writes a line to the window; anything your script print()s ends up there too.
    Raise an exception to show an error dialog; return normally to show "Done".
    """
    from example.sample_script import process_csv  # the example job: swap for your own module

    stats = process_csv(values["input_csv"], values["output_csv"], min_rows=values["min_rows"], verbose=values["verbose"])
    log(f"Done: {stats['rows_in']} rows read, {stats['rows_out']} rows written to {values['output_csv']}")

import csv
import io
import queue
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import job  # noqa: E402
import kit_core  # noqa: E402
from example.sample_script import main, process_csv  # noqa: E402


class SampleScriptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.src = Path(self.tmp.name, "in.csv")
        with self.src.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["sku", "qty"])
            w.writerow(["A", "1"])
            w.writerow(["", ""])
            w.writerow(["B", "2"])

    def tearDown(self):
        self.tmp.cleanup()

    def test_blank_rows_are_dropped(self):
        out = Path(self.tmp.name, "sub", "out.csv")
        stats = process_csv(str(self.src), str(out))
        self.assertEqual(stats, {"rows_in": 3, "rows_out": 2})
        self.assertEqual(out.read_text(encoding="utf-8").strip().splitlines(), ["sku,qty", "A,1", "B,2"])

    def test_min_rows_and_missing_file(self):
        with self.assertRaises(ValueError):
            process_csv(str(self.src), str(Path(self.tmp.name, "o.csv")), min_rows=10)
        with self.assertRaises(FileNotFoundError):
            process_csv(str(Path(self.tmp.name, "nope.csv")), str(Path(self.tmp.name, "o.csv")))

    def test_cli_still_works(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            main([str(self.src), str(Path(self.tmp.name, "cli.csv")), "--verbose"])
        self.assertIn("kept 2", buf.getvalue())
        self.assertIn("'rows_out': 2", buf.getvalue())

    def test_run_job_through_the_kit_without_a_window(self):
        # The same path the window takes: raw strings in, converted values, run_job, log lines out.
        out = Path(self.tmp.name, "gui.csv")
        raw = {"input_csv": str(self.src), "output_csv": str(out), "min_rows": " 1 ", "verbose": True}
        values = kit_core.collect_values(job.FIELDS, raw.__getitem__)
        self.assertEqual(values["min_rows"], 1)
        lines = []
        q = queue.Queue()
        with redirect_stdout(kit_core.QueueWriter(q)):
            job.run_job(values, lines.append)
        self.assertTrue(out.is_file())
        self.assertIn("Done: 3 rows read, 2 rows written", lines[0])
        printed = "".join(q.queue)
        self.assertIn("kept 2", printed)


class KitPlumbingTests(unittest.TestCase):
    def test_coerce_types(self):
        self.assertEqual(kit_core.coerce("int", " 7 "), 7)
        self.assertEqual(kit_core.coerce("float", "2,5"), 2.5)
        self.assertIs(kit_core.coerce("bool", 1), True)
        self.assertEqual(kit_core.coerce("file", " C:\\x.csv "), "C:\\x.csv")
        with self.assertRaises(ValueError):
            kit_core.coerce("int", "abc")
        with self.assertRaises(ValueError):
            kit_core.coerce("date", "2026-01-01")

    def test_collect_values_names_the_field_in_the_error(self):
        fields = [("n", "Number of copies", "int", 1)]
        with self.assertRaisesRegex(ValueError, "Number of copies"):
            kit_core.collect_values(fields, lambda k: "x")

    def test_print_output_is_forwarded_to_the_queue(self):
        q = queue.Queue()
        with redirect_stdout(kit_core.QueueWriter(q)):
            print("hello", 42)
        self.assertEqual("".join(q.queue), "hello 42\n")

    def test_fields_in_job_are_well_formed(self):
        kit_core.validate_fields(job.FIELDS)
        with self.assertRaises(ValueError):
            kit_core.validate_fields([("a", "A", "int", 1), ("a", "B", "text", "")])
        with self.assertRaises(ValueError):
            kit_core.validate_fields([("a", "A", "int", "not a number")])


if __name__ == "__main__":
    unittest.main()

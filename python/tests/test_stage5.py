import csv
import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from nbtk import __version__
from nbtk.assets import inventory
from nbtk.backup import backup, load_manifest, verify
from nbtk.cli import main
from nbtk.compare import compare
from nbtk.config import load_config
from nbtk.dashboard import render
from nbtk.export import export_report
from nbtk.integrity import sha256_file, verify_file
from nbtk.jsonlog import emit
from nbtk.paths import safe_parts
from nbtk.restore import restore


class TempCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def put(self, name, data=b"x"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()


class ConfigTests(TempCase):
    def test_defaults(self):
        self.assertEqual(load_config()["budget_mb"], 512)

    def test_load_nbtk_table(self):
        path = self.put("northbound.toml", b"[nbtk]\nbudget_mb=99\nmax_texture_size=2048\n")
        self.assertEqual(load_config(path)["budget_mb"], 99)
        self.assertEqual(load_config(path)["max_texture_size"], 2048)

    def test_top_level_table_supported(self):
        path = self.put("northbound.toml", b"budget_mb=7\n")
        self.assertEqual(load_config(path)["budget_mb"], 7)

    def test_invalid_integer(self):
        path = self.put("northbound.toml", b"[nbtk]\nbudget_mb=-1\n")
        with self.assertRaises(ValueError):
            load_config(path)

    def test_invalid_log_file_type(self):
        path = self.put("northbound.toml", b"[nbtk]\nlog_file=42\n")
        with self.assertRaises(ValueError):
            load_config(path)

    def test_missing_config(self):
        with self.assertRaises(OSError):
            load_config(self.root / "missing.toml")


class ExportTests(TempCase):
    def test_json_export(self):
        out = self.root / "r.json"
        export_report({"a": 1}, out)
        self.assertEqual(json.loads(out.read_text()), {"a": 1})

    def test_csv_export(self):
        out = self.root / "r.csv"
        export_report({"a": {"b": 2}}, out, "csv")
        with out.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(rows[0]["path"], "a.b")
        self.assertEqual(rows[0]["value"], "2")

    def test_invalid_format(self):
        with self.assertRaises(ValueError):
            export_report({}, self.root / "x", "xml")

    def test_nested_dict_paths(self):
        out = self.root / "r.csv"
        export_report({"x": {"y": {"z": 3}}}, out, "csv")
        self.assertIn("x.y.z", (self.root / "r.csv").read_text())

    def test_list_index_paths(self):
        out = self.root / "r.csv"
        export_report({"x": [4]}, out, "csv")
        self.assertIn("x.0", out.read_text())

    def test_empty_list(self):
        out = self.root / "r.csv"
        export_report({"x": []}, out, "csv")
        self.assertIn("[]", out.read_text())


class LogTests(TempCase):
    def test_json_line(self):
        path = self.root / "log.jsonl"
        emit(path, "command_end", command="health")
        record = json.loads(path.read_text().strip())
        self.assertEqual(record["event"], "command_end")
        self.assertEqual(record["command"], "health")

    def test_no_path_is_noop(self):
        emit(None, "command_end")

    def test_multiple_records(self):
        path = self.root / "log.jsonl"
        emit(path, "start")
        emit(path, "end")
        self.assertEqual(len(path.read_text().splitlines()), 2)


class InventoryTests(TempCase):
    def test_categories(self):
        self.put("a.png")
        self.put("b.wav")
        self.put("c.fbx")
        self.put("d.uasset")
        result = inventory(self.root)
        self.assertEqual(result["categories"], {"texture": 1, "audio": 1, "model": 1,
                                                "unreal": 1})

    def test_extension_counts(self):
        self.put("a.png")
        self.put("sub/b.png")
        self.assertEqual(inventory(self.root)["extensions"][".png"], 2)

    def test_other_category(self):
        self.put("a.bin")
        self.assertEqual(inventory(self.root)["categories"]["other"], 1)

    def test_file_count(self):
        self.put("a.png")
        self.put("b.txt")
        self.assertEqual(inventory(self.root)["file_count"], 2)

    def test_missing_directory(self):
        with self.assertRaises(ValueError):
            inventory(self.root / "missing")


class IntegrityTests(TempCase):
    def test_sha256_file(self):
        path = self.put("a", b"abc")
        self.assertEqual(sha256_file(path), hashlib.sha256(b"abc").hexdigest())

    def test_verify_good(self):
        path = self.put("a", b"abc")
        self.assertTrue(verify_file(path, hashlib.sha256(b"abc").hexdigest()))

    def test_verify_bad(self):
        path = self.put("a", b"abc")
        self.assertFalse(verify_file(path, "0" * 64))

    def test_uppercase_digest(self):
        path = self.put("a", b"abc")
        self.assertTrue(verify_file(path, hashlib.sha256(b"abc").hexdigest().upper()))


class PathTests(unittest.TestCase):
    def test_valid_parts(self):
        self.assertEqual(safe_parts("a/b"), ["a", "b"])

    def test_empty(self):
        with self.assertRaises(ValueError):
            safe_parts("")

    def test_absolute(self):
        with self.assertRaises(ValueError):
            safe_parts("/a")

    def test_traversal(self):
        with self.assertRaises(ValueError):
            safe_parts("a/../b")

    def test_windows_path(self):
        with self.assertRaises(ValueError):
            safe_parts("C:/x")


class HardenedManifestTests(TempCase):
    def setUp(self):
        super().setUp()
        self.source = self.root / "src"
        self.source.mkdir()
        self.put("src/a", b"a")
        self.backup = self.root / "backup"
        backup(self.source, self.backup)
        self.manifest = self.backup / "manifest.json"

    def edit(self, change):
        data = json.loads(self.manifest.read_text())
        change(data)
        self.manifest.write_text(json.dumps(data))

    def test_bad_sha256_rejected(self):
        self.edit(lambda d: d["files"][0].update(sha256="x"))
        with self.assertRaises(ValueError):
            load_manifest(self.backup)

    def test_negative_size_rejected(self):
        self.edit(lambda d: d["files"][0].update(size=-1))
        with self.assertRaises(ValueError):
            load_manifest(self.backup)

    def test_directory_type_rejected(self):
        self.edit(lambda d: d.update(directories=[3]))
        with self.assertRaises(ValueError):
            load_manifest(self.backup)

    def test_duplicate_directory_rejected(self):
        self.edit(lambda d: d.update(directories=["A", "a"]))
        with self.assertRaises(ValueError):
            load_manifest(self.backup)

    def test_duplicate_file_case_rejected(self):
        self.edit(lambda d: d["files"].append(dict(d["files"][0], path="A")))
        with self.assertRaises(ValueError):
            load_manifest(self.backup)

    def test_malformed_json_rejected(self):
        self.manifest.write_text("{")
        with self.assertRaises(json.JSONDecodeError):
            load_manifest(self.backup)

    def test_unknown_version_rejected(self):
        self.edit(lambda d: d.update(version=99))
        with self.assertRaises(ValueError):
            load_manifest(self.backup)

    def test_unlisted_extra_is_reported(self):
        self.put("backup/files/extra", b"x")
        self.assertEqual(verify(self.backup)["problems"][0]["problem"], "unlisted")

    def test_corrupt_restore_rejected(self):
        self.put("backup/files/a", b"bad")
        with self.assertRaises(ValueError):
            restore(self.backup, self.root / "restored")

    def test_empty_directory_preserved(self):
        (self.source / "empty").mkdir()
        backup(self.source, self.root / "backup2")
        restore(self.root / "backup2", self.root / "restored")
        self.assertTrue((self.root / "restored" / "empty").is_dir())


class DashboardTests(TempCase):
    def test_theme_toggle(self):
        self.assertIn('id="theme"', render({}))

    def test_category_filter(self):
        self.assertIn('id="category"', render({}))

    def test_severity_chart(self):
        self.assertIn('id="chart"', render({}))

    def test_mobile_layout(self):
        self.assertIn("@media(max-width:36rem)", render({}))

    def test_no_external_urls(self):
        page = render({})
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)

    def test_hostile_html_escaped(self):
        page = render({"findings": [{"severity": "warning", "code": "X",
                                     "subject": "<script>alert(1)</script>"}]})
        self.assertNotIn("<script>alert", page)
        self.assertIn("&lt;script&gt;", page)

    def test_csp(self):
        self.assertIn("default-src 'none'", render({}))

    def test_geometry_category(self):
        page = render({"findings": [{"severity": "warning", "code": "MISSING_MESH",
                                     "subject": "x"}]})
        self.assertIn('data-category="geometry"', page)


class CliStage5Tests(TempCase):
    def test_config_error_no_traceback(self):
        path = self.put("bad.toml", b"[nbtk]\nbudget_mb=-1\n")
        code, _, err = self.run_cli("--config", path, "audit", self.root)
        self.assertEqual(code, 1)
        self.assertNotIn("Traceback", err)

    def test_export_csv(self):
        report = self.put("r.json", b'{"a":1}')
        code, _, _ = self.run_cli("export", report, "--format", "csv", "-o", self.root / "r.csv")
        self.assertEqual(code, 0)
        self.assertIn("a", (self.root / "r.csv").read_text())

    def test_inventory_cli(self):
        self.put("a.png")
        code, out, _ = self.run_cli("inventory", self.root)
        self.assertEqual(code, 0)
        self.assertIn('"texture"', out)

    def test_structured_log(self):
        log = self.root / "log.jsonl"
        code, _, _ = self.run_cli("--log-file", log, "inventory", self.root)
        self.assertEqual(code, 0)
        self.assertIn('"event": "command_end"', log.read_text())

    def test_version(self):
        with self.assertRaises(SystemExit) as exc:
            main(["--version"])
        self.assertEqual(exc.exception.code, 0)

    def test_missing_report_error(self):
        code, _, err = self.run_cli("dashboard", self.root / "missing.json", "-o", self.root / "x.html")
        self.assertEqual(code, 1)
        self.assertIn("nbtk:", err)

    def test_invalid_config_log_file(self):
        path = self.put("bad.toml", b"[nbtk]\nlog_file=5\n")
        code, _, err = self.run_cli("--config", path, "inventory", self.root)
        self.assertEqual(code, 1)
        self.assertIn("log_file", err)


class CompareStage5Tests(unittest.TestCase):
    def test_dict_key_add_remove(self):
        result = compare({"a": 1}, {"b": 2})
        self.assertEqual(result["added"], [["b"]])
        self.assertEqual(result["removed"], [["a"]])

    def test_list_length_change(self):
        result = compare({"a": [1]}, {"a": [1, 2]})
        self.assertEqual(result["added"], [["a", 1]])

    def test_numeric_delta(self):
        result = compare({"a": 1}, {"a": 4})
        self.assertEqual(result["changes"][0]["delta"], 3)


if __name__ == "__main__":
    unittest.main()

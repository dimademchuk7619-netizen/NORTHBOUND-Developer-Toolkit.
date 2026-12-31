import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from nbtk import backup as backup_module
from nbtk.backup import backup, verify
from nbtk.paths import safe_parts
from nbtk.restore import restore


class BackupCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / "project"
        (self.source / "Content").mkdir(parents=True)
        (self.source / "Empty").mkdir()
        (self.source / "Content" / "a.uasset").write_bytes(b"asset")
        self.copy = self.root / "copy"
        self.out = self.root / "out"

    def make(self):
        return backup(self.source, self.copy)

    def edit_manifest(self, change):
        path = self.copy / "manifest.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    def leftovers(self):
        return [p for p in self.root.iterdir() if "partial" in p.name]

    def test_round_trip_keeps_bytes_and_empty_folders(self):
        self.make()
        self.assertEqual(restore(self.copy, self.out)["restored"], 1)
        self.assertEqual((self.out / "Content" / "a.uasset").read_bytes(), b"asset")
        self.assertTrue((self.out / "Empty").is_dir())

    def test_source_is_unchanged(self):
        before = sorted(p.relative_to(self.source) for p in self.source.rglob("*"))
        self.make()
        self.assertEqual(before, sorted(p.relative_to(self.source) for p in self.source.rglob("*")))

    def test_verify_clean(self):
        self.make()
        self.assertTrue(verify(self.copy)["ok"])

    def test_corrupted_file_blocks_restore(self):
        self.make()
        (self.copy / "files" / "Content" / "a.uasset").write_bytes(b"ASSET")
        self.assertEqual(verify(self.copy)["problems"][0]["problem"], "corrupted")
        with self.assertRaises(ValueError):
            restore(self.copy, self.out)
        self.assertFalse(self.out.exists())

    def test_missing_file(self):
        self.make()
        (self.copy / "files" / "Content" / "a.uasset").unlink()
        self.assertEqual(verify(self.copy)["problems"][0]["problem"], "missing")

    def test_unlisted_file_reported_but_not_restored(self):
        self.make()
        (self.copy / "files" / "extra").write_text("x")
        self.assertEqual(verify(self.copy)["problems"][0]["problem"], "unlisted")
        restore(self.copy, self.out)
        self.assertFalse((self.out / "extra").exists())

    def test_old_manifest_without_new_keys(self):
        self.make()
        def strip(data):
            for key in ("directories", "created_utc", "tool_version"):
                del data[key]
        self.edit_manifest(strip)
        self.assertEqual(restore(self.copy, self.out)["restored"], 1)

    def test_unknown_version(self):
        self.make()
        self.edit_manifest(lambda d: d.update(version=2))
        with self.assertRaises(ValueError):
            verify(self.copy)

    def test_malformed_entry(self):
        self.make()
        self.edit_manifest(lambda d: d.update(files=["oops"]))
        with self.assertRaises(ValueError):
            verify(self.copy)

    def test_traversal_in_manifest(self):
        self.make()
        self.edit_manifest(lambda d: d["files"][0].update(path="../evil"))
        with self.assertRaises(ValueError):
            restore(self.copy, self.out)

    def test_traversal_in_directories(self):
        self.make()
        self.edit_manifest(lambda d: d.update(directories=["../evil"]))
        with self.assertRaises(ValueError):
            restore(self.copy, self.out)
        self.assertFalse((self.root / "evil").exists())

    def test_duplicate_manifest_path(self):
        self.make()
        self.edit_manifest(lambda d: d["files"].append(dict(d["files"][0])))
        with self.assertRaises(ValueError):
            verify(self.copy)

    def test_unsafe_names(self):
        for name in ("", "/abs", "a/../b", "C:/x", "a\\b", "dot.", "space ", "a//b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                safe_parts(name)

    def test_existing_backup_not_overwritten(self):
        self.copy.mkdir()
        with self.assertRaises(FileExistsError):
            self.make()

    def test_existing_restore_target_not_overwritten(self):
        self.make()
        self.out.mkdir()
        (self.out / "keep").write_text("mine")
        with self.assertRaises(FileExistsError):
            restore(self.copy, self.out)
        self.assertEqual((self.out / "keep").read_text(), "mine")

    def test_backup_inside_source_rejected(self):
        with self.assertRaises(ValueError):
            backup(self.source, self.source / "copy")

    def test_restore_inside_backup_rejected(self):
        self.make()
        with self.assertRaises(ValueError):
            restore(self.copy, self.copy / "out")

    def test_interrupted_backup_leaves_nothing(self):
        with mock.patch.object(backup_module, "copy_checked", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.make()
        self.assertFalse(self.copy.exists())
        self.assertEqual(self.leftovers(), [])

    def test_interrupted_restore_leaves_nothing(self):
        self.make()
        with mock.patch("nbtk.restore.copy_checked", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                restore(self.copy, self.out)
        self.assertFalse(self.out.exists())
        self.assertEqual(self.leftovers(), [])

    @unittest.skipIf(os.name == "nt", "such names cannot be created on Windows")
    def test_unrestorable_name_rejected_at_backup_time(self):
        (self.source / "bad.").write_text("x")
        with self.assertRaises(ValueError):
            self.make()
        self.assertFalse(self.copy.exists())

    @unittest.skipIf(os.name == "nt", "symlinks need privileges on Windows")
    def test_symlink_in_source_rejected(self):
        (self.source / "link").symlink_to(self.root)
        with self.assertRaises(ValueError):
            self.make()


if __name__ == "__main__":
    unittest.main()

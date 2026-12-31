import io
import json
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from nbtk import clipboard
from nbtk.analyze import analyze, analyze_file
from nbtk.assets import find_duplicates
from nbtk.cli import main
from nbtk.compare import compare
from nbtk.dashboard import render, write
from nbtk.health import health
from nbtk.textures import analyze_textures, estimate_bytes, image_size

sys.path.append(str(Path(__file__).resolve().parents[2]))
from blender.scene_audit import mesh_metrics  # noqa: E402


def png(width, height):
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", width, height)


class TempCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()


class TextureTests(TempCase):
    def test_png_header(self):
        self.assertEqual(tuple(image_size(self.put("a.png", png(64, 32)))), (64, 32))

    def test_tga_header(self):
        header = bytes([0, 0, 2]) + bytes(9) + struct.pack("<HH", 8, 4) + bytes(8)
        self.assertEqual(tuple(image_size(self.put("a.tga", header))), (8, 4))

    def test_jpeg_header(self):
        data = b"\xff\xd8\xff\xe0\x00\x04ab\xff\xc0\x00\x11\x08\x00\x10\x00\x20" + bytes(12)
        self.assertEqual(image_size(self.put("a.jpg", data)), (32, 16))

    def test_mip_chain(self):
        self.assertEqual(estimate_bytes(2, 2), 20)

    def test_findings_and_budget(self):
        self.put("big.png", png(8192, 8192))
        self.put("odd.png", png(100, 64))
        codes = {f["code"] for f in analyze_textures(self.root, budget_mb=1)["findings"]}
        self.assertEqual(codes, {"TEXTURE_OVERSIZE", "TEXTURE_NPOT", "TEXTURE_BUDGET"})

    def test_broken_image_is_reported(self):
        self.put("broken.png", b"nope")
        self.assertEqual(len(analyze_textures(self.root)["errors"]), 1)


class AnalyzeTests(TempCase):
    def codes(self, report):
        return [f["code"] for f in analyze(report)["findings"]]

    def test_missing_mesh(self):
        self.assertEqual(self.codes({"missing_static_mesh_components": ["A"]}), ["MISSING_MESH"])

    def test_shadow_limit(self):
        self.assertEqual(self.codes({"lights": [{"cast_shadows": True}] * 4}), [])
        self.assertEqual(self.codes({"lights": [{"cast_shadows": True}] * 5}), ["SHADOW_LIGHTS"])

    def test_translucent_material(self):
        report = {"materials_detail": {"M": {"blend_mode": "BlendMode.BLEND_TRANSLUCENT"}}}
        self.assertEqual(self.codes(report), ["MATERIAL_TRANSLUCENT"])

    def test_geometry_findings_have_advice(self):
        result = analyze({"geometry": [{"name": "m", "ngons": 2, "uv_layers": 0}]})
        self.assertEqual([r["code"] for r in result["recommendations"]], ["NGONS", "NO_UV"])

    def test_log_with_markers(self):
        path = self.put("log.txt", b'noise\nNB_REPORT_BEGIN\n{}\nNB_REPORT_END\nmore')
        self.assertEqual(analyze_file(path)["findings"], [])

    def test_non_object(self):
        with self.assertRaises(ValueError):
            analyze([])

    def test_mesh_metrics_on_stand_in_data(self):
        # Plain stand-in objects: this checks the math, not Blender itself.
        face = SimpleNamespace(edge_keys=[(0, 1), (1, 2), (0, 2)], area=0.5, vertices=[0, 1, 2])
        edges = [SimpleNamespace(vertices=k) for k in face.edge_keys]
        mesh = SimpleNamespace(polygons=[face], edges=edges, vertices=[0, 1, 2, 3], uv_layers=[])
        result = mesh_metrics(mesh)
        self.assertEqual((result["open_edges"], result["loose_vertices"], result["ngons"]), (3, 1, 0))


class ProjectTests(TempCase):
    def project(self, data):
        self.put("Demo.uproject", json.dumps(data).encode())
        self.put("Config/DefaultEngine.ini", b"")

    def test_engine_and_duplicate_plugin(self):
        self.project({"EngineAssociation": "5.3", "Plugins": [{"Name": "A"}, {"Name": "A"}]})
        self.assertEqual({f["code"] for f in health(self.root)["findings"]},
                         {"ENGINE_VERSION", "DUPLICATE_PLUGIN"})

    def test_content_without_maps(self):
        self.project({})
        self.put("Content/a.uasset", b"x")
        self.assertEqual(health(self.root)["findings"][0]["code"], "NO_MAPS")

    def test_bad_descriptor_shape(self):
        self.project({"Modules": [{}]})
        with self.assertRaises(ValueError):
            health(self.root)

    def test_duplicates_detected(self):
        self.put("a", b"same")
        self.put("sub/b", b"same")
        self.assertEqual(find_duplicates(self.root)[0]["files"], ["a", "sub/b"])


class CompareAndDashboardTests(TempCase):
    def test_added_and_removed(self):
        result = compare({"a": 1}, {"b": 1})
        self.assertEqual((result["added"], result["removed"]), ([["b"]], [["a"]]))

    def test_lists_are_compared(self):
        self.assertEqual(compare({"a": [1]}, {"a": [2]})["changes"][0]["path"], ["a", 0])

    def test_csp_and_no_external_urls(self):
        page = render({})
        self.assertIn("default-src 'none'", page)
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)

    def test_hostile_values_escaped(self):
        hostile = '"><script>x()</script>'
        page = render({"score": hostile, hostile: 1,
                       "findings": [{"severity": hostile, "code": "c", "subject": hostile}]})
        self.assertEqual(page.count("<script>"), 1)

    def test_no_overwrite(self):
        path = self.put("r.html", b"mine")
        with self.assertRaises(FileExistsError):
            write({}, path)
        self.assertEqual(path.read_bytes(), b"mine")


class CliTests(TempCase):
    def test_backup_verify_restore(self):
        self.put("src/a", b"1")
        for args in (("backup", self.root / "src", self.root / "b"), ("verify", self.root / "b"),
                     ("restore", self.root / "b", self.root / "r")):
            self.assertEqual(self.run_cli(*args)[0], 0)

    def test_verify_failure_exit_code(self):
        self.put("src/a", b"1")
        self.run_cli("backup", self.root / "src", self.root / "b")
        self.put("b/files/a", b"2")
        self.assertEqual(self.run_cli("verify", self.root / "b")[0], 2)

    def test_error_is_reported_without_traceback(self):
        code, _, err = self.run_cli("health", self.root)
        self.assertEqual(code, 1)
        self.assertIn(".uproject", err)

    def test_audit_and_duplicates(self):
        self.assertEqual(self.run_cli("audit", self.root)[0], 0)
        self.assertIn('"duplicates"', self.run_cli("duplicates", self.root)[1])

    def test_textures_to_dashboard(self):
        self.put("t/a.png", png(4, 4))
        report = self.put("r.json", self.run_cli("textures", self.root / "t")[1].encode())
        self.assertEqual(self.run_cli("dashboard", report, "-o", self.root / "d.html")[0], 0)
        self.assertIn("Textures", (self.root / "d.html").read_text(encoding="utf-8"))

    def test_copy_receives_errors(self):
        with mock.patch.object(clipboard, "copy", return_value=True) as copy:
            self.run_cli("--copy", "health", self.root)
        self.assertIn("nbtk:", copy.call_args.args[0])

    def test_clipboard_unavailable(self):
        with mock.patch("shutil.which", return_value=None):
            self.assertFalse(clipboard.copy("x"))
            self.assertIn("unavailable", self.run_cli("--copy", "audit", self.root)[2])


if __name__ == "__main__":
    unittest.main()

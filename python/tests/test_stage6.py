import io
import json
import struct
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from nbtk.advanced import (PROFILES, analyze_assets, analyze_geometry, analyze_lighting,
                           analyze_materials, extended_compare)
from nbtk.benchmark import benchmark
from nbtk.cache import JsonCache
from nbtk.cli import main
from nbtk.gui_arch import gui_architecture
from nbtk.parallel import scan_parallel


def png(width, height):
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", width, height)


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


class AdvancedAnalyzerTests(TempCase):
    def test_asset_count(self):
        self.put("a.png", png(8, 8)); self.put("b.fbx")
        self.assertEqual(analyze_assets(self.root)["asset_count"], 2)

    def test_category_texture(self):
        self.put("a.png", png(8, 8))
        self.assertEqual(analyze_assets(self.root)["categories"]["texture"], 1)

    def test_category_geometry(self):
        self.put("a.fbx")
        self.assertEqual(analyze_assets(self.root)["categories"]["geometry"], 1)

    def test_category_material(self):
        self.put("a.mtl")
        self.assertEqual(analyze_assets(self.root)["categories"]["material"], 1)

    def test_category_audio(self):
        self.put("a.wav")
        self.assertEqual(analyze_assets(self.root)["categories"]["audio"], 1)

    def test_category_unreal(self):
        self.put("a.uasset")
        self.assertEqual(analyze_assets(self.root)["categories"]["unreal"], 1)

    def test_extension_count(self):
        self.put("a.png", png(8, 8)); self.put("b.png", png(8, 8))
        self.assertEqual(analyze_assets(self.root)["extensions"][".png"], 2)

    def test_bytes_category(self):
        self.put("a.png", png(8, 8))
        self.assertGreater(analyze_assets(self.root)["bytes_by_category"]["texture"], 0)

    def test_texture_vram_estimate(self):
        self.put("a.png", png(8, 8))
        self.assertGreater(analyze_assets(self.root)["estimated_vram_bytes"], 0)

    def test_texture_vram_mb(self):
        self.put("a.png", png(8, 8))
        self.assertGreaterEqual(analyze_assets(self.root)["estimated_vram_mb"], 0)

    def test_texture_count(self):
        self.put("a.png", png(8, 8)); self.put("b.jpg", b"\xff\xd8")
        self.assertEqual(analyze_assets(self.root)["texture_count"], 2)

    def test_heuristic_policy(self):
        self.assertIn("heuristic", analyze_assets(self.root)["measurement_policy"])

    def test_unused_policy(self):
        self.assertIn("never deleted", analyze_assets(self.root)["unused_policy"])

    def test_potential_unused_texture(self):
        self.put("tex/a.png", png(8, 8))
        self.assertIn("tex/a.png", analyze_assets(self.root)["potentially_unused"])

    def test_dependency_target(self):
        self.put("tex/a.png", png(8, 8))
        self.put("project.json", b'{"ref":"tex/a.png"}')
        deps = analyze_assets(self.root)["dependencies"]
        self.assertEqual(deps[0]["targets"], ["tex/a.png"])

    def test_dependency_source(self):
        self.put("project.json", b'{"ref":"tex/a.png"}')
        self.assertEqual(analyze_assets(self.root)["dependencies"][0]["source"], "project.json")

    def test_unresolved_dependency(self):
        self.put("project.json", b'{"ref":"missing/a.png"}')
        self.assertGreater(len(analyze_assets(self.root)["dependencies"][0]["unresolved"]), 0)

    def test_profile_medium(self):
        self.assertEqual(analyze_assets(self.root, "MEDIUM")["profile"], "MEDIUM")

    def test_profile_lowercase(self):
        self.assertEqual(analyze_assets(self.root, "high")["profile"], "HIGH")

    def test_unknown_profile(self):
        with self.assertRaises(ValueError):
            analyze_assets(self.root, "EXTREME")

    def test_missing_root(self):
        with self.assertRaises(ValueError):
            analyze_assets(self.root / "missing")

    def test_profile_values(self):
        self.assertEqual(analyze_assets(self.root, "AAA")["optimization_profile"],
                         PROFILES["AAA"])

    def test_schema(self):
        self.assertEqual(analyze_assets(self.root)["schema"], "northbound-advanced-v1")

    def test_assets_sha256(self):
        self.put("a.fbx", b"abc")
        self.assertEqual(len(analyze_assets(self.root)["assets"][0]["sha256"]), 64)

    def test_asset_kind(self):
        self.put("a.fbx")
        self.assertEqual(analyze_assets(self.root)["assets"][0]["kind"], "heuristic")

    def test_cache_hit(self):
        cache = JsonCache(self.root.parent / ("cache-" + self.root.name))
        first = analyze_assets(self.root, cache=cache)
        self.put("later.fbx")
        second = analyze_assets(self.root, cache=cache)
        self.assertEqual(first["asset_count"], 0)
        self.assertEqual(second["asset_count"], 1)

    def test_cache_miss_after_key_change(self):
        cache = JsonCache(self.root / "cache")
        analyze_assets(self.root, "LOW", cache=cache)
        self.assertEqual(analyze_assets(self.root, "HIGH", cache=cache)["profile"], "HIGH")

    def test_parallel_workers(self):
        self.put("a.fbx")
        self.assertEqual(analyze_assets(self.root, workers=2)["asset_count"], 1)

    def test_empty_project(self):
        self.assertEqual(analyze_assets(self.root)["asset_count"], 0)


class ParallelTests(TempCase):
    def test_scan_file(self):
        self.put("a", b"abc")
        self.assertEqual(scan_parallel(self.root)[0]["size"], 3)

    def test_scan_sha256(self):
        self.put("a", b"abc")
        self.assertEqual(len(scan_parallel(self.root)[0]["sha256"]), 64)

    def test_scan_workers_one(self):
        self.put("a")
        self.assertEqual(len(scan_parallel(self.root, workers=1)), 1)

    def test_scan_workers_four(self):
        self.put("a"); self.put("b")
        self.assertEqual(len(scan_parallel(self.root, workers=4)), 2)

    def test_scan_max_files_zero(self):
        self.put("a"); self.put("b")
        self.assertEqual(len(scan_parallel(self.root, max_files=0)), 2)

    def test_scan_max_files_one(self):
        self.put("a"); self.put("b")
        self.assertEqual(len(scan_parallel(self.root, max_files=1)), 1)

    def test_scan_missing_root(self):
        with self.assertRaises(ValueError):
            scan_parallel(self.root / "missing")

    def test_scan_empty(self):
        self.assertEqual(scan_parallel(self.root), [])

    def test_scan_nested(self):
        self.put("sub/a")
        parts = Path(scan_parallel(self.root)[0]["path"]).parts
        self.assertEqual(parts[-2:], ("sub", "a"))

    def test_scan_error_entry(self):
        self.put("a")
        self.assertEqual(scan_parallel(self.root)[0]["sha256"] is not None, True)


class CacheTests(TempCase):
    def test_cache_set_get(self):
        cache = JsonCache(self.root / "cache")
        cache.set("k", {"a": 1})
        self.assertEqual(cache.get("k"), {"a": 1})

    def test_cache_miss(self):
        cache = JsonCache(self.root / "cache")
        self.assertIsNone(cache.get("missing"))

    def test_cache_overwrite(self):
        cache = JsonCache(self.root / "cache")
        cache.set("k", {"a": 1}); cache.set("k", {"a": 2})
        self.assertEqual(cache.get("k"), {"a": 2})

    def test_cache_unicode(self):
        cache = JsonCache(self.root / "cache")
        cache.set("k", {"name": "NORTHBOUND"})
        self.assertEqual(cache.get("k")["name"], "NORTHBOUND")

    def test_cache_list(self):
        cache = JsonCache(self.root / "cache")
        cache.set("k", [1, 2])
        self.assertEqual(cache.get("k"), [1, 2])

    def test_cache_directory_created(self):
        cache = JsonCache(self.root / "new" / "cache")
        cache.set("k", {})
        self.assertTrue((self.root / "new" / "cache").is_dir())

    def test_cache_corrupt_miss(self):
        cache = JsonCache(self.root / "cache")
        cache.set("k", {})
        cache._path("k").write_text("{")
        self.assertIsNone(cache.get("k"))

    def test_cache_key_isolation(self):
        cache = JsonCache(self.root / "cache")
        cache.set("a", 1); cache.set("b", 2)
        self.assertEqual((cache.get("a"), cache.get("b")), (1, 2))


class BenchmarkTests(TempCase):
    def test_benchmark_files(self):
        self.put("a")
        self.assertEqual(benchmark(self.root, repeats=1)["files"], 1)

    def test_benchmark_repeats(self):
        self.put("a")
        self.assertEqual(benchmark(self.root, repeats=2)["repeats"], 2)

    def test_benchmark_sha_samples(self):
        self.put("a")
        self.assertEqual(len(benchmark(self.root, repeats=2)["sha256_seconds"]["samples"]), 2)

    def test_benchmark_scan_samples(self):
        self.put("a")
        self.assertEqual(len(benchmark(self.root, repeats=2)["parallel_scan_seconds"]["samples"]), 2)

    def test_benchmark_workers(self):
        self.put("a")
        self.assertEqual(benchmark(self.root, repeats=1, workers=2)["workers"], 2)

    def test_benchmark_policy(self):
        self.assertIn("real local", benchmark(self.root, repeats=1)["measurement_policy"])

    def test_benchmark_invalid_repeats(self):
        with self.assertRaises(ValueError):
            benchmark(self.root, repeats=0)

    def test_benchmark_missing_root(self):
        with self.assertRaises(ValueError):
            benchmark(self.root / "missing", repeats=1)


class GeometryTests(unittest.TestCase):
    def test_polygon_count(self):
        self.assertEqual(analyze_geometry({"geometry": [{"polygons": 7}]})["polygon_count"], 7)

    def test_polygon_budget_finding(self):
        self.assertEqual(analyze_geometry({"geometry": [{"polygons": 11}]}, 10)["findings"][0]["code"],
                         "POLYGON_BUDGET")

    def test_polygon_budget_ok(self):
        self.assertEqual(analyze_geometry({"geometry": [{"polygons": 10}]}, 10)["findings"], [])

    def test_triangle_count_alias(self):
        self.assertEqual(analyze_geometry({"geometry": [{"triangle_count": 5}]})["polygon_count"], 5)

    def test_non_object_report(self):
        with self.assertRaises(ValueError):
            analyze_geometry([])

    def test_geometry_not_list(self):
        with self.assertRaises(ValueError):
            analyze_geometry({"geometry": {}})

    def test_negative_polygon(self):
        with self.assertRaises(ValueError):
            analyze_geometry({"geometry": [{"polygons": -1}]})

    def test_mesh_name(self):
        self.assertEqual(analyze_geometry({"geometry": [{"name": "M", "polygons": 1}]})["meshes"][0]["name"],
                         "M")


class MaterialLightingTests(unittest.TestCase):
    def test_material_count(self):
        self.assertEqual(analyze_materials({"materials_detail": {"M": {}}})["material_count"], 1)

    def test_material_slots(self):
        result = analyze_materials({"materials_detail": {"M": {"slots": 5}}})
        self.assertEqual(result["findings"][0]["code"], "MATERIAL_SLOTS")

    def test_translucent(self):
        result = analyze_materials({"materials_detail": {"M": {"blend_mode": "TRANSLUCENT"}}})
        self.assertEqual(result["findings"][0]["code"], "MATERIAL_TRANSLUCENT")

    def test_material_non_object(self):
        with self.assertRaises(ValueError):
            analyze_materials([])

    def test_lighting_count(self):
        self.assertEqual(analyze_lighting({"lights": [{}, {}]})["light_count"], 2)

    def test_shadow_finding(self):
        result = analyze_lighting({"lights": [{"cast_shadows": True}] * 5}, 4)
        self.assertEqual(result["findings"][0]["code"], "SHADOW_LIGHTS")

    def test_movable_finding(self):
        result = analyze_lighting({"lights": [{"mobility": "MOVABLE"}] * 5}, 4)
        self.assertEqual(result["findings"][0]["code"], "MOVABLE_LIGHTS")

    def test_lighting_non_object(self):
        with self.assertRaises(ValueError):
            analyze_lighting([])


class DiffGuiTests(unittest.TestCase):
    def test_diff_schema(self):
        self.assertEqual(extended_compare({}, {})["schema"], "northbound-diff-v1")

    def test_diff_added(self):
        self.assertEqual(extended_compare({}, {"a": 1})["added"][0]["path"], ["a"])

    def test_diff_removed(self):
        self.assertEqual(extended_compare({"a": 1}, {})["removed"][0]["path"], ["a"])

    def test_diff_changed(self):
        self.assertEqual(extended_compare({"a": 1}, {"a": 2})["changes"][0]["delta"], 1)

    def test_diff_summary(self):
        self.assertEqual(extended_compare({"a": 1}, {"a": 2, "b": 3})["summary"]["changed"], 1)

    def test_diff_non_object(self):
        with self.assertRaises(ValueError):
            extended_compare([], {})

    def test_gui_schema(self):
        self.assertEqual(gui_architecture()["schema"], "northbound-gui-contract-v1")

    def test_gui_contracts(self):
        self.assertGreaterEqual(len(gui_architecture()["contracts"]), 5)

    def test_gui_no_dependency(self):
        self.assertIn("no GUI dependency", gui_architecture()["dependency_policy"])


class CliStage6Tests(TempCase):
    def test_advanced_cli(self):
        self.put("a.fbx")
        code, out, _ = self.run_cli("advanced", self.root)
        self.assertEqual(code, 0)
        self.assertIn('"asset_count"', out)

    def test_advanced_profile_cli(self):
        code, out, _ = self.run_cli("advanced", self.root, "--profile", "AAA")
        self.assertEqual(code, 0)
        self.assertIn('"profile": "AAA"', out)

    def test_geometry_cli(self):
        report = self.put("g.json", b'{"geometry":[{"polygons":3}]}')
        code, out, _ = self.run_cli("geometry", report)
        self.assertEqual(code, 0)
        self.assertIn('"polygon_count": 3', out)

    def test_material_cli(self):
        report = self.put("m.json", b'{"materials_detail":{"M":{}}}')
        code, out, _ = self.run_cli("materials", report)
        self.assertEqual(code, 0)
        self.assertIn('"material_count": 1', out)

    def test_lighting_cli(self):
        report = self.put("l.json", b'{"lights":[]}')
        code, out, _ = self.run_cli("lighting", report)
        self.assertEqual(code, 0)
        self.assertIn('"light_count": 0', out)

    def test_diff_cli(self):
        before = self.put("before.json", b'{"a":1}')
        after = self.put("after.json", b'{"a":2}')
        code, out, _ = self.run_cli("diff", before, after)
        self.assertEqual(code, 0)
        self.assertIn('"delta": 1', out)

    def test_gui_cli(self):
        code, out, _ = self.run_cli("gui-architecture")
        self.assertEqual(code, 0)
        self.assertIn("northbound-gui-contract-v1", out)

    def test_benchmark_cli(self):
        self.put("a")
        code, out, _ = self.run_cli("benchmark", self.root, "--repeats", "1")
        self.assertEqual(code, 0)
        self.assertIn('"measurement_policy"', out)


if __name__ == "__main__":
    unittest.main()

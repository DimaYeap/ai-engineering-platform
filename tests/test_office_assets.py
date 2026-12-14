#!/usr/bin/env python3
"""Checks on the published 3D office view.

These assert the properties the provenance decision record relies on: that the
scene pulls in nothing from the network, ships no binary asset, keeps its
attribution, and retains the vendored library's licence as MIT requires. They
exercise the published files; they do not construct a demonstration.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OFFICE = ROOT / "control-center/frontend/office"
VENDOR = OFFICE / "vendor/three"

SOURCES = ("office.js", "OfficeView.tsx", "office.css", "office.d.ts")
ATTRIBUTION = ("Scene generated with Claude at the project owner's direction; "
               "integrated and deployed by Atlas.")


class OfficeSources(unittest.TestCase):
    def test_sources_present(self):
        for name in SOURCES:
            with self.subTest(file=name):
                self.assertTrue((OFFICE / name).is_file())

    def test_every_source_carries_the_attribution(self):
        for name in SOURCES:
            with self.subTest(file=name):
                self.assertIn(ATTRIBUTION, (OFFICE / name).read_text(encoding="utf-8"))

    def test_scene_loads_nothing_from_the_network(self):
        """No CDN, no fetch, no remote URL: the provenance claim depends on it."""
        forbidden = (r"https?://", r"\bfetch\s*\(", r"XMLHttpRequest",
                     r"cdn\.", r"unpkg", r"jsdelivr", r"skypack")
        for name in SOURCES:
            text = (OFFICE / name).read_text(encoding="utf-8")
            for pattern in forbidden:
                with self.subTest(file=name, pattern=pattern):
                    self.assertIsNone(re.search(pattern, text, re.IGNORECASE))

    def test_scene_uses_no_external_asset_loaders(self):
        """Procedural geometry only - no model, texture or font is loaded."""
        loaders = ("TextureLoader", "CubeTextureLoader", "GLTFLoader", "FBXLoader",
                   "OBJLoader", "FontLoader", "ImageBitmapLoader", "AudioLoader")
        text = (OFFICE / "office.js").read_text(encoding="utf-8")
        for loader in loaders:
            with self.subTest(loader=loader):
                self.assertNotIn(loader, text)

    def test_only_the_vendored_library_is_imported(self):
        imports = re.findall(r"""^import[^'"]*['"]([^'"]+)['"]""",
                             (OFFICE / "office.js").read_text(encoding="utf-8"),
                             re.MULTILINE)
        self.assertEqual(["./vendor/three/three.module.js"], imports)

    def test_no_binary_assets_ship_with_the_scene(self):
        binary = {".glb", ".gltf", ".fbx", ".obj", ".png", ".jpg", ".jpeg",
                  ".webp", ".ktx2", ".hdr", ".woff", ".woff2", ".ttf", ".otf", ".mp3"}
        found = [p.name for p in OFFICE.rglob("*") if p.is_file() and p.suffix.lower() in binary]
        self.assertEqual([], found)


class VendoredLicence(unittest.TestCase):
    def test_licence_and_version_marker_present(self):
        self.assertTrue((VENDOR / "LICENSE").is_file())
        self.assertTrue((VENDOR / "VERSION.txt").is_file())

    def test_licence_retains_mit_text_and_copyright(self):
        text = (VENDOR / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("The MIT License", text)
        self.assertIn("three.js authors", text)
        self.assertIn("WITHOUT WARRANTY OF ANY KIND", text)

    def test_only_the_required_library_files_are_vendored(self):
        self.assertEqual(
            sorted(p.name for p in VENDOR.iterdir() if p.is_file()),
            ["LICENSE", "VERSION.txt", "three.core.js", "three.module.js"])

    def test_module_entry_point_requires_the_core_file(self):
        """Justifies shipping both files rather than only the entry point."""
        self.assertIn("three.core.js",
                      (VENDOR / "three.module.js").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

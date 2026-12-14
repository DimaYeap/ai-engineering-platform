#!/usr/bin/env python3
"""Documentation integrity checks for this repository.

These tests verify the repository's own documentation, not a product demo.
They are dependency-free and run from the repository root:

    python3 -B -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = (
    "README.md",
    "PROJECT_STATUS.md",
    "ROADMAP.md",
    "CHANGELOG.md",
    "SECURITY.md",
    "architecture/current-architecture.md",
    "architecture/target-architecture.md",
    "agents/workflows-and-roster.md",
    "agents/registry/README.md",
    "agents/roles/README.md",
    "agents/runtimes/README.md",
    "agents/planned-agents/README.md",
    "inference/model-gateway.md",
)

CASE_STUDIES = (
    "reproducible-infrastructure",
    "raspberry-pi-recovery",
    "on-demand-gpu-computing",
    "distributed-observability",
    "agent-control-center",
    "controlled-data-release",
    "energy-monitoring-and-protection",
    "research-pipeline-diagnostics",
)

LINK = re.compile(r"\[[^\]]*\]\(\s*([^)\s]+)\s*\)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*$", re.MULTILINE)
MERMAID = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)


def markdown_files():
    return sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)


def slug(heading: str) -> str:
    text = re.sub(r"`|\*|_", "", heading).strip().lower()
    text = re.sub(r"[^a-z0-9 \-]", "", text)
    return text.replace(" ", "-")


def anchors(path: Path) -> set:
    return {slug(h) for h in HEADING.findall(path.read_text(encoding="utf-8"))}


class RequiredContent(unittest.TestCase):
    def test_required_files_exist(self):
        for rel in REQUIRED_FILES:
            with self.subTest(file=rel):
                self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")

    def test_eight_case_studies_exist(self):
        found = sorted(p.stem for p in (ROOT / "engineering/case-studies").glob("*.md"))
        self.assertEqual(sorted(CASE_STUDIES), found)

    def test_case_studies_have_required_sections(self):
        required = ("## Problem", "## Engineering Decision", "## Implementation")
        for name in CASE_STUDIES:
            text = (ROOT / "engineering/case-studies" / f"{name}.md").read_text(encoding="utf-8")
            for section in required:
                with self.subTest(case=name, section=section):
                    self.assertIn(section, text)


class Links(unittest.TestCase):
    def test_relative_links_and_anchors_resolve(self):
        broken = []
        for path in markdown_files():
            text = path.read_text(encoding="utf-8")
            own = anchors(path)
            for target in LINK.findall(text):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                file_part, _, anchor = target.partition("#")
                if not file_part:
                    if anchor and anchor not in own:
                        broken.append(f"{path.relative_to(ROOT)} -> #{anchor}")
                    continue
                resolved = (path.parent / file_part).resolve()
                if not resolved.exists():
                    broken.append(f"{path.relative_to(ROOT)} -> {target} (missing file)")
                elif anchor and anchor not in anchors(resolved):
                    broken.append(f"{path.relative_to(ROOT)} -> {target} (missing anchor)")
        self.assertEqual([], broken)


class Diagrams(unittest.TestCase):
    def test_every_mermaid_block_is_non_empty(self):
        total = 0
        for path in markdown_files():
            for block in MERMAID.findall(path.read_text(encoding="utf-8")):
                total += 1
                with self.subTest(file=str(path.relative_to(ROOT))):
                    self.assertTrue(block.strip(), "empty mermaid block")
        self.assertGreaterEqual(total, 4, "expected the AS-IS and TO-BE diagrams")

    def test_embedded_and_standalone_diagrams_match(self):
        pairs = (
            ("README.md", "architecture/current-architecture.md"),
            ("ROADMAP.md", "architecture/target-architecture.md"),
        )
        for summary, standalone in pairs:
            with self.subTest(pair=f"{summary} vs {standalone}"):
                a = MERMAID.findall((ROOT / summary).read_text(encoding="utf-8"))
                b = MERMAID.findall((ROOT / standalone).read_text(encoding="utf-8"))
                self.assertTrue(a and b, "both documents must embed a diagram")
                self.assertEqual(a[0].strip(), b[0].strip())


class Disclosure(unittest.TestCase):
    FORBIDDEN = (
        (r"\b(?:10|127)\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "IPv4 address"),
        (r"\b192\.168\.\d{1,3}\.\d{1,3}\b", "private IPv4 address"),
        (r"\b172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}\b", "private IPv4 address"),
        (r"\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b", "MAC address"),
        (r"\bsk-[A-Za-z0-9]{16,}\b", "API key"),
        (r"BEGIN [A-Z ]*PRIVATE KEY", "private key"),
        (r"/home/[a-z][a-z0-9_-]*", "private filesystem path"),
    )

    def test_no_identifiers_or_secrets(self):
        findings = []
        for path in markdown_files():
            text = path.read_text(encoding="utf-8")
            for pattern, label in self.FORBIDDEN:
                if re.search(pattern, text):
                    findings.append(f"{path.relative_to(ROOT)}: {label}")
        self.assertEqual([], findings)

    def test_readme_declares_development_state(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Active Development / Work in Progress", text)

    def test_published_images_carry_no_metadata(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        images = sorted((ROOT / "assets").rglob("*.png"))
        self.assertTrue(images, "expected at least one published capture")
        for path in images:
            with self.subTest(image=str(path.relative_to(ROOT))):
                with Image.open(path) as im:
                    self.assertEqual({}, dict(im.info), "image carries metadata")

    def test_every_image_reference_has_a_caption_and_resolves(self):
        pattern = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
        for path in markdown_files():
            for alt, target in pattern.findall(path.read_text(encoding="utf-8")):
                with self.subTest(file=str(path.relative_to(ROOT)), image=target):
                    self.assertGreater(len(alt.split()), 8, "image needs an explanatory caption")
                    self.assertTrue((path.parent / target).resolve().exists())

    def test_readme_within_word_budget(self):
        text = MERMAID.sub("", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertLess(len(text.split()), 2500)


if __name__ == "__main__":
    unittest.main()

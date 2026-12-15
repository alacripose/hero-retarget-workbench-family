import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from forge import page_content as pages

ADDON = ROOT / "blender" / "hero_retarget_workbench"


class PageContentTests(unittest.TestCase):
    def test_five_pages_and_legacy_aliases(self):
        self.assertEqual(pages.PAGES, ("SETUP", "SOURCE", "ASSETS", "RETARGET", "RELEASE"))
        self.assertEqual(pages.current_page_name("HANDOFF"), "RELEASE")
        for old in ("PARTS", "CLOTH", "COMPONENTS", "MODS"):
            self.assertEqual(pages.current_page_name(old), "ASSETS")
        for old in ("SKELETON", "RULES", "WEIGHTS", "ANIMATIONS", "COMPARE"):
            self.assertEqual(pages.current_page_name(old), "RETARGET")

    def test_every_page_owns_panels_and_unique_items(self):
        self.assertEqual(len(pages.PAGE_BY_ID), 25)
        self.assertEqual(set(pages.PAGE_BY_ID), set(pages.PANEL_LABELS))
        for page in pages.PAGES:
            self.assertTrue(any(owner == page for owner in pages.PAGE_BY_ID.values()))
        items = pages.page_items()
        self.assertEqual(len(items), 5)
        self.assertEqual([item[0] for item in items], list(pages.PAGES))
        self.assertEqual(len({item[1] for item in items}), 5)

    def test_pins_are_family_page_set(self):
        pins = pages.all_page_pins()
        self.assertEqual(pins["schema"], pages.PAGE_SCHEMA)
        self.assertIsInstance(pins["pages"], list)
        self.assertEqual([entry["name"] for entry in pins["pages"]], list(pages.PAGES))
        for entry in pins["pages"]:
            self.assertEqual(entry["styles"], ["controls.css"])
            sources = [item["src"] for item in entry["scripts"]]
            self.assertIn("contour.js", sources)
            self.assertIn("contour-boot.js", sources)

    def test_status_icons_and_labels(self):
        self.assertEqual(pages.status_icon("ERROR"), "ERROR")
        self.assertEqual(pages.status_icon("WARN", style="bubble"), "STATUS_WARNING")
        self.assertEqual(pages.status_icon("OK", style="page"), "CHECKMARK")
        self.assertEqual(pages.glyph_label("dmf.choose_hero"), "Use model")
        self.assertEqual(pages.primary_label("dmf.retarget"), "Solve & bind")
        self.assertTrue(pages.text("sec_live_game"))

    def test_page_panels_use_decorator(self):
        found = {}
        for name in ("ui.py", "ui_mods.py"):
            tree = ast.parse((ADDON / name).read_text(encoding="utf-8"))
            for node in tree.body:
                if not isinstance(node, ast.ClassDef) or not node.name.startswith("DMF_PT_"):
                    continue
                if node.name == "DMF_PT_main":
                    continue
                found[node.name] = [ast.unparse(item) for item in node.decorator_list]
        self.assertEqual(set(found), set(pages.PAGE_BY_ID))
        for panel, decorators in found.items():
            self.assertTrue("_panel" in decorators or "ui._panel" in decorators, panel)


if __name__ == "__main__":
    unittest.main()

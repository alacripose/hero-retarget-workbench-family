"""Family page-content gate for the workbench addon.

Checks one registry for five pages, legacy aliases, panel placement, page pins,
and that every Blender UI panel, header, section, hint, glyph, primary label and
surface string draws from forge.page_content.
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from forge import page_content as pages

ADDON = ROOT / "blender" / "hero_retarget_workbench"
UI_FILES = ("ui.py", "ui_mods.py")
LEGACY = {
    "PARTS": "ASSETS",
    "CLOTH": "ASSETS",
    "COMPONENTS": "ASSETS",
    "MODS": "ASSETS",
    "SKELETON": "RETARGET",
    "RULES": "RETARGET",
    "WEIGHTS": "RETARGET",
    "ANIMATIONS": "RETARGET",
    "COMPARE": "RETARGET",
    "HANDOFF": "RELEASE",
}


def _call_name(node):
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    return ""


def check_registry():
    failures = []
    if tuple(pages.PAGES) != ("SETUP", "SOURCE", "ASSETS", "RETARGET", "RELEASE"):
        failures.append("pages: expected five pages SETUP SOURCE ASSETS RETARGET RELEASE")
    for old, new in LEGACY.items():
        if pages.current_page_name(old) != new:
            failures.append(f"alias: {old} should open {new}")
    if set(pages.PAGE_BY_ID) != set(pages.PANEL_LABELS):
        failures.append("panels: PAGE_BY_ID and PANEL_LABELS differ")
    if len(pages.PAGE_BY_ID) != 25:
        failures.append(f"panels: expected 25, read {len(pages.PAGE_BY_ID)}")
    for panel, page in pages.PAGE_BY_ID.items():
        if page not in pages.PAGES:
            failures.append(f"panel {panel}: unknown page {page}")
        attrs = pages.panel_attributes(panel)
        if attrs["bl_space_type"] != "VIEW_3D" or attrs["bl_region_type"] != "UI" or attrs["bl_category"] != "Deadlock":
            failures.append(f"panel {panel}: wrong location attributes")
        if attrs["bl_label"] != pages.PANEL_LABELS[panel]:
            failures.append(f"panel {panel}: label differs from writer")
    for page in pages.PAGES:
        if not any(owner == page for owner in pages.PAGE_BY_ID.values()):
            failures.append(f"page {page}: owns no panel")
        pins = pages.page_pins(page)
        if pins["styles"] != ["controls.css"]:
            failures.append(f"page {page}: controls.css missing")
        sources = [item["src"] for item in pins["scripts"]]
        if "contour.js" not in sources or "contour-boot.js" not in sources:
            failures.append(f"page {page}: contour runtime missing")
        if not any(block["type"] == "heading" for block in pins["blocks"]):
            failures.append(f"page {page}: heading missing")
    all_pins = pages.all_page_pins()
    if not isinstance(all_pins.get("pages"), list) or len(all_pins["pages"]) != len(pages.PAGES):
        failures.append("pins: all_page_pins must carry a pages array for the door page writer")
    return failures


def check_panels():
    failures = []
    found = {}
    for name in UI_FILES:
        tree = ast.parse((ADDON / name).read_text(encoding="utf-8"))
        for node in tree.body:
            if not isinstance(node, ast.ClassDef) or not node.name.startswith("DMF_PT_"):
                continue
            if node.name == "DMF_PT_main":
                continue
            found[node.name] = name
            decorators = [ast.unparse(item) for item in node.decorator_list]
            if "_panel" not in decorators and "ui._panel" not in decorators:
                failures.append(f"{name}: {node.name} is not decorated with _panel")
            assigned = {
                target.id
                for item in node.body
                if isinstance(item, ast.Assign)
                for target in item.targets
                if isinstance(target, ast.Name)
            }
            for key in ("bl_label", "bl_parent_id", "bl_space_type", "bl_region_type", "bl_category", "bl_options"):
                if key in assigned:
                    failures.append(f"{name}: {node.name} still defines private {key}")
    if set(found) != set(pages.PAGE_BY_ID):
        missing = sorted(set(pages.PAGE_BY_ID) - set(found))
        extra = sorted(set(found) - set(pages.PAGE_BY_ID))
        failures.append(f"ui panels: missing {missing}, extra {extra}")
    if len(found) != 25:
        failures.append(f"ui panels: expected 25 page panels, read {len(found)}")
    return failures


def check_calls():
    failures = []
    for path in sorted(ADDON.glob("ui*.py")) + [ADDON / "properties.py"]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = _call_name(node)
            owner = node.func.value.id if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) else ""
            if owner == "ui_popit" and name == "page" and len(node.args) >= 3:
                arg = node.args[2]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    failures.append(f"{path.name}:{node.lineno}: page header is still private text")
                elif not (isinstance(arg, ast.Call) and _call_name(arg) == "page_title"):
                    failures.append(f"{path.name}:{node.lineno}: page header is not drawn by page_title")
            if (owner == "ui_popit" and name in {"section", "hint"}) or name in {"_section", "_hint"}:
                if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
                    failures.append(f"{path.name}:{node.lineno}: {name} still carries private text")
            if owner == "ui_popit" and name == "glyphs":
                if any(keyword.arg == "labels" for keyword in node.keywords):
                    failures.append(f"{path.name}:{node.lineno}: glyphs still carries a private labels map")
            if name == "_primary" and len(node.args) >= 3:
                arg = node.args[2]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    failures.append(f"{path.name}:{node.lineno}: primary button label is still private text")
                elif not (isinstance(arg, ast.Call) and _call_name(arg) == "primary_label"):
                    failures.append(f"{path.name}:{node.lineno}: primary button label is not drawn by primary_label")
            if owner == "pages" and name == "text" and node.args and isinstance(node.args[0], ast.Constant):
                key = node.args[0].value
                if key not in pages.TEXTS:
                    failures.append(f"{path.name}:{node.lineno}: unknown copy key {key}")
            if owner == "pages" and name == "page_title" and node.args and isinstance(node.args[0], ast.Constant):
                if node.args[0].value not in pages.PAGE_BY_ID:
                    failures.append(f"{path.name}:{node.lineno}: unknown panel {node.args[0].value}")
            if owner == "pages" and name == "primary_label" and node.args and isinstance(node.args[0], ast.Constant):
                if not pages.primary_label(node.args[0].value):
                    failures.append(f"{path.name}:{node.lineno}: missing primary label {node.args[0].value}")
    return failures


def check_surfaces():
    failures = []
    checks = {
        "ui.py": ['pages.SURFACE["sidebar_title"]', 'pages.SURFACE["sidebar_description"]', "pages.status_icon(settings.status_kind", 'pages.SURFACE["fallback_sidebar"]'],
        "ui_props.py": ['PAGE_BY_ID = pages.PAGE_BY_ID', 'PAGES = pages.PAGES', 'PAGE_ICONS = pages.PAGE_ICONS', 'pages.current_page_name(page)', 'pages.status_icon(getattr(settings, "status_kind", ""))', 'pages.SURFACE["fallback_props"]', 'pages.SURFACE["props_title"]'],
        "ui_space.py": ['pages.SURFACE["workspace_title"]', 'pages.page_label(page)', 'pages.PAGE_ICONS.get(page', 'pages.SURFACE["fallback_open"]'],
        "ui_popit.py": ['pages.BUILD_LABELS', 'pages.status_icon(kind, style="page")', 'pages.glyph_label(operator)'],
        "properties.py": ['items=pages.page_items()'],
    }
    for name, needles in checks.items():
        text = (ADDON / name).read_text(encoding="utf-8")
        for needle in needles:
            if needle not in text:
                failures.append(f"{name}: missing writer use {needle}")
    if "_STATUS_ICONS" in (ADDON / "ui.py").read_text(encoding="utf-8"):
        failures.append("ui.py: private _STATUS_ICONS table still present")
    return failures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pins", default="", help="write all page pins JSON here")
    args = parser.parse_args(argv)
    failures = check_registry() + check_panels() + check_calls() + check_surfaces()
    if args.pins:
        target = Path(args.pins)
        if not target.is_absolute():
            target = ROOT / target
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(pages.all_page_pins(), indent=2) + "\n", encoding="utf-8")
        print(f"page pins: {target}")
    if failures:
        for failure in failures:
            print(f"FAIL {failure}")
        return 1
    print("registry: 5 pages, 25 panels, legacy aliases held")
    print("ui: 25 page panels decorated; headers, headings, hints, glyphs, primary labels and status icons draw from forge.page_content")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
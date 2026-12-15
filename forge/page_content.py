"""Family page content writer for the workbench Blender UI and bridge pages.

One registry owns page order, page metadata, aliases, panel placement, panel labels,
surface copy, status icons and HTML page pins. Blender draws from this writer; the
door page writer renders the pins.
"""
from __future__ import annotations

PAGE_SCHEMA = "family.workbench-page/1"

PAGES = ("SETUP", "SOURCE", "ASSETS", "RETARGET", "RELEASE")

PAGE_ALIASES = {
    "SETUP": "SETUP",
    "SOURCE": "SOURCE",
    "PARTS": "ASSETS",
    "CLOTH": "ASSETS",
    "COMPONENTS": "ASSETS",
    "MODS": "ASSETS",
    "SKELETON": "RETARGET",
    "RULES": "RETARGET",
    "WEIGHTS": "RETARGET",
    "ANIMATIONS": "RETARGET",
    "COMPARE": "RETARGET",
    "RELEASE": "RELEASE",
    "HANDOFF": "RELEASE",
}

PAGE_META = {
    "SETUP": {"label": "Setup", "icon": "SETTINGS", "description": "Live game, CSDK13 and workspace"},
    "SOURCE": {"label": "Source", "icon": "IMPORT", "description": "Hero and custom model import"},
    "ASSETS": {"label": "Assets", "icon": "MESH_DATA", "description": "Parts, cloth, components and mods"},
    "RETARGET": {"label": "Retarget", "icon": "ARMATURE_DATA", "description": "Skeleton, rules, weights, animations and compare"},
    "RELEASE": {"label": "Release", "icon": "PACKAGE", "description": "Stage, compile, pack, install and launch"},
}

PAGE_ICONS = {page: PAGE_META[page]["icon"] for page in PAGES}

PAGE_BY_ID = {
    "DMF_PT_setup": "SETUP", "DMF_PT_setup_tools": "SETUP", "DMF_PT_setup_toolchains": "SETUP",
    "DMF_PT_source": "SOURCE", "DMF_PT_source_files": "SOURCE",
    "DMF_PT_parts": "ASSETS", "DMF_PT_parts_materials": "ASSETS", "DMF_PT_cloth": "ASSETS",
    "DMF_PT_components": "ASSETS", "DMF_PT_mods": "ASSETS", "DMF_PT_update": "ASSETS",
    "DMF_PT_skeleton": "RETARGET", "DMF_PT_skeleton_bones": "RETARGET", "DMF_PT_rules": "RETARGET",
    "DMF_PT_weights": "RETARGET", "DMF_PT_weights_manual": "RETARGET", "DMF_PT_animations": "RETARGET",
    "DMF_PT_animation_ik": "RETARGET", "DMF_PT_animation_tail": "RETARGET",
    "DMF_PT_animation_write": "RETARGET", "DMF_PT_compare": "RETARGET",
    "DMF_PT_handoff": "RELEASE", "DMF_PT_handoff_paths": "RELEASE",
    "DMF_PT_release": "RELEASE", "DMF_PT_release_slot": "RELEASE",
}

PANEL_LABELS = {
    "DMF_PT_setup": "Setup", "DMF_PT_source": "Source", "DMF_PT_source_files": "Files",
    "DMF_PT_update": "Update old addon", "DMF_PT_parts": "Parts",
    "DMF_PT_parts_materials": "Material slots", "DMF_PT_cloth": "Cloth",
    "DMF_PT_rules": "Rules", "DMF_PT_animations": "Animations", "DMF_PT_compare": "Compare",
    "DMF_PT_skeleton": "Skeleton", "DMF_PT_skeleton_bones": "Bone list & alignment",
    "DMF_PT_weights": "Weights", "DMF_PT_weights_manual": "Solver detail & weight tools",
    "DMF_PT_handoff": "Release", "DMF_PT_handoff_paths": "Content paths & LOD build",
    "DMF_PT_release": "Pack & install", "DMF_PT_animation_ik": "IK",
    "DMF_PT_animation_tail": "Tail", "DMF_PT_animation_write": "Write back",
    "DMF_PT_release_slot": "Addon slot", "DMF_PT_setup_tools": "Tools & clients",
    "DMF_PT_setup_toolchains": "Compile toolchains", "DMF_PT_mods": "Mods",
    "DMF_PT_components": "Components",
}
PANEL_PARENTS = {
    "DMF_PT_setup": "DMF_PT_main", "DMF_PT_setup_tools": "DMF_PT_setup", "DMF_PT_setup_toolchains": "DMF_PT_setup_tools",
    "DMF_PT_source": "DMF_PT_main", "DMF_PT_source_files": "DMF_PT_source",
    "DMF_PT_parts": "DMF_PT_main", "DMF_PT_parts_materials": "DMF_PT_parts", "DMF_PT_cloth": "DMF_PT_main",
    "DMF_PT_components": "DMF_PT_main", "DMF_PT_mods": "DMF_PT_main", "DMF_PT_update": "DMF_PT_mods",
    "DMF_PT_skeleton": "DMF_PT_main", "DMF_PT_skeleton_bones": "DMF_PT_skeleton", "DMF_PT_rules": "DMF_PT_main",
    "DMF_PT_weights": "DMF_PT_main", "DMF_PT_weights_manual": "DMF_PT_weights", "DMF_PT_animations": "DMF_PT_main",
    "DMF_PT_animation_ik": "DMF_PT_animations", "DMF_PT_animation_tail": "DMF_PT_animations",
    "DMF_PT_animation_write": "DMF_PT_animations", "DMF_PT_compare": "DMF_PT_main",
    "DMF_PT_handoff": "DMF_PT_main", "DMF_PT_handoff_paths": "DMF_PT_handoff",
    "DMF_PT_release": "DMF_PT_handoff", "DMF_PT_release_slot": "DMF_PT_release",
}

PANEL_OPTIONS = {
    "DMF_PT_source_files", "DMF_PT_update", "DMF_PT_parts_materials", "DMF_PT_skeleton_bones",
    "DMF_PT_weights_manual", "DMF_PT_handoff_paths", "DMF_PT_animation_ik", "DMF_PT_animation_tail",
    "DMF_PT_animation_write", "DMF_PT_release_slot", "DMF_PT_setup_tools",
}
SURFACE = {
    "sidebar_title": "Workbench",
    "sidebar_description": "Port a custom mesh onto a live Deadlock hero with an explicit bone map and an Axis proof",
    "props_title": "Hero Retarget Workbench",
    "workspace_title": "Hero Retarget Workbench",
    "space_description": "Port a custom model onto a live Deadlock hero",
    "open_editor": "Open the Workbench editor",
    "open_props_page": "Open the Workbench page",
    "open_sidebar": "Open the Workbench sidebar",
    "fallback_props": "This Blender build cannot register editor types, so pages open here",
    "fallback_sidebar": "This Blender build cannot register editor types, so use the sidebar with N",
    "fallback_open": "This Blender build cannot register editor types, so open the Deadlock sidebar with N",
    "pages_header": "Pages",
}

BUILD_LABELS = {"Extract": "Live", "Compile": "CSDK", "Backport": "Target"}
STATUS_ICONS = {"INFO": "STATUS_INFO", "BUSY": "TIME", "OK": "CHECKMARK", "ERROR": "ERROR", "WARN": "STATUS_WARNING"}


def page_for(panel_id):
    return PAGE_BY_ID.get(panel_id, "")


def page_label(page):
    return PAGE_META[PAGE_ALIASES.get(page, page)]["label"]


def page_title(panel_id):
    return page_label(page_for(panel_id))


def panel_label(panel_id):
    return PANEL_LABELS.get(panel_id, panel_id)


def panel_attributes(panel_id):
    attrs = {
        "bl_label": panel_label(panel_id),
        "bl_space_type": "VIEW_3D",
        "bl_region_type": "UI",
        "bl_category": "Deadlock",
        "bl_options": {"DEFAULT_CLOSED"} if panel_id in PANEL_OPTIONS else set(),
    }
    parent = PANEL_PARENTS.get(panel_id)
    if parent:
        attrs["bl_parent_id"] = parent
    return attrs


def page_items():
    return [(page, PAGE_META[page]["label"], PAGE_META[page]["description"]) for page in PAGES]


def current_page_name(value):
    return PAGE_ALIASES.get(value, value)


def status_icon(kind, style="props"):
    if style == "bubble":
        return STATUS_ICONS.get(kind, "STATUS_INFO")
    if style == "page":
        if kind in {"WARN", "ERROR", "REFUSED"}:
            return "ERROR"
        if kind == "OK":
            return "CHECKMARK"
        return "INFO"
    return {"ERROR": "ERROR", "WARN": "ERROR", "BUSY": "TIME"}.get(kind, "INFO")
def text(key):
    return TEXTS.get(key, key)


def glyph_label(operator):
    return GLYPH_LABELS.get("glyph_" + operator.replace("dmf.", "", 1), "")


def primary_label(operator):
    return PRIMARY_LABELS.get("primary_" + operator.replace("dmf.", "", 1), "")


def page_pins(page):
    page = PAGE_ALIASES.get(page, page)
    meta = PAGE_META[page]
    panels = [PANEL_LABELS[panel] for panel, owner in PAGE_BY_ID.items() if owner == page]
    return {
        "name": page,
        "out": "pages/" + page.lower() + ".html",
        "title": "Workbench " + meta["label"],
        "theme": "#0c0e11",
        "styles": ["controls.css"],
        "header": {"title": meta["label"], "state": meta["description"]},
        "blocks": [
            {"type": "heading", "text": meta["label"]},
            {"type": "paragraph", "text": meta["description"]},
            {"type": "identity", "heading": "Panels", "ids": ["panels"]},
            {"type": "noscript", "text": "No page read without a script"},
        ],
        "scripts": [{"src": "contour.js"}, {"src": "contour-boot.js", "module": True}],
        "footer": {"spans": [{"id": "panels", "class": "mono", "title": "panels", "text": ", ".join(panels)}]},
    }


def all_page_pins():
    return {"schema": PAGE_SCHEMA, "theme": "#0c0e11", "pages": [page_pins(page) for page in PAGES]}

TEXTS = {
    "hint_0391c88b40": "No S2V vmdl set, so choose one under Files",
    "hint_0a7881ce24": "Mapped groups is the strict choice, limited to the vertex's own mapped family",
    "hint_0e1b105e66": "Find clients lists every compiler host and its build",
    "hint_0e1f1eb2db": "Scan applies your rules to unmatched names",
    "hint_149237f7dd": "Renames mapped bones and groups, leaving every painted weight as it is",
    "hint_1615df5330": "A compiler host builds, while a game with Citadel VPKs accepts backports",
    "hint_168d2bf44d": "No addon folder: set CSDK13 in Setup and a name",
    "hint_2be8925679": "No files of this type in the package",
    "hint_2e87b2fcdd": "Extract a hero, then scan, and clip folders are found automatically",
    "hint_305b9199ae": "Build writes chain vertex groups, a root pin group, and a cloth modifier on the hero mesh",
    "hint_358cc7a8f4": "Blend projects are edited directly, so update does not apply",
    "hint_38acdac495": "Set a source object, then scan its slots",
    "hint_3c79a2c372": "Import the hero to bring in hair, jacket and the rest",
    "hint_4514e5f332": "Rebuilds the hero parent tree on the custom rest bones and rebinds the mesh",
    "hint_4accd64761": "Scan Steam libraries or add a game folder",
    "hint_4b0a01de95": "Writes Model 22 DMX clips with visual keys and the original frame range, not the vnmskel",
    "hint_4d52f59c02": "No proof minted yet",
    "hint_4f432a790c": "No packages of this type in the last scan",
    "hint_4f6c7ec305": "Set the CSDK folder that holds resourcecompiler.exe",
    "hint_5b5b5aed1a": "Detect the live build on Setup to choose a target hero",
    "hint_7654b4c5c1": "Check the old-model sections to copy, and Mesh policy still controls old DMX files",
    "hint_7f000e2e66": "No Blender collections in this file",
    "hint_81faecc233": "Release packs the compiled addon",
    "hint_89c3ded69c": "Choose an active part before assigning slots",
    "hint_8b27dc73bd": "The overlay only draws and follows the bone picked in the bone map or list",
    "hint_8c2977bf45": "Add a folder and scan for VPKs, addon folders and blends",
    "hint_8c955df8d2": "Choose a collection and scan it",
    "hint_97702393ca": "No project open",
    "hint_9d1b1f2af4": "Selected object is gone, so scan again",
    "hint_a2f3a9ff11": "Extract a model first, and its render meshes appear here",
    "hint_a808358574": "No unanswered row matches this pattern yet",
    "hint_b402b8329c": "Blank uses the extraction folder",
    "hint_c23b03c4e1": "Add a rule by hand, or write one from the selected bone-map row",
    "hint_d48c17eed0": "Pick a hand or finger row, and Stop restores the actions and pose",
    "hint_de350746f0": "Weights or fit changed, so rebuild to match the LODs",
    "hint_de9162e170": "No rows yet, so scan the custom rig or add one",
    "hint_e1fa14d792": "Adds selected components as RenderMeshFiles and BodyGroup choices, keeping the body",
    "hint_e6c2619817": "Previews the hero stance, leaving the rest pose unchanged",
    "hint_e8acb8d83a": "Alignment changes the bind pose, so rebind weighted meshes",
    "hint_e8f2a2a0d5": "The update copies its content tree into the Setup CSDK addon, then Compile is separate",
    "hint_eaaa185e1b": "No scan folders yet",
    "hint_eb33a6098b": "Adds the chosen tail to imported clips, compiles them, and leaves the vnmskel unpacked",
    "hint_eec8f02f36": "Choose your model's rig first",
    "hint_f59e338508": "Join copies this chain into the hero armature, without the vnmskel",
    "hint_fb172e5111": " <- ",
    "hint_ff45e9da3f": "Unmapped: ",
    "sec_active_compiler": "Active compiler",
    "sec_addon_slot": "Addon slot",
    "sec_advanced": "Advanced",
    "sec_axis_proof": "Axis proof",
    "sec_bone_map": "Bone map",
    "sec_build_chain": "Build chain",
    "sec_chain_overlay": "Chain overlay",
    "sec_compile_toolchain": "Compile toolchain",
    "sec_contents": "Contents",
    "sec_files_that_differ": "Files that differ",
    "sec_game_clients": "Game clients",
    "sec_hand_animation_preview": "Hand animation preview",
    "sec_installed_copies": "Installed copies",
    "sec_keep_the_custom_rig": "Keep the custom rig",
    "sec_live_components": "Live components",
    "sec_live_game": "Live game",
    "sec_lod_build": "LOD build",
    "sec_mod_collection": "Mod collection",
    "sec_mods_projects": "Mods & projects",
    "sec_old_model_nodes": "Old model nodes",
    "sec_ref_pose": "Ref pose",
    "sec_scan_folders": "Scan folders",
    "sec_source_2_viewer": "Source 2 Viewer",
    "sec_stage_beside_a_mod": "Stage beside a mod",
    "sec_update_and_backport": "Update and backport",
}
GLYPH_LABELS = {
    "glyph_join_cloth_chain": "Join to hero",
    "glyph_add_rule": "Add rule",
    "glyph_align_all_bones": "Align all",
    "glyph_align_bone": "Align",
    "glyph_apply_ik": "Constrain",
    "glyph_apply_rules": "Apply rules",
    "glyph_assign_active_bone": "Assign",
    "glyph_bake_clip": "Bake",
    "glyph_bake_clips": "Bake + write",
    "glyph_bake_custom_rig": "Bake hero to custom",
    "glyph_bake_ik": "Bake",
    "glyph_build_all_cloth": "Build all",
    "glyph_build_chain_cloth": "Build cloth",
    "glyph_build_lods": "Build",
    "glyph_cancel_clips": "Stop",
    "glyph_choose_hero": "Use model",
    "glyph_clear_ik": "Clear",
    "glyph_clear_lods": "Clear",
    "glyph_clear_target": "Clear target",
    "glyph_compare_clear": "Clear",
    "glyph_compare_split": "Split",
    "glyph_copy_pose": "Copy pose",
    "glyph_detect": "Detect build",
    "glyph_detect_paths": "Detect paths",
    "glyph_export_clip": "Write",
    "glyph_extract": "Extract hero",
    "glyph_ignore_entry": "Ignore",
    "glyph_import_clip": "Import",
    "glyph_import_clips": "Import all",
    "glyph_import_custom": "Import model",
    "glyph_import_hero_parts": "Import parts",
    "glyph_learn_rules": "Learn rules",
    "glyph_limit_influences": "Limit",
    "glyph_mark_extra": "Mark extra",
    "glyph_mint_proof": "Mint",
    "glyph_mirror_weights": "Mirror",
    "glyph_normalize_weights": "Normalize",
    "glyph_pick_bone_map": "Pick",
    "glyph_pose_clear": "Clear",
    "glyph_pose_preview": "Preview pose",
    "glyph_preview_clip": "Preview",
    "glyph_preview_tail": "Frame rig",
    "glyph_refresh_hierarchy": "Read",
    "glyph_remove_zero_weights": "Clear zero",
    "glyph_rename_bones": "Rename",
    "glyph_rule_from_row": "From selection",
    "glyph_scan_bones": "Scan bones",
    "glyph_scan_clips": "Scan",
    "glyph_scan_cloth": "Scan chains",
    "glyph_scan_ik": "Find",
    "glyph_scan_materials": "Scan slots",
    "glyph_scan_parts": "Scan parts",
    "glyph_scan_tails": "Scan tails",
    "glyph_select_unweighted": "Unweighted",
    "glyph_smooth_active_group": "Smooth",
    "glyph_use_active_collection": "Use active",
    "glyph_use_mapped_names": "Use mapped names",
    "glyph_verify_proof": "Verify",
}
PRIMARY_LABELS = {
    "primary_compile": "Compile",
    "primary_fit": "Fit to hero",
    "primary_import_hero": "Import model",
    "primary_retarget": "Solve & bind",
    "primary_update_old_addon": "Import, update & stage",
}

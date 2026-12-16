"""The Mods, tool-setup and Components pages.

Mods is the pipeline the owner asked for: folders to scan, what the scan found,
and one button that transplants a package onto the live hero (or, as an
experiment, onto an older client). Tools lives on Setup and installs Source 2
Viewer from its release, opens the community CSDK13 page and manages several
CSDK-style clients. Components stages cosmetic-shaped meshes and registers them
as render meshes and body-group choices in a staged vmdl.
"""
from __future__ import annotations

from pathlib import Path

import bpy
from bpy.types import Panel
from forge import page_content as pages

from . import properties, ui, ui_popit


def _section(layout, title: str, icon: str, detail: str = ""):
    return ui_popit.section(layout, title, icon, detail)


def _hint(layout, text: str, icon: str = "INFO") -> None:
    if text:
        ui_popit.hint(layout, text, icon)


def _size(value: int) -> str:
    size = float(value or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return "0 B"


def _chips(layout, settings, prop: str, values) -> None:
    ui_popit.chips(layout, settings, prop, values)


def _project_label(row) -> str:
    blend = row.kind == "blend" or (row.kind == "addon" and bool(row.blends))
    return "Open project" if blend else "Create project"


@ui._panel
class DMF_PT_setup_tools(Panel):
    bl_idname = "DMF_PT_setup_tools"

    def draw(self, context):
        settings = context.scene.dmf
        layout = self.layout

        tools = ui_popit.section(
            layout,
            pages.text("sec_source_2_viewer"),
            "FILEBROWSER",
            settings.s2v_version or ("installed" if settings.s2v_cli else "not installed"),
            alert=not settings.s2v_cli,
        )
        tools.prop(settings, "s2v_cli", text="CLI")
        row = tools.row(align=True)
        row.operator("dmf.install_s2v", text="Download & install", icon="IMPORT")
        row.operator("dmf.detect_paths", text="Detect", icon="FILE_REFRESH")
        if settings.tools_note:
            _hint(tools, settings.tools_note, "INFO")

        csdk = _section(
            layout,
            pages.text("sec_game_clients"),
            "PACKAGE",
            Path(settings.mod_target_client).name if settings.mod_target_client else "choose one",
        )
        csdk.prop(settings, "clients_folder", text="Clients")
        row = csdk.row(align=True)
        row.operator("dmf.refresh_clients", text="Find clients", icon="FILE_REFRESH")
        row.operator("dmf.add_client", text="Add folder", icon="FILE_FOLDER")
        if settings.clients:
            ui_popit.column_header(
                csdk,
                settings.clients_name_width,
                ("Install", "Kind", "Build"),
                (0.2, 0.25),
            )
            csdk.template_list(
                "DMF_UL_clients",
                "",
                settings,
                "clients",
                settings,
                "client_index",
                rows=5,
            )
            ui_popit.name_width(csdk, settings, "clients_name_width")
            picked = settings.clients[min(settings.client_index, len(settings.clients) - 1)]
            ui_popit.stat(csdk, "build", picked.build or "unknown", "INFO")
            ui_popit.stat(csdk, "path", picked.path, "FILE_FOLDER")
            roles = csdk.row(align=True)
            roles.label(text="Game files", icon="CHECKMARK" if picked.can_backport else "X")
            roles.label(text="Compiler", icon="CHECKMARK" if picked.can_compile else "X")
            use = csdk.row(align=True)
            use.operator("dmf.use_client", text="Use for extraction", icon="CHECKMARK")
            use.operator("dmf.use_backport_client", text="Use for backport", icon="LOOP_BACK")
        else:
            _hint(csdk, pages.text("hint_4accd64761"), "QUESTION")
            _hint(csdk, pages.text("hint_1615df5330"), "INFO")


@ui._panel
class DMF_PT_setup_toolchains(Panel):
    bl_idname = "DMF_PT_setup_toolchains"

    def draw(self, context):
        settings = context.scene.dmf
        layout = self.layout
        from . import core

        chain = _section(
            layout,
            pages.text("sec_active_compiler"),
            "TOOL_SETTINGS",
            core.tools_build(settings) or "choose one",
        )
        chain.prop(settings, "csdk_root", text="Active")
        toolchains = [row for row in settings.clients if row.can_compile]
        if toolchains:
            ui_popit.micro(chain, "Versions found", "PACKAGE")
            for index, row in enumerate(toolchains[:10]):
                line = chain.row(align=True)
                line.alert = not row.tool_active
                line.label(
                    text=row.label,
                    icon="CHECKMARK" if row.tool_active else "TOOL_SETTINGS",
                )
                right = line.row(align=True)
                right.alignment = "RIGHT"
                right.label(text=row.build or row.kind)
                button = right.operator("dmf.use_toolchain", text="Use", icon="PLAY")
                button.index = index
                if row.tool_active:
                    chain.label(text=row.path, icon="FILE_FOLDER")
        else:
            _hint(chain, pages.text("hint_0e1b105e66"), "INFO")
        row = chain.row(align=True)
        row.operator("dmf.open_csdk_page", text="Get CSDK", icon="URL")
        row.operator("dmf.install_csdk", text="Install zip", icon="FILEBROWSER")


@ui._panel
class DMF_PT_mods(Panel):
    bl_idname = "DMF_PT_mods"

    def draw(self, context):
        settings = context.scene.dmf
        layout = self.layout

        ui_popit.job(layout, settings)
        ui_popit.page(
            layout,
            settings,
            pages.page_title("DMF_PT_mods"),
            f"{settings.mods_scanned} found" if settings.mods_scanned else "not scanned",
            "PACKAGE",
        )

        scan = _section(layout, pages.text("sec_scan_folders"), "FILE_FOLDER", f"{len(settings.scan_roots)} roots")
        if settings.scan_roots:
            ui_popit.column_header(
                scan,
                settings.scan_name_width,
                ("Folder", "Packages"),
                (1.0,),
            )
            scan.template_list(
                "DMF_UL_scan_roots",
                "",
                settings,
                "scan_roots",
                settings,
                "scan_root_index",
                rows=3,
            )
            ui_popit.name_width(scan, settings, "scan_name_width")
            root = settings.scan_roots[min(settings.scan_root_index, len(settings.scan_roots) - 1)]
            scan.prop(root, "path", text="Folder")
            row = scan.row(align=True)
            row.operator("dmf.add_scan_root", text="Add folder", icon="ADD")
            remove = row.row(align=True)
            remove.alert = True
            remove.operator("dmf.remove_scan_root", text="Remove", icon="REMOVE")
        else:
            _hint(scan, pages.text("hint_eaaa185e1b"), "QUESTION")
            scan.operator("dmf.add_scan_root", text="Add folder", icon="ADD")
        if settings.scan_roots:
            scan.prop(settings, "scan_since", text="Since")
            scan.prop(settings, "scan_until", text="Until")
            scan.operator("dmf.scan_mods", text="Scan for mods", icon="VIEWZOOM")
        if settings.mod_note:
            ui_popit.bubble(scan, settings.mod_note, "INFO")

        found = _section(layout, pages.text("sec_mod_collection"), "PACKAGE", f"{len(settings.mods)} packages")
        if settings.mods:
            folders = sum(1 for row in settings.mods if row.kind == "addon")
            vpks = sum(1 for row in settings.mods if row.kind == "vpk")
            blends = sum(1 for row in settings.mods if row.kind == "blend")
            _chips(
                found,
                settings,
                "mod_filter",
                [
                    ("ALL", f"All {len(settings.mods)}"),
                    ("FOLDER", f"Folders {folders}"),
                    ("VPK", f"VPKs {vpks}"),
                    ("BLEND", f"Blends {blends}"),
                ],
            )
            ui_popit.column_header(
                found,
                settings.mods_name_width,
                ("Package", "Type", "Hero", "Date"),
                (0.32, 0.33, 0.35),
            )
            found.template_list(
                "DMF_UL_mods",
                "",
                settings,
                "mod_rows",
                settings,
                "mod_index",
                rows=6,
            )
            ui_popit.name_width(found, settings, "mods_name_width")
            if not settings.mod_rows:
                _hint(found, pages.text("hint_4f432a790c"), "INFO")
        else:
            _hint(found, pages.text("hint_8c2977bf45"), "QUESTION")

        if settings.mod_rows:
            selected = settings.mod_rows[min(settings.mod_index, len(settings.mod_rows) - 1)]
            icons = {"vpk": "PACKAGE", "addon": "FILE_FOLDER", "blend": "FILE_BLEND"}
            detail = _section(
                layout,
                selected.addon or Path(selected.path).name,
                icons.get(selected.kind, "PACKAGE"),
                f"{selected.total_files:,} files" if selected.total_files else selected.kind,
            )
            detail.label(text=Path(selected.path).name, icon="FILE")
            detail.label(text=str(Path(selected.path).parent), icon="FILE_FOLDER")
            ui_popit.stat(detail, "Kind", selected.kind)
            ui_popit.stat(detail, "Hero", selected.hero or "unknown")
            ui_popit.stat(detail, "Updated", selected.modified or "unknown")
            ui_popit.stat(detail, "Toolchain", selected.toolchain or "unknown")
            ui_popit.stat(detail, "Installed copies", f"{len(settings.mod_match_rows)}")
            ui_popit.stat(detail, "Size", _size(selected.bytes))
            if selected.counts:
                _hint(detail, selected.counts, "FILE")

            project = detail.row(align=True)
            project.scale_y = 1.2
            project.operator(
                "dmf.create_mod_project",
                text=_project_label(selected),
                icon="FILE_BLEND",
            )
            source = detail.row(align=True)
            source.enabled = not settings.job_running
            source.operator(
                "dmf.use_mod_source",
                text="Use project as source" if selected.kind == "blend" else "Use mod as source",
                icon="IMPORT",
            )
            if selected.blends and selected.kind != "blend":
                detail.label(
                    text=selected.blends.splitlines()[0],
                    icon="FILE_BLEND",
                )

            if settings.mod_content_filter:
                content_counts = {}
                for row in settings.mod_contents:
                    content_counts[row.category] = content_counts.get(row.category, 0) + 1
                content_chips = [("ALL", f"All {len(settings.mod_contents)}")]
                for value, label in (
                    ("MODELS", "Models"),
                    ("CLIPS", "Clips"),
                    ("MATERIALS", "Materials"),
                    ("BLENDS", "Blends"),
                    ("OTHER", "Other"),
                ):
                    count = content_counts.get(value.lower(), 0)
                    if count:
                        content_chips.append((value, f"{label} {count}"))
                contents = _section(
                    layout,
                    pages.text("sec_contents"),
                    "FILE",
                    f"{len(settings.mod_content_rows)} shown",
                )
                _chips(contents, settings, "mod_content_filter", content_chips)
                ui_popit.column_header(
                    contents,
                    settings.mod_contents_name_width,
                    ("File", "Type"),
                    (1.0,),
                )
                contents.template_list(
                    "DMF_UL_mod_contents",
                    "",
                    settings,
                    "mod_content_rows",
                    settings,
                    "mod_content_index",
                    rows=6,
                )
                ui_popit.name_width(contents, settings, "mod_contents_name_width")
                if not settings.mod_content_rows:
                    _hint(contents, pages.text("hint_2be8925679"), "INFO")

            if settings.mod_match_rows:
                matches = _section(
                    layout,
                    pages.text("sec_installed_copies"),
                    "PACKAGE",
                    f"{len(settings.mod_match_rows)} matched files",
                )
                ui_popit.column_header(
                    matches,
                    settings.mod_matches_name_width,
                    ("Install", "File"),
                    (1.0,),
                )
                matches.template_list(
                    "DMF_UL_mod_matches",
                    "",
                    settings,
                    "mod_match_rows",
                    settings,
                    "mod_match_index",
                    rows=5,
                )
                ui_popit.name_width(matches, settings, "mod_matches_name_width")
                if settings.mod_match_rows:
                    picked = settings.mod_match_rows[
                        min(settings.mod_match_index, len(settings.mod_match_rows) - 1)
                    ]
                    ui_popit.stat(matches, "Build", picked.build or picked.label or "unknown")
                    ui_popit.stat(matches, "File", picked.relative or picked.entry)
                    ui_popit.stat(matches, "Container", Path(picked.container).name)

            if settings.mod_nodes:
                nodes = _section(
                    layout,
                    pages.text("sec_old_model_nodes"),
                    "NODETREE",
                    f"{sum(1 for row in settings.mod_nodes if row.selected)} kept",
                )
                ui_popit.column_header(
                    nodes,
                    settings.mod_nodes_name_width,
                    ("Node", "Lines"),
                    (1.0,),
                )
                nodes.template_list(
                    "DMF_UL_mod_nodes",
                    "",
                    settings,
                    "mod_nodes",
                    settings,
                    "mod_node_index",
                    rows=6,
                )
                ui_popit.name_width(nodes, settings, "mod_nodes_name_width")
                _hint(nodes, pages.text("hint_7654b4c5c1"))

            if settings.mod_diffs:
                diffs = _section(
                    layout,
                    pages.text("sec_files_that_differ"),
                    "FILE_REFRESH",
                    f"{len(settings.mod_diffs)} files",
                )
                ui_popit.column_header(
                    diffs,
                    settings.mod_diffs_name_width,
                    ("File", "State"),
                    (1.0,),
                )
                diffs.template_list(
                    "DMF_UL_mod_diffs",
                    "",
                    settings,
                    "mod_diffs",
                    settings,
                    "mod_diff_index",
                    rows=6,
                )
                ui_popit.name_width(diffs, settings, "mod_diffs_name_width")

            actions = _section(layout, pages.text("sec_update_and_backport"), "FILE_REFRESH")
            if selected.kind != "blend":
                if len(properties.HERO_ITEMS) > 1:
                    actions.prop(settings, "mod_target", text="Target hero")
                else:
                    _hint(actions, pages.text("hint_5b5b5aed1a"))
                row = actions.row(align=True)
                row.operator("dmf.analyze_mod", text="Analyze", icon="VIEWZOOM")
                row.operator("dmf.port_mod", text="Update to latest", icon="FILE_REFRESH")
                row.prop(settings, "backport_experimental", text="Backport")
                if settings.backport_experimental:
                    actions.prop(settings, "mod_target_client", text="Target client")
                    actions.operator(
                        "dmf.backport_mod",
                        text="Backport to client (experimental)",
                        icon="LOOP_BACK",
                    )
            else:
                _hint(actions, pages.text("hint_358cc7a8f4"), "INFO")
            _hint(
                actions,
                settings.mod_analysis_note
                or "Analyze lists the old nodes and differing files. Update then moves the mod onto today's hero; backport resolves the same path in the target build.",
            )
        if settings.mod_report:
            layout.label(text=settings.mod_report, icon="TEXT")


@ui._panel
class DMF_PT_components(Panel):
    bl_idname = "DMF_PT_components"

    def draw(self, context):
        settings = context.scene.dmf
        layout = self.layout

        ui_popit.job(layout, settings)
        ui_popit.page(
            layout,
            settings,
            pages.page_title("DMF_PT_components"),
            f"{len(settings.components)} found" if settings.components else "not scanned",
            "MODIFIER",
        )
        model = Path(settings.vmdl).stem if settings.vmdl else (Path(settings.extraction_dir).name if settings.extraction_dir else "no model")
        source = _section(layout, pages.text("sec_live_components"), "MESH_DATA", model)
        source.operator("dmf.scan_components", text="Find components", icon="VIEWZOOM")
        if settings.components:
            ui_popit.column_header(
                source,
                settings.components_name_width,
                ("Component", "Kind", "Size"),
                (0.2, 0.2),
            )
            source.template_list(
                "DMF_UL_components",
                "",
                settings,
                "components",
                settings,
                "component_index",
                rows=6,
            )
            ui_popit.name_width(source, settings, "components_name_width")
        else:
            _hint(source, pages.text("hint_a2f3a9ff11"), "QUESTION")

        target = _section(layout, pages.text("sec_stage_beside_a_mod"), "MODIFIER", settings.component_slot or "no body group")
        target.prop(settings, "component_addon", text="Addon")
        target.prop(settings, "component_vmdl", text="VMDL")
        target.operator("dmf.pick_component_vmdl", text="Choose VMDL", icon="FILEBROWSER")
        target.prop(settings, "component_merge", text="Register in vmdl")
        target.prop(settings, "component_slot", text="Body group")
        _hint(
            target,
            pages.text("hint_e1fa14d792"),
            "INFO",
        )
        target.operator("dmf.stage_components", text="Stage selected", icon="IMPORT")
        if settings.component_note:
            _hint(target, settings.component_note, "INFO")
        if settings.component_manifest:
            target.label(text=settings.component_manifest, icon="TEXT")


CLASSES = (
    DMF_PT_setup_tools,
    DMF_PT_setup_toolchains,
    DMF_PT_mods,
    ui.DMF_PT_update,
    DMF_PT_components,
)


def register() -> None:
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

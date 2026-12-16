"""The properties-editor surface: one page at a time instead of a sidebar stack.

Blender addons cannot add a new editor type, so the closest real thing to a
viewport type of its own is a tab in the Properties editor. Every page here is a
mirror of the matching sidebar panel, the same draw body, the same operators,
but only the selected page's panels exist while it is selected.

The mirrors are subclasses, so nothing is duplicated: a fix in ``ui.py`` reaches
both surfaces. ``poll`` switches on ``scene.dmf.props_page``; children follow
their mirrored parent.

Not every page is migrated away from the N-panel: the sidebar stays registered
because it is where this addon is normally opened from, and because the page list
is the same set either way.
"""
from __future__ import annotations

import sys

import bpy
from bpy.types import Panel

from forge import page_content as pages

from . import ui, ui_mods


def materialize(cls):
    """Publish a dynamically created class in its module.

    Blender resolves a registered panel back to its Python class by module and
    name, so a class made with ``type()`` that is not an attribute of its module
    draws as a struct with no Python class ("unable to get Python class for RNA
    struct"). Every class this addon creates at runtime goes through here.
    """
    cls.__module__ = __name__
    setattr(sys.modules[__name__], cls.__name__, cls)
    return cls

ROOT = "DMF_PT_props_main"

# Page registry comes from the family page content writer.
PAGE_BY_ID = pages.PAGE_BY_ID
PAGES = pages.PAGES
PAGE_ICONS = pages.PAGE_ICONS


def draw_page_rail(layout, settings) -> None:
    """The page strip: one small icon button per page, stacked on the left.

    The Properties editor puts its tabs in a narrow column against the left edge
    of the area; an add-on cannot register that region for its own space, so this
    is the same control (icon-only, one page at a time, selected page depressed)
    drawn as the first thing in the page area.
    """
    rail = layout.column(align=True)
    for page in PAGES:
        row = rail.row(align=True)
        row.alignment = "LEFT"
        row.prop_enum(settings, "props_page", page, text="", icon=PAGE_ICONS.get(page, "DOT"))
    layout.separator(factor=0.4)


def status_icon(settings) -> str:
    return pages.status_icon(getattr(settings, "status_kind", ""))


def draw_page_grid(layout, settings) -> None:
    """The page grid for narrow columns: a column of icons is too tall here.

    The Properties editor's workbench tab is only as tall as the properties
    column, and its width belongs to the property fields. A vertical icon rail
    pushed the page body below the fold (the 0.8.0 complaint), so that surface
    keeps the two-column text grid and the editor surface gets the rail.
    """
    header = layout.row(align=True)
    header.label(text=pages.SURFACE["pages_header"], icon="WINDOW")
    header.prop(settings, "props_page", text="")
    grid = layout.grid_flow(columns=2, even_columns=True, even_rows=True, align=True)
    for page in PAGES:
        grid.prop_enum(settings, "props_page", page)


def current_page(context) -> str:
    scene = getattr(context, "scene", None)
    settings = getattr(scene, "dmf", None) if scene is not None else None
    page = getattr(settings, "props_page", "") if settings is not None else ""
    return pages.current_page_name(page)


def mirror_id(panel_idname: str) -> str:
    return "DMF_PT_props_" + panel_idname[len("DMF_PT_"):]


def _inherited_poll(panel):
    """The panel's own poll, or None when it has none."""
    inherited = panel.__dict__.get("poll")
    if inherited is None:
        return classmethod(lambda cls, context: True)

    def poll(cls, context):
        if inherited is None:
            return True
        function = getattr(inherited, "__func__", inherited)
        try:
            return bool(function(cls, context))
        except TypeError:
            return bool(function(context))

    return classmethod(poll)


def _page_poll(panel, page: str):
    inherited = panel.__dict__.get("poll")

    def poll(cls, context):
        if current_page(context) != page:
            return False
        if inherited is None:
            return True
        function = getattr(inherited, "__func__", inherited)
        try:
            return bool(function(cls, context))
        except TypeError:
            return bool(function(context))

    return classmethod(poll)


def mirror(
    panel,
    page: str,
    space_type: str = "PROPERTIES",
    prefix: str = "props",
    space_idname: str = "",
    root_idname: str = ROOT,
    region_type: str = "WINDOW",
    category: str = "",
) -> type[Panel]:
    """A twin of ``panel`` in another space, visible only on ``page``.

    The space is a parameter because the same page set serves two surfaces: the
    Properties editor (always available) and the add-on's own editor type (only
    on builds with custom space registration). The draw body is inherited either
    way, so a page cannot differ between them.
    """
    suffix = panel.bl_idname[len("DMF_PT_"):]
    idname = f"DMF_PT_{prefix}_{suffix}"
    parent = root_idname
    source_parent = getattr(panel, "bl_parent_id", "") or ""
    if source_parent and source_parent != "DMF_PT_main":
        parent = f"DMF_PT_{prefix}_{source_parent[len('DMF_PT_'):]}"
    # Page roots are top-level panels in both surfaces. Their headers are the
    # one page title; the body starts with state and build line, not another
    # title card. Advanced children keep their own DEFAULT_CLOSED state.
    options = set(getattr(panel, "bl_options", set()))
    attributes = {
        "bl_idname": idname,
        "bl_space_type": space_type,
        "bl_region_type": region_type,
        "bl_options": options,
        # In a category tab the sidebar already shows only that page's panels,
        # so the page poll would be a second, conflicting filter.
        "poll": _page_poll(panel, page) if not category else _inherited_poll(panel),
    }
    if category:
        attributes["bl_category"] = category
    # An empty root means the page panel is top-level, the way Properties draws
    # its own panels. It must still be written: a subclass inherits the sidebar
    # panel's bl_parent_id otherwise, and that parent does not exist in the
    # custom space, so the page silently draws nothing.
    attributes["bl_parent_id"] = parent
    if space_type == "PROPERTIES":
        attributes["bl_context"] = "scene"
    if space_idname:
        attributes["bl_space_idname"] = space_idname
    return materialize(type(idname, (panel,), attributes))


class DMF_PT_props_main(Panel):
    bl_label = pages.SURFACE["props_title"]
    bl_idname = ROOT
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    bl_context = "scene"

    @classmethod
    def poll(cls, context):
        return getattr(getattr(context, "scene", None), "dmf", None) is not None

    def draw(self, context):
        settings = context.scene.dmf
        layout = self.layout
        layout.use_property_split = False
        layout.use_property_decorate = False

        draw_page_grid(layout, settings)
        editor = ui.surface_name() == "editor"
        layout.operator(
            "dmf.open_workbench",
            text=pages.SURFACE["open_editor"] if editor else pages.SURFACE["open_props_page"],
            icon="WINDOW" if editor else "PROPERTIES",
        )
        if not editor:
            layout.label(
                text=pages.SURFACE["fallback_props"],
                icon="INFO",
            )
        error = ui.surface_error()
        if error:
            layout.label(text=f"Editor type failed: {error}", icon="ERROR")

        message = getattr(settings, "status", "")
        if message:
            layout.label(text=message, icon=status_icon(settings))


def page_panels() -> list[type[Panel]]:
    """Every sidebar panel that belongs to a page, in registration order."""
    return [
        panel
        for panel in (*ui.CLASSES, *ui_mods.CLASSES)
        if isinstance(panel, type)
        and issubclass(panel, Panel)
        and panel.bl_idname in PAGE_BY_ID
    ]


CLASSES = [DMF_PT_props_main] + [
    mirror(panel, PAGE_BY_ID[panel.bl_idname]) for panel in page_panels()
]
_REGISTERED: list[type] = []


def register() -> None:
    for cls in CLASSES:
        bpy.utils.register_class(cls)
        _REGISTERED.append(cls)


def unregister() -> None:
    while _REGISTERED:
        bpy.utils.unregister_class(_REGISTERED.pop())

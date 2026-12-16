# -*- coding: utf-8 -*-
"""
Pipeline Setup for Studio Toolbar in Blender — the same pages and settings as the Pipeline
Setup of Max, Maya, Houdini and Nuke (Project · Departments · Tasks · Output), written to the
same files:
    ~/.studio-toolbar/pipeline_config.ini      (keys this dialog doesn't know are kept)
    ~/.studio-toolbar/pipeline_presets.json
Blender has no Qt, so it's a native dialog.
"""

import os, sys, json, time
import bpy
from bpy.props import (StringProperty, BoolProperty, EnumProperty, IntProperty,
                       CollectionProperty, PointerProperty)

try:
    from . import stm_pipeline as P
except ImportError:
    import stm_pipeline as P


def _pkg():
    return sys.modules[__package__]


# ── data ──────────────────────────────────────────────────────────────────────
class STM_SetupItem(bpy.types.PropertyGroup):
    """A task (name + folders inside its master folder) or a folder (name only)."""
    name: StringProperty(name="Name")
    subs: StringProperty(name="Inside the master folder",
                         description="Folders created inside this task's master (scenes) folder, comma-separated")


class STM_SetupDept(bpy.types.PropertyGroup):
    name: StringProperty(name="Name")
    has_tasks: BoolProperty(name="Has tasks", description="Dept › task › folders (like 3D). Off: the department goes "
                                                         "straight to its folders (like Comp)")
    folders: CollectionProperty(type=STM_SetupItem)
    folder_index: IntProperty()
    master: StringProperty(name="Master folder", description="The scenes / scripts folder")
    inner: StringProperty(name="Inside the master folder",
                          description="Folders created inside the master folder, comma-separated")
    tasks: CollectionProperty(type=STM_SetupItem)
    task_index: IntProperty()


_PRESET_ITEMS = {"items": []}
_TDEPT_ITEMS = {"items": []}

def _preset_items(self, context):
    names = sorted(P.load_presets())
    items = [(n, n, "") for n in names] or [("__none__", "(no presets saved)", "")]
    _PRESET_ITEMS["items"] = items                       # keep the strings alive for Blender
    return items

def _tdept_items(self, context):
    items = [(d.name, d.name, "") for d in self.depts if d.has_tasks and d.name.strip()] or [(P.DEPT_FOLDER, P.DEPT_FOLDER, "")]
    _TDEPT_ITEMS["items"] = items
    return items


class STM_Setup(bpy.types.PropertyGroup):
    tab: EnumProperty(items=[("PROJECT", "Project", "Where your projects live and which folders are listed"),
                             ("DEPARTMENTS", "Departments", "Folders at the 3D level of each shot (3D, Comp, DMP…)"),
                             ("TASKS", "Tasks", "Tasks of each department and the folders inside them"),
                             ("OUTPUT", "Output", "Snapshots and render frame numbering")],
                      default="PROJECT")
    root:      StringProperty(name="Root path", description="Root drive or path where projects live  (e.g.  T:  or  //server/projects)")
    prefix:    StringProperty(name="Project prefix", description="Prefix that identifies project folders (e.g. VFX- → VFX-MOR…). Empty = every folder in the root is a project")
    seq_show:  StringProperty(name="Sequence  ·  Show", description="Sequence / episode folders listed — comma-separated, wildcards * ? [0-9]")
    exclude:   StringProperty(name="Hide", description="Folders inside a project that are not sequences — comma-separated")
    shot_show: StringProperty(name="Shot  ·  Show", description="Shot folders listed — {project} = the project code")
    shot_hide: StringProperty(name="Hide", description="Shot folders never listed")
    plates:    StringProperty(name="Plates folder", description="Folder inside each shot with the plates (one subfolder per take)")
    depts: CollectionProperty(type=STM_SetupDept)
    dept_index: IntProperty()
    tdept: EnumProperty(name="Department", items=_tdept_items, description="Department whose tasks you edit")
    thumb_subfolder: StringProperty(name="Save into", description="Which task folder receives the viewport snapshots")
    thumb_subdir: StringProperty(name="Inside folder", description="Optional folder inside it, e.g. snapshots")
    snap_maxfile: BoolProperty(name="Scene filename", default=True)
    snap_shot:    BoolProperty(name="Shot", default=False)
    snap_task:    BoolProperty(name="Task", default=False)
    snap_camera:  BoolProperty(name="Camera / view", default=True)
    render_sep: EnumProperty(name="Frame separator",
                             items=[("_", "Underscore   shot_v001_0001.exr", ""), (".", "Dot   shot_v001.0001.exr", "")])
    preset: EnumProperty(name="Preset", items=_preset_items)
    preset_name: StringProperty(name="Name", description="Name for the new preset")


def _bool(cfg, key, default):
    v = cfg.get(key, default)
    return v if isinstance(v, bool) else (str(v).lower() != "false" if default else str(v).lower() == "true")

def _csv(items):
    return ", ".join(items)

def _uncsv(text):
    return [x.strip() for x in str(text).split(",") if x.strip()]

def is3d(d):
    return d.name.strip().lower() == P.DEPT_FOLDER.lower()

def dept3d(st):
    return next((d for d in st.depts if is3d(d)), None)

def tdept(st):
    """The department shown on the Tasks page."""
    return next((d for d in st.depts if d.name == st.tdept), None) or dept3d(st)

def load_into(st, cfg):
    st.root      = str(cfg.get("root_drive", "T:"))
    st.prefix    = str(cfg.get("project_prefix", "") or "")
    st.exclude   = str(cfg.get("seq_exclude", ""))
    st.seq_show  = str(cfg.get("seq_show", ""))
    st.shot_show = str(cfg.get("shot_show", ""))
    st.shot_hide = str(cfg.get("shot_hide", ""))
    st.plates    = str(cfg.get("plates_folder", "") or "_input")
    st.depts.clear()
    for d in P.departments(cfg):
        it = st.depts.add()
        it.name, it.has_tasks = d["name"], bool(d["has_tasks"])
        for f in d.get("folders", []):
            it.folders.add().name = f
        it.master = d.get("master") or ""
        it.inner = _csv(d.get("inner", []))
        for t, subs in d.get("tasks", []):
            x = it.tasks.add(); x.name = t; x.subs = _csv(subs)
        it.folder_index = it.task_index = 0
    st.dept_index = 0
    try: st.tdept = P.DEPT_FOLDER
    except TypeError: pass
    d3 = dept3d(st)
    folders = [f.name for f in d3.folders] if d3 else []
    st.thumb_subfolder = str(cfg.get("thumb_subfolder", folders[1] if len(folders) > 1 else ""))
    st.thumb_subdir = str(cfg.get("thumb_subdir", ""))
    st.snap_maxfile = _bool(cfg, "snap_inc_maxfile", True)
    st.snap_shot    = _bool(cfg, "snap_inc_shot", False)
    st.snap_task    = _bool(cfg, "snap_inc_task", False)
    st.snap_camera  = _bool(cfg, "snap_inc_camera", True)
    st.render_sep   = "." if cfg.get("render_sep", "_") == "." else "_"

def _folders(d):
    return [f.name.strip() for f in d.folders if f.name.strip()]

def form_data(st):
    d3 = dept3d(st)
    folders = _folders(d3) if d3 else list(P.DEFAULT_STAGES)
    master = P.master_of(folders, d3.master if d3 else None)
    subs = ([master] if master else []) + [f for f in folders if f != master]       # classic order: scenes first
    tasks = [t.name.strip() for t in d3.tasks if t.name.strip()] if d3 else []
    mapping = {t.name.strip(): _uncsv(t.subs) for t in d3.tasks if t.name.strip()} if d3 else {}
    depts = []
    for d in st.depts:
        n = d.name.strip()
        if not n: continue
        if is3d(d):
            depts.append({"name": P.DEPT_FOLDER, "has_tasks": True})
            continue
        f = _folders(d)
        e = {"name": n, "has_tasks": bool(d.has_tasks), "folders": f, "master": P.master_of(f, d.master)}
        if d.has_tasks:
            e["tasks"] = [[t.name.strip(), _uncsv(t.subs)] for t in d.tasks if t.name.strip()]
        else:
            e["inner"] = _uncsv(d.inner)
        depts.append(e)
    return {
        "departments":        json.dumps(depts),
        "plates_folder":      st.plates.strip().strip("/\\") or "_input",
        "seq_show":           st.seq_show.strip(),
        "shot_show":          st.shot_show.strip(),
        "shot_hide":          st.shot_hide.strip(),
        "seq_hide":           "",
        "root_drive":         st.root.strip().rstrip("\\"),
        "project_prefix":     st.prefix.strip(),
        "seq_exclude":        st.exclude.strip(),
        "tasks":              ",".join(tasks),
        "sub_projects":       subs[0] if len(subs) > 0 else "1_projects",
        "sub_review":         subs[1] if len(subs) > 1 else "2_review",
        "sub_publish":        subs[2] if len(subs) > 2 else "3_publish",
        "extra_subs":         ",".join(subs[3:]),
        "task_projects_subs": json.dumps(mapping) if mapping else "",
        "thumb_subfolder":    st.thumb_subfolder,
        "thumb_subdir":       st.thumb_subdir.strip(),
        "snap_inc_maxfile":   st.snap_maxfile,
        "snap_inc_shot":      st.snap_shot,
        "snap_inc_task":      st.snap_task,
        "snap_inc_camera":    st.snap_camera,
        "render_sep":         st.render_sep,
    }

_FOUND = {"key": None, "t": 0, "val": None}

def _found_projects(root, prefix):
    """Projects under root (cached a few seconds: the dialog redraws a lot)."""
    key = (root, prefix)
    if _FOUND["key"] == key and time.monotonic() - _FOUND["t"] < 3:
        return _FOUND["val"]
    scan = root + os.sep if root.endswith(":") else root
    val = None if not P.reachable(scan, 2.0) else sorted(d[len(prefix):] for d in P.listdirs(scan) if P.is_project_dir(d, prefix))
    _FOUND.update(key=key, t=time.monotonic(), val=val)
    return val


# ── lists ─────────────────────────────────────────────────────────────────────
class STM_UL_setup(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        row = layout.row(align=True)
        if active_propname == "dept_index":                       # Departments
            split = row.split(factor=0.62, align=True)
            split.prop(item, "name", text="", emboss=False, icon="FILE_FOLDER")
            r = split.row(); r.enabled = not is3d(item)
            r.prop(item, "has_tasks", text="tasks")
        elif active_propname == "task_index":                     # a department's tasks
            split = row.split(factor=0.42, align=True)
            split.prop(item, "name", text="", emboss=False, icon="FILE_FOLDER")
            split.prop(item, "subs", text="", emboss=False, icon="FOLDER_REDIRECT")
        else:                                                     # a department's folders (data = the dept)
            master = P.master_of(_folders(data), data.master)
            on = item.name.strip() == master
            op = row.operator("stm.setup_master", text="", emboss=False,
                              icon="CHECKBOX_HLT" if on else "CHECKBOX_DEHLT")
            op.dept, op.folder = data.name, item.name
            split = row.split(factor=0.6, align=True)
            split.prop(item, "name", text="", emboss=False)
            low = item.name.lower()
            tag = "scenes / scripts" if on else ("review" if "review" in low else "renders" if "publish" in low else "")
            if is3d(data) and item.name == context.window_manager.stm_setup.thumb_subfolder:
                tag = (tag + " · snapshots").strip(" ·")
            split.label(text=tag)


class STM_OT_setup_master(bpy.types.Operator):
    bl_idname = "stm.setup_master"
    bl_label = "Master folder"
    bl_description = "Tick the master folder: the scenes / scripts folder (only one)"
    bl_options = {"INTERNAL"}
    dept: StringProperty()
    folder: StringProperty()

    def execute(self, context):
        st = context.window_manager.stm_setup
        d = next((x for x in st.depts if x.name == self.dept), None)
        if d: d.master = self.folder
        return {"FINISHED"}


class STM_OT_setup_list(bpy.types.Operator):
    bl_idname = "stm.setup_list"
    bl_label = "Edit list"
    bl_options = {"INTERNAL"}
    target: EnumProperty(items=[("DEPTS", "Departments", ""), ("FOLDERS", "Folders", ""), ("TASKS", "Tasks", "")])
    action: EnumProperty(items=[("ADD", "Add", ""), ("REMOVE", "Remove", ""), ("UP", "Up", ""), ("DOWN", "Down", "")])
    scope: EnumProperty(items=[("DEPT", "Departments page", ""), ("TDEPT", "Tasks page", "")], default="TDEPT")

    @classmethod
    def description(cls, context, props):
        what = {"DEPTS": "department", "FOLDERS": "folder", "TASKS": "task"}[props.target]
        return {"ADD": f"Add a {what}", "REMOVE": f"Delete the selected {what}",
                "UP": "Move up", "DOWN": "Move down"}[props.action]

    def execute(self, context):
        st = context.window_manager.stm_setup
        if self.target == "DEPTS":
            owner, coll, idx_name = st, st.depts, "dept_index"
        else:
            owner = (st.depts[st.dept_index] if 0 <= st.dept_index < len(st.depts) else None) \
                if self.scope == "DEPT" else tdept(st)
            if owner is None: return {"CANCELLED"}
            coll, idx_name = (owner.folders, "folder_index") if self.target == "FOLDERS" else (owner.tasks, "task_index")
        idx = getattr(owner, idx_name)
        if self.target == "DEPTS" and self.action == "REMOVE" and 0 <= idx < len(coll) and is3d(coll[idx]):
            self.report({"WARNING"}, "3D is fixed"); return {"CANCELLED"}
        if self.action == "ADD":
            it = coll.add()
            if self.target == "DEPTS":
                it.name = "NewDept"
                for f in P.DEFAULT_STAGES: it.folders.add().name = f
                it.master = P.DEFAULT_STAGES[0]
            elif self.target == "TASKS":
                it.name = "new_task"; it.subs = "textures"
            else:
                it.name = "new_folder"
            setattr(owner, idx_name, len(coll) - 1)
        elif self.action == "REMOVE" and 0 <= idx < len(coll):
            coll.remove(idx); setattr(owner, idx_name, max(0, min(idx, len(coll) - 1)))
        elif self.action == "UP" and idx > 0:
            coll.move(idx, idx - 1); setattr(owner, idx_name, idx - 1)
        elif self.action == "DOWN" and idx < len(coll) - 1:
            coll.move(idx, idx + 1); setattr(owner, idx_name, idx + 1)
        return {"FINISHED"}


class STM_OT_setup_preset(bpy.types.Operator):
    bl_idname = "stm.setup_preset"
    bl_label = "Preset"
    bl_options = {"INTERNAL"}
    action: EnumProperty(items=[("LOAD", "Load", ""), ("SAVE", "Save", ""), ("DELETE", "Delete", ""), ("EXAMPLE", "Example", "")])

    @classmethod
    def description(cls, context, props):
        return {"LOAD": "Load the selected preset into this dialog (applied when you press Save & Apply)",
                "SAVE": "Save the current settings as a preset with this name (shared with the other toolbars)",
                "DELETE": "Delete the selected preset",
                "EXAMPLE": "Fill every page with a ready-made studio setup: root, prefix, filters, departments, "
                           "tasks and their folders, snapshots and plates (applied when you press Save & Apply)"}[props.action]

    def execute(self, context):
        st = context.window_manager.stm_setup
        presets = P.load_presets()
        if self.action == "EXAMPLE":
            load_into(st, dict(P.cfg_raw(), **P.EXAMPLE_SETUP))
        elif self.action == "LOAD":
            if st.preset in presets:
                load_into(st, dict(P.cfg_raw(), **presets[st.preset]))
        elif self.action == "SAVE":
            name = st.preset_name.strip()
            if not name:
                self.report({"WARNING"}, "Type a name for the preset"); return {"CANCELLED"}
            presets[name] = form_data(st)
            P.save_presets(presets)
            st.preset_name = ""
            try: st.preset = name
            except TypeError: pass
            self.report({"INFO"}, f"Preset '{name}' saved")
        elif self.action == "DELETE" and st.preset in presets:
            presets.pop(st.preset); P.save_presets(presets)
        return {"FINISHED"}


class STM_OT_setup(bpy.types.Operator):
    bl_idname = "stm.setup"
    bl_label = "Pipeline Setup"
    bl_description = "Pipeline Setup — projects, folder filters, departments, tasks and output (shared by every Studio Toolbar)"

    def invoke(self, context, event):
        load_into(context.window_manager.stm_setup, P.cfg_raw())
        kw = {"width": 760}
        try:
            return context.window_manager.invoke_props_dialog(self, confirm_text="Save & Apply", **kw)
        except TypeError:                                  # Blender < 4.1
            return context.window_manager.invoke_props_dialog(self, **kw)

    def draw(self, context):
        st = context.window_manager.stm_setup
        lay = self.layout
        lay.row().prop(st, "tab", expand=True)
        lay.separator()
        getattr(self, "_draw_" + st.tab.lower())(lay, st)
        lay.separator()
        box = lay.box()
        row = box.row(align=True)
        row.label(text="Preset", icon="PRESET")
        row.prop(st, "preset", text="")
        row.operator("stm.setup_preset", text="Load").action = "LOAD"
        row.operator("stm.setup_preset", text="", icon="TRASH").action = "DELETE"
        row.separator()
        try:
            row.prop(st, "preset_name", text="", placeholder="new preset name")
        except TypeError:
            row.prop(st, "preset_name", text="")
        row.operator("stm.setup_preset", text="Save as").action = "SAVE"
        row.separator()
        row.operator("stm.setup_preset", text="Load example").action = "EXAMPLE"
        box.label(text=f"Saved to {P.CONFIG_PATH}  ·  shared with Max, Maya, Houdini and Nuke", icon="INFO")

    @staticmethod
    def _hint(col, text, icon="NONE"):
        r = col.row(); r.scale_y = 0.8; r.enabled = False; r.label(text=text, icon=icon)

    def _draw_project(self, lay, st):
        col = lay.column()
        col.use_property_split = True; col.use_property_decorate = False
        col.prop(st, "root"); col.prop(st, "prefix")
        box = lay.box(); box.label(text="Folder filters", icon="FILTER")
        for show, hide in (("seq_show", "exclude"), ("shot_show", "shot_hide")):
            row = box.row(); s = row.split(factor=0.55)
            c = s.column(); c.use_property_split = True; c.use_property_decorate = False; c.prop(st, show)
            c = s.column(); c.use_property_split = True; c.use_property_decorate = False; c.prop(st, hide)
        self._hint(box.column(), "Comma-separated · wildcards  * ? [0-9]  · not case-sensitive · {project} = the project code.")
        self._hint(box.column(), "Empty Show = every folder, so any studio layout works  (e.g.  [0-9]*  ·  {project}_*  — see Load example).")
        col = lay.column()
        root = st.root.strip().rstrip("\\/") or "T:"
        pfx = st.prefix.strip()
        col.label(text=f"Project folders look like:   {root}{os.sep if ':' in root else '/'}{pfx}MYPROJECT")
        found = _found_projects(root, pfx)
        if found is None:
            col.label(text="Root path not found on this machine", icon="ERROR")
        elif found:
            more = f"  +{len(found) - 10} more" if len(found) > 10 else ""
            col.label(text=f"{len(found)} project{'s' if len(found) != 1 else ''} found:  " + ", ".join(found[:10]) + more,
                      icon="CHECKMARK")
        else:
            col.label(text=f"No folders starting with “{pfx}” in this root" if pfx else "No folders in this root", icon="QUESTION")
        if os.environ.get("STM_ROOT"):
            self._hint(col, f"This machine overrides the root with STM_ROOT = {os.environ['STM_ROOT']}", "INFO")

    def _list(self, lay, owner, coll, idx, target, scope="TDEPT", rows=6, move=True):
        row = lay.row()
        row.template_list("STM_UL_setup", f"{target}_{scope}", owner, coll, owner, idx, rows=rows)
        col = row.column(align=True)
        for action, icon in (("ADD", "ADD"), ("REMOVE", "REMOVE")) + ((("UP", "TRIA_UP"), ("DOWN", "TRIA_DOWN")) if move else ()):
            if action == "UP": col.separator()
            op = col.operator("stm.setup_list", text="", icon=icon); op.target = target; op.action = action; op.scope = scope

    def _draw_departments(self, lay, st):
        self._hint(lay.column(), "Folders inside each shot, at the same level as 3D (Comp, DMP…). "
                                 "Each one has tasks (like 3D) or goes straight to its folders.")
        split = lay.split(factor=0.45)
        left = split.column()
        left.label(text="Department folders")
        self._list(left, st, "depts", "dept_index", "DEPTS", rows=8)
        self._hint(left, "Double-click to rename · 3D is fixed")
        right = split.column()
        d = st.depts[st.dept_index] if 0 <= st.dept_index < len(st.depts) else None
        if d is None:
            right.label(text="Select a department")
        elif d.has_tasks:
            right.label(text=f"{d.name}  has tasks", icon="CHECKMARK")
            self._hint(right, f"{d.name} › <task> › " + " · ".join(_folders(d) or P.DEFAULT_STAGES))
            self._hint(right, "Its tasks and the folders inside each task are on the Tasks page.")
            op = right.operator("wm.context_set_enum", text="Edit its tasks", icon="FORWARD")
            op.data_path, op.value = "window_manager.stm_setup.tab", "TASKS"
        else:
            right.label(text=f"Folders inside  {d.name}   (✓ = master folder)")
            self._list(right, d, "folders", "folder_index", "FOLDERS", scope="DEPT", rows=5)
            master = P.master_of(_folders(d), d.master)
            col = right.column(); col.use_property_split = False
            col.label(text=f"Inside  {master or 'master'}  (comma-separated)")
            col.prop(d, "inner", text="")
        lay.separator()
        col = lay.column(); col.use_property_split = True; col.use_property_decorate = False
        col.prop(st, "plates")

    def _draw_tasks(self, lay, st):
        row = lay.row(); row.use_property_split = True; row.use_property_decorate = False
        row.prop(st, "tdept")
        d = tdept(st)
        if d is None: return
        split = lay.split(factor=0.55)
        left = split.column()
        master = P.master_of(_folders(d), d.master) or "master"
        hdr = left.row().split(factor=0.42)
        hdr.label(text="Tasks (+ button)")
        hdr.label(text=f"Inside  task / {master}")
        self._list(left, d, "tasks", "task_index", "TASKS", rows=9)
        self._hint(left, "Double-click to rename · new tasks get  textures  by default.")
        right = split.column()
        right.label(text="Folders inside each task  (✓ = master)")
        self._list(right, d, "folders", "folder_index", "FOLDERS", rows=5)
        box = right.box(); col = box.column(align=True)
        task = d.tasks[d.task_index] if 0 <= d.task_index < len(d.tasks) else None
        col.label(text=f"{d.name}\\{task.name if task else 'task'}\\", icon="FILE_FOLDER")
        for f in _folders(d):
            col.label(text=f"      {f}\\", icon="BLANK1")
            if f == master and task:
                for ps in _uncsv(task.subs):
                    col.label(text=f"            {ps}\\", icon="BLANK1")

    def _draw_output(self, lay, st):
        box = lay.box(); box.label(text="Viewport snapshots", icon="IMAGE_DATA")
        col = box.column(); col.use_property_split = True; col.use_property_decorate = False
        d3 = dept3d(st)
        if d3 is not None:
            col.prop_search(st, "thumb_subfolder", d3, "folders")
        else:
            col.prop(st, "thumb_subfolder")
        col.prop(st, "thumb_subdir")
        row = box.row(align=True)
        for k in ("snap_maxfile", "snap_shot", "snap_task", "snap_camera"):
            row.prop(st, k, toggle=True)
        parts = [n for k, n in (("snap_maxfile", "scenefile"), ("snap_shot", "shot"),
                                ("snap_task", "task"), ("snap_camera", "cam1")) if getattr(st, k)]
        self._hint(box.column(), f"Example:  {'_'.join(parts or ['snapshot'])}_v001.jpg")
        box = lay.box(); box.label(text="Render frames", icon="RENDER_ANIMATION")
        col = box.column(); col.use_property_split = True; col.use_property_decorate = False
        col.prop(st, "render_sep")
        self._hint(box.column(), "Example:  MOR_010_0010_lighting_v001" + st.render_sep + "1001.exr")

    def execute(self, context):
        st = context.window_manager.stm_setup
        for d in st.depts:
            if is3d(d) and not [t for t in d.tasks if t.name.strip()]:
                self.report({"ERROR"}, "3D needs at least one task"); return {"CANCELLED"}
            if not _folders(d):
                self.report({"ERROR"}, f"{d.name} needs at least one folder"); return {"CANCELLED"}
        data = form_data(st)
        try:
            P.save_cfg(data)                  # merges: keeps keys only other toolbars know about
        except Exception as e:
            self.report({"ERROR"}, f"Could not save the config: {e}"); return {"CANCELLED"}
        pkg = _pkg()
        try:
            pkg.refresh_after_setup(context)
        except Exception as e:
            print(f"[STM] refresh after setup: {e}")
        self.report({"INFO"}, "Pipeline setup saved")
        return {"FINISHED"}


classes = (STM_SetupItem, STM_SetupDept, STM_Setup, STM_UL_setup, STM_OT_setup_master,
           STM_OT_setup_list, STM_OT_setup_preset, STM_OT_setup)

def register():
    for c in classes: bpy.utils.register_class(c)
    bpy.types.WindowManager.stm_setup = PointerProperty(type=STM_Setup)

def unregister():
    del bpy.types.WindowManager.stm_setup
    for c in reversed(classes): bpy.utils.unregister_class(c)

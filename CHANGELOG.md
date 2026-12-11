# Changelog

## 0.4.0
- **Pipeline Setup unified** with Nuke, Maya, Houdini and Blender — same pages, same file (native dialog):
  - **Project**: root, prefix and **folder filters** like VFX Explorer — Sequence Show `[0-9]*` / Hide
    (3D, SOURCE…), Shot Show `{project}_*` / Hide. Wildcards `* ? [0-9]`, `{project}`; clear Show to list
    every folder, so any studio layout works. The dropdowns follow them.
  - **Departments** (new, between Project and Tasks): the folders next to 3D (Comp, DMP…), each with
    tasks or straight to its folders, a ticked master folder and folders inside it; plates folder (`_input`).
  - **Tasks**: pick the department; its tasks, the folders inside every task (tick the master folder)
    and what goes inside the master per task — the old Folders page lives here now.
  - **Output**: snapshots and frame separator, with a 1001 example.
- Shared core 0.5.1 (`stm_pipeline.py`, same as Nuke): faster folder listing on network drives.

## 0.3.0
- SET RENDER with Max's naming rules: version from the .blend, name from the .blend or the dropdowns
  (SHOT NAME), New version / Overwrite prompt, EXR, compositor File Output nodes.
- ⚙ Pipeline Setup (native dialog) — same `pipeline_config.ini` and presets as Max and Houdini.
- Status with a fixed width; history behind the clock button. Wider shot dropdown.

## 0.2.0
- Bar moved to the 3D View tool settings bar (below the menus, above the viewport).
- OPEN uses its own file browser that starts in the task's scenes folder.

## 0.1.0
- Project / Sequence / Shot / Task navigation, + task, GET, folders, OPEN ▾, SAVE ▾ with versions.

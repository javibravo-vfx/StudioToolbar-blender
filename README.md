<div align="center">
  <img src="assets/icon256.png" width="96" alt="Studio Toolbar logo">
  <h1>Studio Toolbar for Blender</h1>
  <p><strong>A pipeline toolbar for Blender: projects, shots, versions and renders, above the viewport.</strong></p>
</div>

## Download

| Blender | Download |
| :--- | :--- |
| Blender 4.2 or newer | **[Download Studio Toolbar for Blender — ZIP](https://github.com/javibravo-vfx/StudioToolbar-blender/releases/latest)** |

1. In Blender: **Edit ▸ Preferences ▸ Get Extensions ▸ ▾ ▸ Install from Disk…** and pick the ZIP.
2. The bar appears in the 3D View's tool settings bar (if it's hidden: **View ▸ Tool Settings**) and in the sidebar ▸ **Studio** tab.

For the whole studio, unzip it into `T:\.studio-toolbar\blender\studio_toolbar\` and add `T:\.studio-toolbar\blender` as a local repository with **Custom Directory** — see the [user guide](docs/USER-GUIDE.md#install).

Nothing else to install. Set your root, project prefix and folder layout in **⚙ Pipeline Setup**.

**Part of Studio Toolbar** — also for [3ds Max](https://github.com/javibravo-vfx/StudioToolbar-max), [Maya](https://github.com/javibravo-vfx/StudioToolbar-maya), [Houdini](https://github.com/javibravo-vfx/StudioToolbar-houdini) and [Nuke](https://github.com/javibravo-vfx/StudioToolbar-nuke), with the same pipeline settings.

## Features

- **Pipeline navigation** — Project › Sequence › Shot › Task dropdowns, read from disk; **+** creates task folders.
- **Versioned scenes** — open recent versions, save the next one in one click; GET reads the shot from the open .blend.
- **Set Render** — EXR output to the task's publish folder, versioned with the .blend, compositor File Output nodes too.
- **One Pipeline Setup** — folder filters, departments, tasks and outputs for any studio layout, shared by every Studio Toolbar. Native dialog.

## Screenshots

**Toolbar**

![Studio Toolbar for Blender — Toolbar](docs/screenshot.png)

---

[User guide](docs/USER-GUIDE.md) · [Release notes](https://github.com/javibravo-vfx/StudioToolbar-blender/releases)

Created by **Javi Bravo**.

---

<p align="center">If this keeps your Blender pipeline tidy and you'd like to support the project, buy me a coffee! ☕</p>

<p align="center">
  <a href="https://ko-fi.com/R6R51FQ52H"><img src="assets/kofi-support.svg" width="212" alt="Support me on Ko-fi"></a>
</p>

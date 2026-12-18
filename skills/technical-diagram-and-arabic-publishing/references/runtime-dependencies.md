# Runtime dependencies

Use an isolated Python environment and install the requirements for the selected lane. Full rendering tests also require a working Chromium executable, Inkscape, Fontconfig, Noto Naskh Arabic and appropriate system libraries for Cairo and WeasyPrint. See [the original engine notes](tdap-v2-engine.md). The requirements list identifies dependencies, not a verified lockfile. No installation is automatic.

The optional GLB readback and generic 3D views require trimesh, NumPy, SciPy and VTK; headless Linux may require a virtual X server and Mesa OpenGL/EGL. Full CI exercises these optional lanes.

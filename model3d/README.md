# 3D model

Source files of the interactive 3D model (Claude "3D Builds", Partdown CAD language, millimetres, Z up).

View it online: https://claude.ai/artifact/8CZtf8x84FfDmbDdZueeGT

| Files | Contents |
|---|---|
| `main.asm.txt` | The whole robot and its joints |
| `*.part.txt` | One part each |
| `*.stl.txt` | Imported printed parts (base64-encoded STL) |
| `build_it.tab.txt` | Assembly steps |
| `try_it.tab.txt` | Shirt folding simulation |
| `check_torque.tab.txt` | Estimated servo load |

The files are not opened by GitHub or a slicer directly. For printing use the STL files in `cad/`.
The assembly steps here are an English translation of the ones shown online.

## Offline viewer

`visualization/robot_full.html` shows the whole robot without Claude. Download it and open it in a browser. You can rotate and zoom, move each wing, play the folding sequence and go through the assembly steps. It is a snapshot and does not update when the model changes.

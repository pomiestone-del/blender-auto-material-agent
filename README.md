# Blender Auto Material Agent CLI

Run inside Blender:

**macOS / Linux:**
```bash
blender --background --python agent.py -- \
  --sample /path/to/sample.blend \
  --input /path/to/models \
  --output /path/to/output \
  --save-rule /path/to/rule.json \
  --glb
```

**Windows (PowerShell):**
```powershell
& "C:\Program Files\Blender Foundation\Blender 4.x\blender.exe" --background --python agent.py -- `
  --sample "C:\path\to\sample.blend" `
  --input "C:\path\to\models" `
  --output "C:\path\to\output" `
  --save-rule "C:\path\to\rule.json" `
  --glb
```

**Windows (CMD):**
```cmd
"C:\Program Files\Blender Foundation\Blender 4.x\blender.exe" --background --python agent.py -- ^
  --sample "C:\path\to\sample.blend" ^
  --input "C:\path\to\models" ^
  --output "C:\path\to\output" ^
  --save-rule "C:\path\to\rule.json" ^
  --glb
```

> **Windows 提示：** 建议在运行前设置 `set PYTHONUTF8=1`（CMD）或 `$env:PYTHONUTF8=1`（PowerShell）以确保中文输出正常显示。

## Notes

- This repository implements a v1 flow-first architecture.
- `bpy` interactions are isolated in `blender_auto_material/blender_adapter.py`.
- Unit tests focus on pure Python components and do not require Blender.
- All file paths passed to Blender's Python API are normalized to forward slashes for cross-platform compatibility.

---
name: blender-workbench
description: Blender 无头建模工作台（modeling.blender）——本机单文件 CLI（wb.py），驱动无头 Blender 5.2 读/建/改/渲染/核对/导出 .blend：inspect 读回场景事实，new_scene 从零建场景并保存 .blend，modify 顺序执行对象/材质/灯光/相机/修改器/网格/集合/关键帧/图像/渲染设置操作并另存，render 真实出图 PNG（预设视角/已有相机/orbit + 自动取景 + 多帧 frames/frame_range + 联系表；CYCLES/EEVEE/WORKBENCH），verify 重开核对与 baseline diff，export 导出 glb/gltf/obj/fbx 并自动回读，import_model 导入别的模型继续编辑，ref_image 装参考图。需要新建或修改 .blend、出渲染图、核对场景、导出/导入模型时使用。不做骨骼/蒙皮/骨架动画编辑、不做着色器节点编辑、不操作已打开的 GUI 场景。
---

# Blender 无头建模工作台 · `blender-workbench`

- 入口：`C:/中枢核心/中央/能力库/workbenches/modeling/blender/wb.py`（系统 Python 3.11，仅标准库；PIL 可选，本机已装，用于 PNG 像素统计与联系表）
- 契约：同目录 `workbench.json`（8 个动作的 input/output/verify 说明，中央网关据此做 workbench_list）；`README.md`（完整参数、字段、限制）；自测 `test_wb.py`
- 内层：`_blender_runner.py` 在 Blender 进程内执行，无需直接调用
- Blender：`C:/Program Files/Blender Foundation/Blender 5.2/blender.exe`（5.2.3 LTS；每次 `-b --factory-startup -Y` 无头运行，不加载插件、不写偏好、不联网、不读凭据）
- 证据：`C:/中枢核心/中央/档案馆/evidence/blender-wb/manifest.json`（演练：31 步 / 100 检查 / 0 失败）；跨任务复用 `C:/中枢核心/中央/档案馆/evidence/blender-wb/reuse/README.md` + `reuse_manifest.json`（证据等级 `reused`：流程 `e2e.rehearsal` 实调本工作台三步；外部 `sf3d_test.glb` 走 import_model→inspect→render→export→verify 全链）

## 何时用

- 需要**新建一个 .blend 并保存**（`new_scene`，默认摄影棚 starter 或完全自定义）。
- 需要**读回 .blend 的事实**（对象/变换/网格计数/材质/灯光/相机/世界/渲染设置/图像/包围盒/自定义属性/集合归属/动画关键帧）→ `inspect`。
- 需要**改场景**（移动/旋转/缩放/增删/复制对象，加修改器、布尔开槽并应用，编辑网格，改材质、灯光、相机、渲染设置、世界、自定义属性，插关键帧，管理集合，读入并打包图像）→ `modify`（写新文件，不覆盖源）。
- 需要**真实渲染出图**（PNG；多视角/orbit/已有相机；自动取景；多帧 `frames`/`frame_range`；联系表；Cycles CPU/GPU、EEVEE、Workbench）→ `render`。
- 需要**核对 .blend 是否符合期望 / 与旧版 diff** → `verify`。
- 需要**导出 glb/gltf/obj/fbx 并回读核对** → `export`；需要**把别的模型导入为可继续编辑的 .blend** → `import_model`。
- 需要**把参考图装进 .blend**（IMAGE 空物体或相机背景图）→ `ref_image`。

## 何时不用

- 骨骼姿态、蒙皮权重、骨架动画编辑（ARMATURE 仅读回骨骼名）。`keyframe` 只支持对象 `location`/`rotation`/`scale` 通道（按 `rotation_mode` 写入），不做约束/驱动器/NLA/形态键动画。
- 着色器节点图编辑（材质只读写 Principled BSDF 的常用输入）。`load_image`/`pack_images` 可把图像读入并打包进 `.blend`，但不自动接线到材质节点。
- 已打开的 GUI 场景实时编辑：那是 Blender MCP 插件（`blender-mcp`，由 mcp-server 组另行安装）的路线；**本技能不安装、不依赖该插件**，本工作台一律无头 `--factory-startup`，看不到、也不操作 GUI 里打开的场景。
- 只输入文字让 AI 生成 3D 模型（走其它工具），本工作台负责 Blender 工程读写、出图与格式转换。

## 调用方式（绝对路径）

```bash
WB="C:/中枢核心/中央/能力库/workbenches/modeling/blender/wb.py"
python "$WB" --list-actions          # 只读：动作表 JSON（ok/id/name/domain/evidence/entry/actions，取自 workbench.json）
python "$WB" --help                  # 只读：用法 + 动作名
python "$WB" <action> --args '<json>'
python "$WB" <action> --args-file args.json
python "$WB" <action> --args -        # 从 stdin 读 UTF-8 JSON
```

PowerShell 等价：`& 'C:\Program Files\Python311\python.exe' -B -X utf8 'C:\中枢核心\中央\能力库\workbenches\modeling\blender\wb.py' <action> --args '{"…"}'`。Git Bash 下直接 `python` 即可；推荐加 `-B` 不写 `__pycache__`。

- 公共参数（所有动作）：`overwrite`（bool，默认 false）、`save_facts`（把 `facts` 另存为 JSON 文件并登记为 `json` 产物）、`log`（Blender 原始日志另存路径，登记为 `log` 产物）、`blender`（显式 Blender 可执行文件路径）。
- CLI 选项：`--blender PATH`、`--timeout 秒`（正的有限数，默认 900）、`--pretty`。Blender 查找顺序：`--blender` → 环境变量 `BLENDER_EXE` → `args.blender` → `workbench.json.requires.blender.path` → `PATH`。
- 路径：`--args` 里的相对路径相对当前工作目录；推荐用绝对路径（正斜杠或反斜杠均可）。输出父目录会自动创建。
- 在 `C:/中枢核心/中央` 下可写相对路径 `能力库/workbenches/modeling/blender/wb.py`；在其它目录请用上面的绝对路径。

## 返回协议

stdout **只输出一个 JSON**（UTF-8；下例为 `render` 的截取示意）：

```json
{
  "ok": true,
  "action": "render",
  "artifacts": [{"path": "C:/…/renders/v1_hero.png", "sha256": "…", "kind": "png", "bytes": 12345,
                 "width": 640, "height": 360, "mean_rgb": [0.2, 0.2, 0.21], "std_rgb": [0.18, 0.17, 0.2],
                 "nonblank": true, "name": "hero"}],
  "facts": {"file": "C:/…/demo.blend", "views": [{"name": "hero", "kind": "view", "camera": "cam_hero",
            "location": [4.1, -5.2, 2.6], "rotation_deg": [69.8, 0.0, 38.0], "lens": 50.0,
            "png": "C:/…/renders/v1_hero.png", "bytes": 12345, "render_sec": 1.2}]},
  "verify": null,
  "error": null
}
```

- 退出码：`ok=true` → 0；否则 1，原因在 `error`（例：`verify: 1 of 23 checks failed: objects.Orb.location`、`op[2] edit_mesh: …`、`file not found: …`、`output exists: … (pass overwrite:true to replace)`、`modify: 'out' must differ from 'src' (source files are never overwritten)`、`unknown argument 'sampls' for render (allowed: …)`）。
- `artifacts[]`：每个产物都有 `path`（绝对路径）、`sha256`、`kind`、`bytes`。`kind`：`blend`、`png`（附 `width/height/mode/mean_rgb/std_rgb/nonblank`）、`contact_sheet`（附 `cols/rows/panels`）、`log`、`json`、`glb/gltf/bin/obj/mtl/fbx`。
- `facts` 通用字段：`file`、`blender_version`、`scene`、`objects[]`、`materials[]`、`images[]`、`counts`、`bounds`、`scene_custom_props`、`wall_seconds`、`blender_meta`。**写盘动作（`new_scene`/`modify`/`import_model`/`ref_image`）的 `facts.file` 指向写出的 `out`**；只读动作与 `export` 指向打开的源 `.blend`（`modify` 另保留 `facts.source_file`）。
- `verify`：`{all_passed, passed, failed, total, tolerance, checks[{name, expected, actual, pass}], diff_vs_baseline?}`（仅 `verify` 动作返回）。
- **守卫**：变更一律写新文件 `out`；`out` 已存在须 `overwrite:true`；`out == src` 永远拒绝；`log`/`save_facts` 不得与任何输入或 `out` 同路径，`render` 时不得位于 `out_dir` 内；`export` 的 `.mtl`/`.bin` 旁路文件同样受覆盖保护；`--args` 里的 `NaN`/`Infinity`/`1e400` 在解析层拒绝；未知参数键、未知 `render`/`world` 设置键、未知 `expect` 键一律报错，不静默忽略。

## 动作表（8 个）

| 动作 | 用途 | 必填参数 | 主要可选参数 | 产物 |
| --- | --- | --- | --- | --- |
| `inspect` | 只读打开 .blend（`load_ui=False, use_scripts=False`）返回事实 | `src` | `save_facts` | 无（save_facts 时 `json`） |
| `new_scene` | 从零建场景并存成新 .blend | `out` | `scene_name`（默认 `Studio`）、`materials`、`objects`、`world`、`render`、`custom_props`、`overwrite` | `blend` |
| `modify` | 顺序执行 `ops` 并另存 `out`；任一 op 失败整体中止、不产生 `out` | `src`、`out`、`ops` | `overwrite` | `blend` |
| `render` | 无头渲染 PNG 到 `out_dir` | `src`、`out_dir` | `views` / `cameras` / `orbit`、`frame`、`frames`、`frame_range`、`prefix`、`lens`、`sensor_width`、`contact_sheet`、`sheet_name`、`sheet_cols`、`sheet_cell_height`、`engine`、`device`、`samples`、`denoise`、`adaptive_sampling`、`resolution`、`resolution_percentage`、`film_transparent`、`color_mode`、`view_transform`、`look`、`exposure`、`gamma`、`workbench`、`overwrite`、`log` | `png`、`contact_sheet`、`log` |
| `verify` | 重开 `src` 读回并核对 `expect`；可选 `baseline` diff | `src` | `expect`（对象）、`tol`（默认 1e-4，非负有限数）、`baseline`、`save_facts` | 无 |
| `export` | 导出 glb/gltf/obj(+mtl)/fbx 并自动回读 | `src`、`out`（扩展名与 `format` 一致） | `format`、`apply_modifiers`、`export_cameras`、`export_lights`、`reimport_check`（默认 true）、`overwrite` | `glb/gltf/bin/obj/mtl/fbx` |
| `import_model` | glb/gltf/obj/fbx 导入并存新 .blend | `model`、`out` | `scene_name`（默认 `Imported`）、`add_camera`、`lens`、`render`、`overwrite` | `blend` |
| `ref_image` | 参考图装进 .blend（存新文件） | `src`、`out`、`image` | `mode`（`empty` 默认 / `camera_background`）、`name`、`size`、`location`、`rotation`（度）、`rotation_mode`、`scale`、`look_at`、`collection`、`render`、`hide_viewport`、`pack`、`camera`、`alpha`、`depth`、`frame_method`、`overwrite` | `blend` |

各动作完整参数/字段以 `wb.py --list-actions` 与 `workbench.json` 的 `actions[].input` 为准。

### new_scene 的图元 spec（`modify` 的 `add_object` 同一套）

```json
{"name": "Monolith", "type": "cube", "size": [0.5, 0.5, 2.2], "location": [-1.2, -1.1, 1.6],
 "rotation": [0, 0, 45], "bevel": {"width": 0.06, "segments": 2}, "material": "Porcelain",
 "subdivide": {"cuts": 1}, "shade_smooth": null, "modifiers": [{"type": "BEVEL", "width": 0.02}],
 "collection": "Props", "hide_render": false, "custom_props": {"tag": "hero"}}
```

`type`：`cube`/`box`、`plane`/`grid`、`sphere`/`uv_sphere`、`ico_sphere`、`cylinder`、`cone`、`monkey`、`circle`、`light`（`light_type=POINT|SUN|SPOT|AREA` 及 `energy,color,size,shape,spot_size,…`）、`camera`（`lens=50,sensor_width=36,ortho_scale,camera_type,clip_start,clip_end`）、`empty`。`rotation` 单位为度；`look_at` 给世界点自动对准；`material` 可以是材质名或内联定义。

默认摄影棚 starter（不给 `objects` 时）：材质 `Slate`/`Concrete`/`Terracotta`/`Brass`/`Porcelain`；对象 `Stage`（12×12 平面）、`Plinth`（4×4×0.5 倒角台座）、`Crate`（1.7³ 倒角、绕 Z 转 18°）、`Orb`（uv 球 r=0.55）、`Pillar`（圆柱 r=0.28 h=1.5）；面光 `Key` 900W / `Fill` 260W / `Rim` 520W；相机 `Cam`（50mm，看向 (0,0,1.15)）；世界 `StudioWorld`；渲染 `CYCLES / CPU / 64 采样 / 960×540 / AgX / 降噪开`。`objects: []` 为空场景。

### modify 的 `ops`（每项 `{"op": "…", …}`）

- 变换：`move` `{target, delta|to}`、`rotate` `{target, delta|to}`（度）、`scale` `{target, factor|to}`、`set_transform` `{target, location?, rotation?, scale?, rotation_mode?}`、`look_at` `{target, point}`
- 对象：`rename` `{target, name}`、`delete` `{target}`（支持 glob/列表）、`duplicate` `{target, name, delta?, linked?, keep_collections?}`（`keep_collections:true` 副本保留原集合归属，默认放根集合）、`add_object` `{…图元 spec}`
- 动画：`keyframe` `{target, frame, location?, rotation?(度), scale?, interpolation?(CONSTANT|LINEAR|BEZIER)}`（至少给一个通道；按对象 `rotation_mode` 写入）
- 集合：`new_collection` `{name, parent?}`、`move_to_collection` `{target, collection, create?, keep_in_others?}`、`unlink_from_collection` `{target, collection}`（最后一个集合不可解绑）、`rename_collection` `{collection, new_name}`、`delete_collection` `{collection}`（仅空集合）。支持根集合名 `Scene Collection`
- 图像：`load_image` `{path, name?, colorspace?, pack?(默认 true)}`（`use_fake_user`，无使用者也随文件保存）、`pack_images` `{names?}`
- 修改器：`add_modifier` `{target, type, name?, params?}`（BOOLEAN 缺省 `material_mode=TRANSFER`）、`apply_modifier` `{target, name}`、`make_single_user` `{target}`
- 网格：`edit_mesh` `{target, action, …}`，`action` ∈ `bevel, subdivide, triangulate, inset, solidify, smooth, move_vertices, remove_doubles, poke, wireframe, flip_normals, recalc_normals`（共享网格需先 `make_single_user`）
- 材质：`new_material` `{name, …}`、`set_material_props` `{material, …}`、`assign_material` `{target, material, slot?, append?}`
- 相机/灯光：`set_camera` `{target, lens?, look_at?, …}`（并设为 `scene.camera`）、`set_light` `{target, light_type?, energy?, color?, size?, …}`
- 渲染/世界/属性：`set_render` `{engine?, device?, samples?, denoise?, resolution?, exposure?, …}`、`set_world` `{color?, strength?, name?}`、`set_custom_prop` `{target: "scene"|对象名, key, value}`

`facts.applied[i]` 记录每条 op 的 `target/before/after`；`op[i] <名字>: …` 是报错前缀。

## 怎么开一个新 .blend 再保存

没有 `.blend` 时，`new_scene` 是唯一入口——它在 Blender 内存里建好场景并保存到 `out`：

```bash
WB="C:/中枢核心/中央/能力库/workbenches/modeling/blender/wb.py"
# 1) 默认摄影棚 starter
python "$WB" new_scene --args '{"out": "D:/work/demo.blend"}'
# 1b) 空场景（objects/materials 给 []）；也可完全自定义 materials/objects/world/render：
python "$WB" new_scene --args '{"out": "D:/work/blank.blend", "objects": [], "materials": []}'
# 2) 以后每次修改都写新文件（out 必须与 src 不同；替换已存在的文件要 overwrite:true）：
python "$WB" modify --args '{"src": "D:/work/demo.blend", "out": "D:/work/demo_v2.blend", "ops": [{"op": "rotate", "target": "Crate", "delta": [0, 0, 27]}]}'
# 2b) 原样另存一份：ops 给 []
python "$WB" modify --args '{"src": "D:/work/demo.blend", "out": "D:/work/demo_copy.blend", "ops": []}'
# 3) 核对写出的文件
python "$WB" inspect --args '{"src": "D:/work/demo_v2.blend"}'
```

- 保存结果就是 `artifacts[0].path`（绝对路径）与 `sha256`；`facts.file` 指向写出的新文件。
- 工作台写出的 .blend 是标准 Blender 文件，可直接在 GUI 里打开；scene 自定义属性带 `wb_origin="central:workbench/modeling/blender"` 与 `wb_last_action`。
- 要换输出位置就在 `out` 里给新路径；父目录会自动创建。

## 常用示例（完整闭环）

```bash
WB="C:/中枢核心/中央/能力库/workbenches/modeling/blender/wb.py"

# 1) 新建并保存 .blend
python "$WB" new_scene --args '{"out": "D:/work/demo.blend"}'

# 2) 读回事实（save_facts 另存完整 facts JSON）
python "$WB" inspect --args '{"src": "D:/work/demo.blend", "save_facts": "D:/work/demo_facts.json"}'

# 3) 出图：预设视角 + 自动取景 + 联系表（小图用低采样更快）
python "$WB" render --args '{"src": "D:/work/demo.blend", "out_dir": "D:/work/renders", "prefix": "v1_", "views": ["hero", "front", "top", "iso"], "frame": {"objects": ["Plinth", "Crate", "Orb", "Pillar"], "margin": 1.15}, "resolution": [640, 360], "samples": 16, "contact_sheet": true, "sheet_name": "v1_contact.png"}'

# 4) 改：旋转、换材质、加对象、布尔开槽并应用、删除
python "$WB" modify --args '{"src": "D:/work/demo.blend", "out": "D:/work/demo_v2.blend", "ops": [
  {"op": "rotate", "target": "Crate", "delta": [0, 0, 27]},
  {"op": "set_material_props", "material": "Terracotta", "base_color": [0.10, 0.32, 0.62], "roughness": 0.22},
  {"op": "add_object", "name": "Slot", "type": "cube", "size": [0.5, 2.6, 0.5], "location": [0, 0, 2.2]},
  {"op": "add_modifier", "target": "Crate", "type": "BOOLEAN", "name": "Slot", "params": {"operation": "DIFFERENCE", "object": "Slot"}},
  {"op": "apply_modifier", "target": "Crate", "name": "Slot"},
  {"op": "delete", "target": "Slot"}
]}'

# 5) 重开核对（expect 子集匹配；baseline 做逐字段 diff）
python "$WB" verify --args '{"src": "D:/work/demo_v2.blend", "baseline": "D:/work/demo.blend", "expect": {"objects": {"Crate": {"rotation_deg": [0, 0, 45], "modifier_types": []}}, "materials": {"Terracotta": {"roughness": 0.22}}}}'

# 6) 导出 glb 并自动回读；再导入为可继续编辑的 .blend（自动相机+灯光）
python "$WB" export --args '{"src": "D:/work/demo_v2.blend", "out": "D:/work/demo_v2.glb", "format": "glb"}'
python "$WB" import_model --args '{"model": "D:/work/demo_v2.glb", "out": "D:/work/imported.blend", "add_camera": true}'

# 7) 已有相机 / orbit / 换引擎
python "$WB" render --args '{"src": "D:/work/imported.blend", "out_dir": "D:/work/imported_renders", "cameras": ["AutoCam"], "resolution": [640, 360], "samples": 8}'
python "$WB" render --args '{"src": "D:/work/demo_v2.blend", "out_dir": "D:/work/orbit", "orbit": {"count": 4, "elevation": 20, "start": -45}, "resolution": [480, 270], "samples": 8}'
python "$WB" render --args '{"src": "D:/work/demo.blend", "out_dir": "D:/work/wb_quick", "views": ["hero"], "engine": "BLENDER_WORKBENCH", "resolution": [480, 270]}'
```

## 关键参数细节

- **render 视图来源**（三选一）：`views: ["hero","front","right","back","left","top","iso","iso_front_right","iso_back_right","iso_back_left","iso_front_left"]`（预设方位角/仰角，度）；`cameras: ["Cam"]`（场景已有相机，含 QUATERNION/AXIS_ANGLE 旋转模式的相机）；`orbit: {count, elevation, start, name_prefix}`（默认 count 4、elevation 20、start -45、name_prefix "orbit"）。都不给：有 `scene.camera` 渲它，否则 orbit 4 张。生成视图用临时相机（不存盘），按 `frame` 指定对象的世界包围盒自动取景，`frame.margin` 须 > 0。
- **render 文件名**：`<out_dir>/<prefix><safe_name>.png`。`prefix` 与 `sheet_name` 只许纯文件名片段（禁 `/ \ <>:"|?*` 与控制字符），产物一定落在 `out_dir` 内；目标已存在且未 `overwrite:true` 时整体拒绝、一张不渲。`lens`/`sensor_width` 须为有限正数。视图记录 `facts.views[i]` 含 `name, kind, camera, location, rotation_deg, lens, azimuth, elevation, distance, target, png, render_sec, bytes, frame`。
- **render 多帧**：`frames: [1, 10]` 或 `frame_range: {start, end, step?}`（互斥；`step≥1`、`end≥start`、最多 500 帧）。每帧 `sc.frame_set(f)` 并重新取景，文件名 `<prefix><视图名>_f0001.png`，`views[].frame` 为实际帧号，`facts.animation = {frames, count}`。不给则只渲当前帧。
- **verify 的 `expect`**（必须是对象；未知期望键/字段直接报错）：

```json
{
  "objects_count": 11,
  "objects_by_type": {"MESH": 7, "LIGHT": 3, "CAMERA": 1},
  "object_names_present": ["Crate"], "object_names_exact": ["…"], "absent_objects": ["Slot"],
  "materials": {"Terracotta": {"base_color": [0.1, 0.32, 0.62, 1.0], "roughness": 0.22}},
  "objects": {"Crate": {"type": "MESH", "location": [0, 0, 1.35], "rotation_deg": [0, 0, 45], "scale": [1, 1, 1],
                         "materials": ["Terracotta"], "modifier_types": [], "mesh_max": [0.85, 0.85, 0.85]}},
  "images": {"iso.png": {"packed": true, "size": [160, 120]}},
  "camera": "Cam", "engine": "CYCLES", "resolution": [800, 450], "samples": 32,
  "scene_name": "Studio", "world_color": [0.035, 0.045, 0.06], "custom_props": {"revision": "v2"},
  "bounds": {"min": [-6, -6, 0], "max": [6, 6, 2.2]}
}
```

  `objects_count` 也可写 `{"min": 5, "max": 20, "eq": 11}`。数值按相对容差 `tol` 比较：`|actual − expected| ≤ tol·max(1, |expected|)`；`custom_props` 子集匹配，其余字段要求完全相等（含类型）。有失败 → `ok=false`、退出码 1、`error="verify: N of M checks failed: <名字…>"`。不给 `expect` 时只读回（`passed=0, all_passed=true`）。
- **export**：`format` 缺省由扩展名推断；obj 会带同名 `.mtl`、gltf（分离）带同名 `.bin`，这些也是产物并登记 artifact；glTF 会三角化网格且 AREA 光不受支持，要保留灯光类型/四边面用 `.blend` 或 fbx。`reimport_check` 默认 true，回读结果在 `facts.reimport`。
- **import_model**：`add_camera: true` 时按导入几何包围盒建 `AutoCam`（az −45°、el 20°、`lens` 默认 50，须为正数）+ `AutoKey`/`AutoFill` 面光，设为 `scene.camera`；`render` 可覆盖默认渲染设置。
- **ref_image**：`mode=empty` 建 IMAGE 空物体（默认打包进 .blend、不参与渲染）；`mode=camera_background` 设为相机背景图（缺省相机 `scene.camera`；`alpha` 0..1、`depth=FRONT|BACK`、`frame_method=STRETCH|FIT|CROP`，默认 FIT）。

## 限制与注意

- 不做骨骼姿态/蒙皮权重/骨架动画（ARMATURE 仅读回骨骼名）。`keyframe` 只支持对象 `location`/`rotation`/`scale` 通道；多帧渲染逐帧重新取景输出 PNG 序列，不编码视频。
- 不编辑着色器节点图（材质只读写 Principled BSDF 常用输入）；`load_image`/`pack_images` 可读入并打包图像，但不自动接线到材质节点。
- `modify` 的集合操作限于新建（可给 `parent`）/改名/删空集合/移动/解绑，不改已有集合的嵌套层级；`duplicate` 默认副本放在场景根集合（`keep_collections:true` 保留原集合归属）。
- 同一时间只跑一个 Blender 进程——**不要并发调用** `wb.py`；`render`/`export`/`import_model` 是同步阻塞调用（小图 1–5 秒，大图更久），给够工具超时（`--timeout` 默认 900 秒）。
- 全程无头 `-b --factory-startup -Y`：不加载用户插件/偏好、不联网、不读凭据；`device:"GPU"` 时依次试 OPTIX/CUDA，无可用设备自动回退 CPU 并在 `facts.warnings` 记录。
- 关于 Blender MCP：活场景（已在 GUI 打开）的实时编辑由 mcp-server 组另行安装的 blender-mcp Blender 插件提供；本技能不安装、不调用、不依赖它。

## 自测与证据（可选）

- `python -B "C:/中枢核心/中央/能力库/workbenches/modeling/blender/test_wb.py" -v`（42 项，约 2 分半钟）
- 证据目录 `C:/中枢核心/中央/档案馆/evidence/blender-wb/`：`manifest.json`（31 步 / 100 检查 / 0 失败）、`steps/*.json`、`blends/`、`renders/`、`exports/`、`logs/`、`reuse/`（跨任务复用证据，`reused`）、`sha256sums.txt`

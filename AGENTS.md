# AGENTS.md — onboarding for AI coding agents

Deployment repo for SurveyLabs' aerial cetacean detector as a **ROS 2 Humble**
package (AEROSUB project). Human overview: `README.md`.

## Design invariant: self-contained
This package **vendors** its inference core at
`src/cetacean_detector/cetacean_detector/adaptive_sahi.py`. It is a copy of the
research repo's `cetacean/inference/adaptive_sahi.py`. The nodes import it as
`from cetacean_detector.adaptive_sahi import ...`. Do NOT reintroduce a
dependency on an external `cetacean` package or a `CETACEAN_ROOT` env var — that
was deliberately removed so the package builds and runs standalone.

If the inference core changes upstream, re-vendor by copying that one file over
`adaptive_sahi.py` (public API used here: `SliceDecision`, `choose_slice_size`,
`run_adaptive`, `blind_sweep_pick`, `_build_sahi_model`, `draw`,
`read_exif_geometry`).

## Build / run
```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select cetacean_detector      # ament_python
source install/setup.bash
ros2 launch cetacean_detector cetacean_detector.launch.py \
    params:=src/cetacean_detector/config/params_adaptive.yaml
```
- Python deps (Ultralytics, SAHI, OpenCV, NumPy, torch) must be in the Python
  environment ROS uses: `pip install -r requirements.txt`.
- ROS deps: `ros-humble-vision-msgs` (+ sensor_msgs/std_msgs/geometry_msgs).

## Node contract
- Entry points: `detector_node`, `source_publisher` (see `setup.py`).
- Params: `inference_mode ∈ {fixed, adaptive, adaptive_range}`, `model_path`
  (required), `image_topic`, `altitude_topic`, `gsd_topic`, `device`, `conf`,
  `iou`, `imgsz` (keep 1024), `overlap`, `target_px`, `skip_px`, `min_slice`,
  `target_len_m`. Full examples in `config/params_*.yaml`.
- Pubs: `~/detections` (vision_msgs/Detection2DArray), `~/count` (std_msgs/Int32),
  `~/annotated` (sensor_msgs/Image). Subs: image + optional Float32 altitude/gsd.
- `img_bridge.py` converts numpy<->Image directly (no `cv_bridge` dependency —
  keep it that way; cv_bridge caused ABI issues).

## The model
`models/E0_s.pt` = YOLO11s, the selected detector ("M2" in the paper). Params
reference it as `models/E0_s.pt` (relative to the repo root you launch from);
use an absolute path or `-p model_path:=...` otherwise. For Jetson, export
TensorRT (`yolo export model=models/E0_s.pt format=engine`) and point
`model_path` at the `.engine`.

## Gotchas
- Keep `imgsz: 1024` (matches training); adaptivity is only in the crop size.
- `set +H` before shell commands containing `!`.
- The package was validated e2e offline: `colcon build` OK; fixed-mode smoke test
  logged `[1] fixed/sahi slice=640 tiles=1 dets=1`. Decision logic on the APEM
  geometry (GSD 0.0241): adaptive→slice ~2834, range→934, fixed→1024.

## Remaining work
- Jetson Orin + TensorRT export and on-airframe integration.
- Optional: BoT-SORT tracking across video frames (config hooks exist).

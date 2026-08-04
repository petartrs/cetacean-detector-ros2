# cetacean-detector-ros2

Self-contained **ROS 2 Humble** package that runs SurveyLabs' aerial cetacean
detector on live or replayed imagery, for the HORIZON Europe project **AEROSUB**
(Grant Agreement 101189723).

This repo is the **deployment artifact**. It vendors the exact inference core
that was validated offline (`cetacean_detector/adaptive_sahi.py`), so it needs
nothing from the research repo. For training, evaluation and the paper, see the
companion [**cetacean-dev**](https://github.com/petartrs/cetacean-dev) repository.

---

## What the node does

One node (`detector_node`) subscribes to an image stream and publishes
detections. It runs the detector under one of three inference strategies,
selected by the `inference_mode` parameter:

| mode | crop sizing | when to use |
|---|---|---|
| `fixed` | one fixed SAHI tile size, geometry ignored | no telemetry; simplest |
| `adaptive` | tile size computed from GSD so a target body length lands at the trained object scale; SAHI skipped when the animal is already large | **recommended** — needs altitude or GSD |
| `adaptive_range` | tile sized so the *largest* expected animal still fits one tile | mixed large/small animals in frame |

Geometry (altitude / GSD) comes from telemetry topics if present, else from
parameters, else a one-off blind sweep.

### Topics
```
sub  <image_topic>      sensor_msgs/Image     (default /camera/image_raw)
sub  <altitude_topic>   std_msgs/Float32      relative altitude [m]  (default /rel_alt)
sub  <gsd_topic>        std_msgs/Float32      ground-sample distance [m/px]  (optional)
pub  ~/detections       vision_msgs/Detection2DArray
pub  ~/count            std_msgs/Int32
pub  ~/annotated        sensor_msgs/Image     (optional overlay)
```

---

## Layout
```
src/cetacean_detector/
  cetacean_detector/
    detector_node.py          # the ROS node
    source_publisher_node.py  # replays a folder/image/video as an Image stream (for demos)
    img_bridge.py             # numpy <-> sensor_msgs/Image (no cv_bridge dependency)
    adaptive_sahi.py          # VENDORED inference core (identical to the offline code)
  launch/{cetacean_detector,demo_source}.launch.py
  config/params_{fixed,adaptive,range}.yaml
  package.xml  setup.py  setup.cfg
models/E0_s.pt                # the deployed model (YOLO11s, "M2" in the paper)
requirements.txt              # Python deps for the inference core (installed in your ROS Python env)
```

---

## Prerequisites
- ROS 2 **Humble** (`/opt/ros/humble`).
- Python deps for the detector, installed into the Python environment ROS uses:
  ```bash
  pip install -r requirements.txt
  ```
  (Ultralytics YOLO, SAHI, OpenCV, NumPy, PyTorch. A CUDA GPU is recommended;
  set `device: cpu` in the params for CPU-only.)
- ROS message deps: `sensor_msgs`, `std_msgs`, `vision_msgs`, `geometry_msgs`
  (`sudo apt install ros-humble-vision-msgs`).

---

## Build
```bash
source /opt/ros/humble/setup.bash
cd <this-repo>
colcon build --packages-select cetacean_detector
source install/setup.bash
```

## Run

The params files point at `models/E0_s.pt` **relative to the repo root**, so
launch from the repo root, or pass an absolute path.

```bash
# 1) Against a live camera (or any sensor_msgs/Image publisher):
ros2 launch cetacean_detector cetacean_detector.launch.py \
    params:=src/cetacean_detector/config/params_adaptive.yaml

# 2) End-to-end demo replaying a folder of survey frames (reads altitude from EXIF):
ros2 launch cetacean_detector demo_source.launch.py \
    params:=src/cetacean_detector/config/params_adaptive.yaml \
    input:=/path/to/frames rate:=1.0

# Override the model path if you launch from elsewhere:
ros2 run cetacean_detector detector_node \
    --ros-args --params-file src/cetacean_detector/config/params_adaptive.yaml \
    -p model_path:=/abs/path/models/E0_s.pt
```

Inspect outputs:
```bash
ros2 topic echo /cetacean_detector/count
ros2 topic echo /cetacean_detector/detections
ros2 run rqt_image_view rqt_image_view /cetacean_detector/annotated
```

---

## The model
`models/E0_s.pt` is the selected detector (YOLO11s; called **M2** in the paper).
On the real 151-megapixel APEM anchor frame, `adaptive` mode recovers 3/3
dolphins with 0 false positives at ~35 tiles, where plain inference finds
nothing. See `models/README.md`.

## Deployment notes (Jetson)
Target hardware is NVIDIA Jetson Orin class. For on-board use, export the model
to TensorRT (`yolo export model=models/E0_s.pt format=engine`) and set
`model_path` to the resulting `.engine`. Keep `imgsz: 1024` to match training.

See `AGENTS.md` for machine-facing onboarding.

---

## License

MIT — see [`LICENSE`](LICENSE). © 2026 SurveyLabs Ltd. (AEROSUB, HORIZON Europe
GA 101189723).

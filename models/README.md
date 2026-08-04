# Deployed model weight

`E0_s.pt` — Ultralytics **YOLO11s**, single class `0 = cetacean`, trained at
1024 px (seed 1337). This is the model selected for deployment; it is called
**M2** in the paper and `E0_s` in the research repo's model registry.

## Why this model
It won the low-GSD screening study (larger backbone helps most where the target
is a few faint pixels):
- **0.535 recall @ 1 FPPI**, **0.611 @ 2 FPPI** on the out-of-domain HiDef survey.
- With scale-adaptive SAHI on the real 151-megapixel APEM frame: **3/3 dolphins,
  0 false positives, ~35 tiles** (plain inference finds none).

## Use
The params files reference this file as `models/E0_s.pt` (relative to the repo
root you launch from). For on-board Jetson deployment, export TensorRT and point
`model_path` at the engine:

```bash
yolo export model=models/E0_s.pt format=engine   # -> models/E0_s.engine
```

Keep `imgsz: 1024` to match training.

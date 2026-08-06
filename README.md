# Posing Coach

Software that looks at a person in an image and helps them improve a pose. The
long arc is **capture → pose estimation → scoring against a reference →
actionable coaching feedback**.

The immediate use case is bodybuilding-style posing practice: score two attempts
at the same labeled pose against each other and get concrete cues on what to
adjust.

> This repository plays a second, deliberate role: it is the first
> hand-instantiation of the [`agentic-coding-template`](CLAUDE.md) engineering
> harness onto a Python project. Every milestone builds the product *and*
> stress-tests the ported harness. See [`PLAN.md`](PLAN.md) for the engineering
> plan and [`docs/handpass-ledger.md`](docs/handpass-ledger.md) for portability
> observations.

## Pipeline

The tool is a set of small, composable modules. Each layers on the one before it
and can be run directly from the command line.

| Module | Role | Output |
| --- | --- | --- |
| `pose_estimation.py` | Image → 33 pose landmarks | Keypoint JSON |
| `pose_comparison.py` | Similarity of two poses | A single normalized distance |
| `pose_feedback.py` | Where the biggest differences are | Top-K directional cues |
| `pose_angles.py` | How to bend each joint | Interior joint-angle open/close cues |

Pose estimation uses [MediaPipe](https://developers.google.com/mediapipe)'s
`pose_landmarker_lite` model (bundled under `models/`). Comparison normalizes
each pose by centering on the hips and scaling by torso length, so scores are
robust to where the subject stands in frame and how large they appear.

Input images are decoded through a boundary that supports HEIC (iPhone) and
JPEG/PNG and honors EXIF orientation, so photos landmark right-side-up.

## Requirements

- Python >= 3.12
- Dependencies pinned in [`requirements.txt`](requirements.txt) (MediaPipe,
  OpenCV, Pillow + `pillow-heif`, NumPy, matplotlib)

```bash
python -m venv .venv
source .venv/Scripts/activate    # Windows Git Bash; use .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
```

## Usage

Estimate landmarks from a single image:

```bash
python pose_estimation.py --image path/to/pose.jpeg --output landmarks.json
```

Score how close two attempts at the same pose are (lower is closer):

```bash
python pose_comparison.py --image-a attempt.jpeg --image-b reference.jpeg
```

Get directional cues for the landmarks that diverge most:

```bash
python pose_feedback.py --image-a attempt.jpeg --image-b reference.jpeg
# LEFT_WRIST: move up and left (off by 0.42)
```

Get interior joint-angle coaching (which joints to open or close):

```bash
python pose_angles.py --image-a attempt.jpeg --image-b reference.jpeg
# LEFT_ELBOW: 148.2 deg (reference 165.0 deg, open by 16.8)
```

The "reference" is the athlete's own stronger attempt at the same pose — there is
no ideal-pose library. Pose identity (which pose an image is) is always supplied
by the user, never inferred, and submissions may contain any subset of poses;
each pose is handled independently. See **Standing Constraints** in
[`PLAN.md`](PLAN.md).

## Development

The lint + test gate runs `ruff check` and `pytest`:

```bash
python scripts/gate.py
```

Contribution workflow, review discipline, and roles are defined in
[`CLAUDE.md`](CLAUDE.md). In short: `main` is protected; every change — including
docs — reaches it through a pull request.

> Personal capture media never enters git history. Session photos and video live
> outside the repo; test fixtures are neutral and non-personal.

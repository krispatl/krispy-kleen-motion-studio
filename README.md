**English** · [Català](README.ca.md)

[![Laboratori Constel·lació (Constellation Labs) · Espronceda Institute of Art & Culture · Generalitat de Catalunya, Departament de Cultura](docs/media/institutions.png)](https://www.espronceda.net/constellation-lab/)

<div align="center">

![Krispy Kleen Motion Studio — Constellation Labs at Espronceda](docs/assets/studio-header.svg)

**Turn a recorded performance into animation.**

Local motion capture for artists, performers and immersive worlds.

![Python 3.11](https://img.shields.io/badge/Python-3.11-c8cba7?style=flat-square&labelColor=202620)
![Local processing](https://img.shields.io/badge/Processing-local-b3c197?style=flat-square&labelColor=202620)
![Unity integration](https://img.shields.io/badge/Unity-Humanoid_%2B_blendshapes-dad1aa?style=flat-square&labelColor=202620)
![Studio license MIT](https://img.shields.io/badge/Studio_license-MIT-c8cba7?style=flat-square&labelColor=202620)

[Start capturing](#start-capturing) · [Meet the studio](#meet-the-studio) · [Take it to Unity](#take-it-to-unity) · [Research & deliverables](docs/RESEARCH_AND_DEVELOPMENT.md) · [Credits](#credits)

</div>

---

## From movement to a world

A gesture, a verse, a rehearsal, a character coming to life. **Krispy Kleen Motion Studio** turns webcam recordings and uploaded video into editable skeletal animation and facial expression tracks, with a local browser interface for reviewing and exporting each take.

A project of **Constellation Labs at [Espronceda](https://www.espronceda.net/)**, created by **Kris Pilcher**. Built for creative practice across performance, mixed reality and interactive worlds, with **Jeru / Lord Lyrical** as its first character integration.

![The same Jeru performance on a 61-joint skeleton from three angles](docs/media/jeru-motion.gif)

**Jeru in motion** · Four seconds from the full-body take. Follow the wrists in profile to see how far the hands reach toward the viewer.

## Experimental R&D at Constellation Labs

This studio grew from an applied research question: **how can recorded human performance become reusable material for artist-led immersive worlds?** Development connected model integration, temporal processing, operator experience and character retargeting, then tested the pipeline against actual recording failures and an authored Unity performance.

The work contributes reusable creative infrastructure and documented engineering findings. It does not introduce a new foundation model or claim benchmarked motion-capture accuracy. Our [research and development report](docs/RESEARCH_AND_DEVELOPMENT.md) documents the process, deliverables, verification, limitations and a narrative suitable for adaptation in grant reporting.

**Research outputs:** local capture prototype · interoperable animation pipeline · Unity integration · reliability fixes and tests · documented Jeru case study · reusable source and setup tools.

## Meet the studio

| Capture | Shape | Carry forward |
| :--- | :--- | :--- |
| Upload a video or record a webcam take | Trim the performance and choose a sample rate | Export **BVH**, **glTF**, or **Unity JSON** |
| Estimate body motion with **SAM 3D Body** on NVIDIA CUDA | Smooth motion, mirror a take, or blend a loop tail | Bake a **Humanoid `.anim`** in Unity |
| Use **MediaPipe** for CPU body and hand tracking | Orbit the skeleton and scrub the timeline | Map expression tracks to compatible **blendshapes** |
| Capture facial expressions independently | Review tracking availability and saved takes | Keep the source, raw estimates and logs locally |

**One performer. Your workstation. Your recordings.** Capture inference runs locally. Webcam recording requests video only; it does not request the microphone. Processing normalizes video to a silent working copy while retaining the original upload.

> **Capture honestly.** These are monocular estimates, not optical ground truth. Fingers and faces need visible detail. A small or obscured face can produce no facial track; body capture succeeding does not establish facial capture quality.

## Start capturing

### Windows · source installation

Install **Python 3.11**, clone this repository, then run in PowerShell:

```powershell
git clone https://github.com/krispatl/krispy-kleen-motion-studio.git
cd krispy-kleen-motion-studio
./Setup-Windows.ps1
./Start-KrispyKleen.cmd
```

Setup installs the CPU dependencies and downloads the face model. The studio opens at **[127.0.0.1:8840](http://127.0.0.1:8840/)**. Allow camera access when recording a webcam take.

### macOS / Linux · source installation

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/download_face.py
python launch.py
```

Use the CPU engine on systems without a supported NVIDIA CUDA runtime. The packaged Windows workflow has received the most testing; macOS/Linux are source workflows, not verified desktop releases.

### Your first take

1. **Bring in a performance.** Upload a video, or choose **Webcam → Enable camera → Record → Stop recording**.
2. **Choose what to capture.** Enable body, fingers and/or facial expressions. Choose MediaPipe CPU or configure SAM CUDA.
3. **Frame the time.** Set start/end, sample rate and smoothing. End `0` means the full clip. Defaults are 24 fps, 80 ms smoothing and in-place motion.
4. **Extract and review.** Wait for extraction, then play or scrub the skeleton and inspect tracking availability.
5. **Export.** Download an animation format or the complete take bundle.

For a close-up facial take, turn **body capture off** and keep **facial expressions on**. Record a well-lit, unobstructed face large in the frame. Facial extraction uses the local face model and does not require SAM or a GPU.

<details>
<summary><strong>Recording for a better result</strong></summary>

Keep the camera fixed, the performer well lit, and the full body—including feet—visible for body work. Avoid fast shutter blur and crossing limbs where practical. Hands and expressions benefit from closer framing, so a separate close-up face take can be more useful than trying to capture every detail in a distant full-body shot.

Increasing the output sample rate cannot recover movement absent from the source recording. Review estimated hand poses and foot contact before production use.

Webcam capture records a source video first. Extraction is **offline**, not a live real-time SAM stream. Facial capture estimates visible expression; it does not derive phoneme lip sync from audio. Separate facial takes currently require manual timing alignment in Unity or a DCC.

</details>

## Add the SAM GPU engine

The studio integrates [Meta's SAM 3D Body](https://github.com/facebookresearch/sam-3d-body), using one performer bounding box per frame. Model weights are **not included**.

1. Request access to the [SAM 3D Body ViT-H weights](https://huggingface.co/facebook/sam-3d-body-vith) and accept the upstream terms.
2. Run the GPU setup script with an appropriate runtime location:

```powershell
./Setup-GPU.ps1 -RuntimeDirectory 'D:/KrispyKleenRuntime/gpu'
```

3. Authenticate to Hugging Face when prompted. Keep access tokens out of code and chat.
4. Open **Engine setup** in the studio to review paths, then select **SAM 3D Body · CUDA**.

`model_config.yaml` must sit beside `model.ckpt`; the MHR model is also required. GPU inference runs in a separate Python environment to isolate CUDA dependencies from the desktop app. The engine reports failures explicitly and does not silently substitute CPU output.

<details>
<summary><strong>Hardware and environment notes</strong></summary>

SAM inference was exercised on an **NVIDIA RTX 5060 with 8 GB VRAM**, using the existing CUDA-enabled PyTorch development runtime described in [VALIDATION.md](VALIDATION.md). The clean installer specifies Python 3.11 and PyTorch 2.7.1 / CUDA 12.8; a complete fresh-machine GPU install was not verified in the original validation session.

The vendored SAM source is pinned to commit `b5c765a0d89d789985e186d396315e7590887b94`. Upstream SAM uses image-based recovery; this studio supplies video sampling, cleanup, take management and animation export. It does not include extra person segmentation, automatic camera calibration, or multi-person identity tracking.

</details>

## Take it to Unity

Copy the `integrations` folder into your Unity project's `Assets` directory. The runtime player and editor baker support **Humanoid bones**, **fingers** and compatible **facial blendshapes**.

1. Download **Unity JSON** (`motion.json`) from a completed take and import it into Unity as a `TextAsset`.
2. Use a character with a valid **Humanoid Avatar**, initially in its neutral T-pose.
3. Choose **Krispy Kleen → Motion Studio → Bake Animation**.
4. Assign the character's Animator and the motion JSON, then save the `.anim` clip.
5. Use the clip in an Animator controller or Timeline, or use `JeruMotionPlayer` for runtime playback.

Face channels map to matching blendshape names, including a mesh-name prefix followed by a period. Custom mappings and gains are supported. Face-only takes leave body bones untouched. Facial animation curves retain the target mesh hierarchy; Humanoid muscle curves can retarget to other compatible avatars.

Disable competing animation or facial drivers on the preview character while evaluating a capture. Jeru integrations may already have procedural performance, SALSA or other facial systems controlling the same properties.

> **Jeru production history:** the recovered body take was subsequently integrated into a separate Unity production project, including full-body playback outside the dragon fight. That project's character assets, scene choreography and headset APKs are not part of this studio repository. The studio's facial tracker exists, but facial capture on that recovered distant-body recording found no face; its facial recovery work remains unfinished.

### Choose your export

| Format | Best for | Contains |
| :--- | :--- | :--- |
| **Unity JSON** | Retargeting, runtime playback, baking | Body, fingers, facial scores and tracking flags |
| **BVH** | Motion transfer through Blender / DCC tools | Skeletal animation in metres |
| **glTF** | Inspecting animated skeletons | Joint hierarchy and embedded animation; no skinned character mesh |
| **Face JSON** | Separate expression workflows | Expression scores and per-frame face availability |
| **Take bundle** | Archiving an extraction result | Exported animation, raw estimates and take metadata |

There is no native FBX exporter. Import skeletal animation into a DCC, retarget, and export FBX there if needed.

## Inside the pipeline

```mermaid
flowchart LR
    A[Video upload / webcam recording] --> B[Local video normalization]
    B --> C[SAM CUDA / MediaPipe CPU]
    B --> D[Face Landmarker]
    C --> E[Cleanup and fixed skeleton]
    D --> F[Expression tracks and availability]
    E --> G[Review / BVH / glTF / Unity JSON]
    F --> G
    G --> H[Unity retargeting and animation baking]
```

<details>
<summary><strong>Repository map</strong></summary>

```text
app/                 Local API, capture engines and animation pipeline
  static/            Browser interface and skeleton viewer
integrations/        Unity runtime player and editor baker
scripts/             Model download and distribution helpers
tests/               Motion, export, API and regression checks
vendor/sam-3d-body/   Pinned upstream SAM inference source
docs/assets/         README artwork
Setup-Windows.ps1    CPU environment setup
Setup-GPU.ps1        Separate CUDA runtime setup
launch.py            Local studio entry point
```

</details>

## Development & packaging

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

The source test suite includes export integrity, facial track processing, finger ordering, local-access validation, low-frame-rate video sampling and Windows progress-file locking regressions. Historical model and Unity checks are documented in [VALIDATION.md](VALIDATION.md); CI does not download gated weights or run GPU / Unity integration checks.

To package the Windows app from a configured environment:

```powershell
python scripts/download_face.py
python -m pip install pyinstaller==6.13.0 backports.tarfile==1.2.0
python -m PyInstaller --distpath dist KrispyKleenMotionStudio.spec
python scripts/package.py
```

The helper places setup files, vendored inference source and Unity scripts beside the executable and creates distribution ZIPs under `dist`. Build into a fresh output directory rather than an installed studio containing valuable takes.

## Practical boundaries

- **One performer**, with a fixed normalized crop; no identity switching or multi-person tracking.
- **61 skeletal joints:** 21 body joints and 40 hand joints, including terminal fingertip nodes.
- **Up to 52 facial scores**, with availability flags. Long facial gaps return to neutral; missing facial detection is reported.
- **Estimated monocular motion.** Axial twist, depth, camera motion, occlusions and contact remain limitations. There is no solved foot-lock or ground-contact system.
- **In-place by default.** Estimated free-root travel is approximate; it is not measured world-space navigation.
- **Local workstation scope.** Loopback binding and origin/host checks; not a hosted multi-user service.
- **Bounded takes:** 2 GB upload, 10 minutes and 18,000 output samples. Supported video extensions: MP4, MOV, WebM, MKV, AVI and M4V.

Takes and diagnostics live in `data/takes/`; set `JERU_DATA` to choose another data directory. Model downloads, local environments, recordings, machine-specific paths and credentials are excluded from Git.

---

## Credits

**A project of Constellation Labs at Espronceda**  
**Created by Kris Pilcher**

Original studio code: [MIT](LICENSE). Vendored SAM code and weights have separate [SAM terms](SAM-LICENSE.txt). Google MediaPipe and all other dependencies retain their respective licenses. See [ATTRIBUTION.md](ATTRIBUTION.md) for provenance.

<div align="center">

<sub>Performance as material. Animation as a possibility.</sub>

</div>

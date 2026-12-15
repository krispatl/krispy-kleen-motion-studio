# Attribution & provenance

**Krispy Kleen Motion Studio** is a project of **Constellation Labs at Espronceda**, created by **Kris Pilcher**.

The original studio application, user interface, capture orchestration, animation processing, exporters and Unity integration are provided under the [MIT license](LICENSE).

## SAM 3D Body

SAM 3D Body is developed by Meta / Facebook Research. Vendored code in `vendor/sam-3d-body` is derived from upstream commit `b5c765a0d89d789985e186d396315e7590887b94`. It is governed by [SAM-LICENSE.txt](SAM-LICENSE.txt), not the studio's MIT license. Original upstream notices are retained.

- Upstream: https://github.com/facebookresearch/sam-3d-body
- ViT-H model: https://huggingface.co/facebook/sam-3d-body-vith
- Recorded weight revision: `f7f4ba4f67739e297f291639afb7c59041745367`

SAM weights are excluded. Obtain your own approved access and follow the upstream model terms.

## Face tracking & dependencies

Facial expression estimation uses Google MediaPipe Face Landmarker, float16 version 1. Its model is downloaded separately by `scripts/download_face.py`; no model is committed here. MediaPipe, PyTorch, OpenCV, FFmpeg and other dependencies retain their respective licenses.

## Verification sample

`Jeru-VerificationSample.anim` is a Unity integration QA sample built from independently captured public still-image body and face fixtures. It is not a recorded dynamic performance. No personal capture videos, character assets, Unity production project, headset builds, or model weights are included in this repository.

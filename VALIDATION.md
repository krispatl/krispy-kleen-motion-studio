# Validation — 12 October 2026

**Reading this record:** the fixture results below describe the initial October validation, with maintenance updates noted separately. Subsequent real-performance processing, full-body Jeru integration and PICO installation are summarized in the [research and development report](docs/RESEARCH_AND_DEVELOPMENT.md). Fourteen source tests passed again on the December 2026 publication copy. No new GPU benchmark or wearer assessment was performed for publication. The initial fixture's successful facial tracking does not imply facial detection in the later full-body recording, which had zero face coverage.

16 October maintenance: fourteen automated tests passed, including locked Windows progress-file replacement and failed progress-write regression checks. SAM progress reporting is advisory: a transient file access error skips that update and retries on the next frame instead of terminating inference. The installed external worker and both download archives include the fix.

- Twelve automated tests passed: fixed bone lengths, arm/finger rotation preservation, BVH reconstruction, glTF buffers/channels, quaternion normalization, loop seam, missing-frame handling, facial mirroring/loss flags, MHR finger ordering, HTTP validation, local-origin protections and low-frame-rate video sampling through the final display interval.
- Source capture: SAM ViT-H ran on the NVIDIA RTX 5060 (8 GB) and exported four finite frames with 61 skeletal joints, including all ten fingers. Original SAM hand/body parameters were retained.
- Facial capture: MediaPipe Face Landmarker returned 52 scored channels. Face-only video exported ten frames with 100% face presence on a public portrait fixture, without driving body animation.
- Unity 6000.3.9f1: a temporary project imported the existing Jeru FBX and valid Humanoid Avatar. Retargeting produced finite Humanoid muscles. Baking created a Humanoid .anim with finger muscle curves and 153 mapped facial curves across Jeru's three compatible meshes. The production project was not modified.
- Jeru-VerificationSample.anim is that Unity bake, using independently captured public still-image body/face fixtures combined solely for integration QA. It is not a dynamic performance.
- Standalone Windows executable: CPU capture, SAM GPU inference and animation exports were verified. The extended packaged build is checked again before delivery.
- Webcam-style VP9 WebM without duration metadata normalized and exported successfully. Physical webcam permissions/recording need to be exercised by the operator.
- UI reviewed at mobile and 1440 px desktop breakpoints.

These fixtures verify real model execution, retargeting and export integrity. Dynamic tracking and artistic motion quality still need a recorded performance. Hands and face need sufficient size and light. Face/CPU hand loss is reported; SAM hand flags are estimated presence, not detector confidence.

The tested GPU environment reuses the existing CUDA-enabled PyTorch 2.11 development build through separate SAM dependencies; the original installation was not modified. Weights are on D:. The runtime copy to D: was stopped because it stalled; the tested runtime remains in the workspace on C:. The clean-machine installer specifies Python 3.11 + PyTorch 2.7.1 CUDA 12.8; that complete fresh installation was not verified in this session.

SAM source: b5c765a0d89d789985e186d396315e7590887b94. ViT-H model: f7f4ba4f67739e297f291639afb7c59041745367. Face model: Google's MediaPipe Face Landmarker float16, version 1. No Hugging Face token is included in source, settings or archives.

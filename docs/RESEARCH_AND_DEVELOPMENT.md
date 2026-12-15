# Performance capture as experimental creative infrastructure

**Constellation Labs at Espronceda · Krispy Kleen Motion Studio**  
**Creator and project lead:** Kris Pilcher  
**Report prepared:** 15 December 2026  
**Scope:** documented October 2026 development and integration, with December 2026 source publication and verification.

## Project summary

Krispy Kleen Motion Studio was developed within the experimental research and development context of Constellation Labs at Espronceda. The project investigated how ordinary recorded performance could become reusable animation material for artist-led immersive experiences, using a local video-to-animation workflow and an accessible operator interface.

The resulting prototype combines pretrained body, hand and facial estimation tools with original capture orchestration, temporal processing, animation export, a browser-based review interface and Unity integration. Jeru / Lord Lyrical provided the practical character and mixed-reality application context in which the workflow was tested.

The contribution is an **applied creative-technology pipeline and its experimental validation**, rather than a newly trained foundation model or a claim of novel pose-estimation research. The work translates existing research software into an artist-operated production prototype, while documenting the remaining technical and artistic uncertainties.

## Research questions

1. Can webcam or uploaded video provide useful animation material for an immersive character without a dedicated motion-capture installation?
2. Can GPU body estimation, CPU hand/body estimation and independent facial expression estimation operate within a coherent local workflow?
3. What processing and retargeting are required to transfer estimated movement to an existing Unity Humanoid character?
4. Can a recorded performance be integrated into an authored show without disrupting soundtrack timing, stage navigation or protected choreography?
5. Which failures appear when research models are used with actual recordings and Windows desktop packaging, beyond controlled fixtures?

These questions guided exploratory implementation and case-study testing. They were not evaluated through a controlled comparative study or representative participant trial.

## Method and development process

### 1 · Define the artistic use case

The starting requirement was to convert recorded performance into animation for Jeru, while allowing both uploaded video and webcam input. The workflow needed to be usable as a packaged studio, with take management, preview, export and recovery from failures. Body, finger and facial channels were treated as related but independently observable outputs.

This connected an immediate artistic production need to a broader infrastructure objective: a reusable local tool for subsequent performance and immersive-media experiments.

### 2 · Adapt existing model research

SAM 3D Body was integrated for NVIDIA CUDA inference, with its source pinned to commit `b5c765a0d89d789985e186d396315e7590887b94`. MediaPipe supplied a CPU body/hand route and a separate Face Landmarker route. SAM was run in a separate Python process to isolate GPU dependencies from the desktop application.

Model access, licensing and workstation configuration were handled separately from the distributable studio. Gated SAM weights and authentication credentials were excluded from the repository. The tested local GPU was an RTX 5060 with 8 GB VRAM. A working existing CUDA runtime was reused after a fresh installation encountered storage constraints; moving the runtime to another drive stalled. Weights were stored separately. These outcomes informed the decision to keep runtime and model paths configurable.

### 3 · Build the complete operator workflow

Original application work connected video upload and webcam recording to local normalization, single-performer cropping, frame sampling, model execution, progress reporting, cancellation and persistent takes. The interface added a 3D skeleton viewer, timeline scrubbing, tracking availability indicators and export controls.

The capture pipeline constructs a fixed-length skeleton, fills bounded short gaps, smooths estimates and produces BVH, glTF and Unity JSON. The skeleton has 61 nodes: 21 body joints and 40 hand joints, including terminal fingertip nodes. Facial outputs contain up to 52 scored channels with per-frame availability flags. These counts describe the representation, not an accuracy guarantee.

### 4 · Validate components with controlled fixtures

Automated checks addressed skeleton and export integrity, facial track handling, finger ordering, local-access protections and regressions. Small image/video fixtures exercised actual model execution. An early SAM test produced four finite 61-joint frames; a face-only fixture produced ten frames with face detection on every fixture frame.

Unity integration testing used the existing Jeru Humanoid rig in a temporary project. A QA bake produced Humanoid animation with finger curves and 153 mapped facial curves across three compatible meshes. The sample combined independent still-image fixtures to test integration only; it was not a dynamic performance or a validated synchronized face/body recording.

### 5 · Test a recorded performance and investigate failures

A recovered take contained 2,813 output frames at 24 fps, approximately 117.2 seconds. It moved testing beyond repeated still-image fixtures and exposed operational reliability issues.

| Observation | Investigation and response | Research learning |
| :--- | :--- | :--- |
| A low-frame-rate source failed near its requested end | Replaced timestamp seeking with sequential sampling, bounded by the final source frame's display interval; added regression checks | Output resampling must respect source timing and decoder behavior |
| Windows denied replacement of a progress JSON file | Made progress publication advisory, so a transient telemetry file lock cannot abort inference; added locked-file and write-failure tests | Operator feedback must be isolated from valuable processing work |
| The body take completed but face detection was absent | Retained explicit zero-coverage metadata and kept existing character lip sync | Success in one modality must not be reported as success in another |
| Estimated fingers contained isolated orientation spikes | The separate Jeru integration applied documented presentation filtering to the imported copy | Reconstruction output needs artistic review and application-specific cleanup |

The RGB reminder printed by the upstream estimator was distinguished from the actual exceptions: the source already underwent BGR-to-RGB conversion. This prevented an unrelated diagnostic message from being treated as the root cause.

### 6 · Integrate with an authored Unity performance

The recovered take was integrated into the separate Jeru production project. Build 50 used upper-body, wrist and finger overlays in existing performance windows. Subsequent user-directed work extended this to full-body playback in Build 51, continuously outside the protected dragon fight.

The integration used an established audio alignment of approximately 2.80525 seconds between source capture and the show clock. Full-body capture was applied after procedural foot IK so that the later IK pass could not overwrite recorded leg poses. Hip motion was anchored in actor-local space to follow the existing stage route. The capture remained horizontally in-place, consistent with the studio export.

Recorded Unity checks for Build 51 covered 1,865 full-weight timeline samples. They found a maximum leg rotation change of approximately 46.97 degrees relative to the preceding upper-body build, demonstrating that lower-body capture was actually applied. A mapping check across arms, legs and feet reported a worst direction difference of approximately 0.084 degrees **relative to the processed source skeleton**. This measures retargeting consistency, not reconstruction accuracy against the performer.

The protected 67–104 second dragon fight was compared across 889 sampled poses, with zero measured local rotation difference from the previous build. Boundary fades, finite poses, backward seeking and moving-stage root anchoring were also checked. Build 51 was installed and launched on the connected PICO. Installation and process startup do not establish worn-headset visual quality, comfort or sustained performance.

These production integration assets and device receipts are held separately from this repository. The repository provides the reusable studio and general Unity integration, not the complete Jeru experience.

### 7 · Prepare a reusable source deliverable

The December publication recovered and assembled the existing studio source, retained upstream notices, added attribution to Constellation Labs at Espronceda, documented setup and limits, and introduced a repository CI workflow. All 14 source tests passed locally on the publication copy. README links, header SVG and source packaging were checked, including retention of the upstream Python `data` and `models` code directories while excluding downloaded weights and local takes.

## Deliverables and evidence

| Deliverable | Output and status | Evidence available here |
| :--- | :--- | :--- |
| D1 · Artist-operated capture prototype | Implemented local UI, source ingestion, job handling, review and export | [`app/`](../app), [`launch.py`](../launch.py), [README](../README.md) |
| D2 · Model integration and processing pipeline | Implemented SAM CUDA adapter, CPU route, facial route and temporal processing | [`app/engines.py`](../app/engines.py), [`app/sam_worker.py`](../app/sam_worker.py), [`app/details.py`](../app/details.py), [`app/motion.py`](../app/motion.py) |
| D3 · Interoperable animation outputs | Implemented skeletal exports and JSON carrying expression tracks | [`app/motion.py`](../app/motion.py), [export guide](../README.md#choose-your-export) |
| D4 · Unity integration | Implemented runtime player and editor baker; fixture-based rig integration checked | [`integrations/`](../integrations), [`Jeru-VerificationSample.anim`](../Jeru-VerificationSample.anim), [validation record](../VALIDATION.md) |
| D5 · Reliability and verification | Fourteen local source tests passed; failure-mode fixes retained | [`tests/`](../tests), [validation record](../VALIDATION.md), [CI definition](../.github/workflows/test.yml) |
| D6 · Distribution and reproducibility support | Windows setup, model download and packaging scripts; pinned upstream inference source | [`Setup-Windows.ps1`](../Setup-Windows.ps1), [`Setup-GPU.ps1`](../Setup-GPU.ps1), [`scripts/`](../scripts), [`vendor/`](../vendor) |
| D7 · Creative application case study | Body performance integrated and Build 51 installed/launched on PICO; wearer acceptance not established | Case-study account above; production source, APKs and device evidence are separate |
| D8 · Research communication | Public source publication, designed README, provenance and this process report | [README](../README.md), [attribution](../ATTRIBUTION.md), this document |

The table identifies software and documentation outputs. It does not assert that a funder has accepted a deliverable or that expenditure is eligible under a particular grant.

## Outcomes and contribution to Constellation Labs

The work produced a reusable experimental capability for translating filmed human performance into animation assets for immersive creative work. It also produced practical knowledge about dependency isolation, temporal sampling, Windows file contention, rig transfer and the interaction between estimated motion and authored choreography.

For Constellation Labs at Espronceda, the project demonstrates a way of developing infrastructure through artistic production: a specific character-performance requirement generated reusable tooling, documented tests and a transferable workflow. Its potential relevance includes artist-led prototyping, performance documentation, character experimentation and future workshop activity. Adoption by other artists, workshop delivery, accessibility benefits, production cost savings and audience impact have **not** been measured in this work.

## Limitations and remaining research

- **Facial recovery remains unfinished.** The face tracker and blendshape pathway were demonstrated with fixtures, but the recovered full-body take had zero detected face coverage. A subsequent request to improve facial capture did not result in a completed repair or production facial deployment in this documented work.
- **Reconstruction accuracy is unmeasured.** There was no synchronized optical motion-capture reference or standardized accuracy benchmark. Rig-mapping measurements must not be presented as performer-tracking accuracy.
- **Contacts and occlusions remain uncertain.** Monocular inference does not solve reliable foot contact, physical interaction, all axial twist or hidden finger motion.
- **Deployment validation is bounded.** The tested workstation and installed PICO build do not establish compatibility across clean machines, headset models or long sessions. The clean GPU installer was not fully verified from scratch.
- **Realtime capture is outside this result.** Webcam input is recorded and then processed offline; low-latency live SAM streaming was not implemented.
- **Separate facial takes need alignment.** A close-up recording may improve face visibility, but automatic merging and time alignment with a body take are not delivered capabilities.

Recommended next experiments are a controlled close-up facial recording protocol, explicit calibration against Jeru's blendshapes, evaluated face/body synchronization, frame-by-frame contact review and documented wearer assessment. These are future work, not completed deliverables.

## Suggested grant-reporting narrative

> Within Constellation Labs at Espronceda's experimental R&D programme, Kris Pilcher developed and tested Krispy Kleen Motion Studio, a local prototype for converting recorded human performance into animation material for immersive creative applications. The work integrated existing machine-learning research with original capture orchestration, temporal processing, an artist-facing interface, interoperable exports and Unity retargeting tools. A recorded performance was processed and applied to the Jeru character, with full-body playback and preservation of authored dragon-fight choreography verified through sampled Unity checks. A corresponding PICO build was installed and launched. The work produced reusable source code, setup and packaging scripts, a fourteen-test verification suite and documentation of operational failures and remaining uncertainties. Facial tracking was demonstrated on controlled fixtures but was not recovered from the full-body performance recording, identifying a concrete direction for further experimentation. Public source publication supports subsequent reuse and knowledge transfer; wider adoption, audience impact and performance-accuracy benefits have not yet been measured.

This text is offered for adaptation to the actual reporting period and approved work plan. No grant identifier, funding attribution, budget, person-day total, participant count, formal technology-readiness level or impact statistic has been inferred.

## Attribution and evidence boundaries

The studio is credited to **Constellation Labs at Espronceda**, created by **Kris Pilcher**. Meta's SAM 3D Body, Google MediaPipe and other dependencies retain their respective attribution and licenses; see [ATTRIBUTION.md](../ATTRIBUTION.md).

This is a retrospective engineering and process account based on the development record and retained validation summaries. Automated tests are reproducible from this repository; historical GPU, production Unity and headset observations require the separate original environments and records. Personal recordings, credentials, gated weights and proprietary production assets are excluded from public source publication.

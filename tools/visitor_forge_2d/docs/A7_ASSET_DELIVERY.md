# A7 asset delivery (CH Blender-inspired)

Reference: [CH asset pipeline](https://github.com/Softdown-prog/Ch_blender/blob/main/docs/ASSET_PIPELINE.md).
This is a packaging step after A7 project render/animate, not a Blender dependency or a camera/style change.

```sh
python -m visitor_forge_2d.project_delivery --run projects/terrania/renders/JOB \
  --request request.json --profile projects/terrania/project.json \
  --output out/delivery/JOB
```

Optionally pass `--form ficha.json` to preserve the actual authored form; it must compile to the request recipe. Do not fabricate a form for old recipes.

- source/: original request, recipe, profile, optional authoring form.
- sprites/: original PNG directions or per-action atlas (byte-for-byte).
- review/: direction board, or frame-zero board per animation. Direction order is the project's own.
- evidence/: original render report, color QA and aligned masks when animated.
- manifest.json: provenance, scale, direction order, animation timings, storage budget and SHA256 inventory.

A package is a review candidate, never automatic runtime promotion. An animation board is not a full motion or in-game context review; inspect the full atlas and validate in gameplay separately. Animation inputs do not currently have an upstream SHA for every PNG; the inventory records the packaged bytes, not proof of historical integrity. Static hashes are checked against the original report. The existing renderers remain unchanged; invoke packaging explicitly. No extra downsampling of candidate sprites, no fixed CH camera or game metadata, no VPS changes.


## Automatic delivery at the end of a project job

```sh
python -m visitor_forge_2d.project_workspace --root projects render terrania \
  --request request.json --delivery out/delivery/JOB --form ficha.json
# Same arguments with animate for animated jobs.
```

The delivery path is explicit and must not exist. The request must have a
filename-safe assetId. The optional form is checked before rendering; only
the original form is included. Omit the option for existing preview-only
clients: their result and filesystem behavior stay the same. A successful
delivery adds a delivery manifest to the normal command result. A budget
or packaging failure returns exit code 2 but retains the completed render
for diagnosis; retry packaging separately with the original profile and
request. No runtime approval is implied.

Targeted regression command: `python -m pytest -q tools/visitor_forge_2d/tests/test_project_delivery.py`
covers actual static and animated CPU jobs, unchanged sprite/mask bytes,
form provenance and budget rejection. The context board still requires a
real game capture or explicit project background; do not substitute a
fabricated scene and label it gameplay.


## Context review (optional)

Both delivery commands accept `--context-background capture.png
--context-origin X Y --context-source "project / scene / capture revision / zoom"`.
Supply a native-resolution PNG of the intended game scene (up to 2048 px
per side), and the intended ground contact point in screenshot pixels.
For animations the explicitly selected reference clip, frame 0, is used.
The package includes the original background and a direction-ordered
context board, with native 1:1 sprite pixels and the projected ground
origin aligned to the chosen point (rounded to the nearest pixel).
Visible clipping rejects the package; source rendering is retained.
The manifest records panel placement and caller-provided provenance.
This is a compositing mockup, not a runtime screenshot or proof of
correct occlusion, footprint, camera zoom or gameplay. The caller must
supply a compatible scene/zoom and validate in the actual game separately.
No background is fabricated by the engine. Synthetic captures are used
only in tests. Review and evidence images do not count as runtime sprites.

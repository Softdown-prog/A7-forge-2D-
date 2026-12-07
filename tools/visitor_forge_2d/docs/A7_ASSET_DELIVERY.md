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

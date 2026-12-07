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

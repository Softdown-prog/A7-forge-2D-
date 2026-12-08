# Static decorative reference contract

The static path is independent of character animation and skeletal tracking.
Use it for furniture, wrecks, architecture, vegetation and other props.
A layout binds the source SHA-256 and dimensions, declares non-overlapping
pixel polygons, material hints and placement anchors, and groups one or
more parts into complete objects. All parts must belong to exactly one
object. Assemblies preserve original relative offsets and native extent;
the 32x32 evidence signature preserves aspect ratio with padding. Anchors
and material labels are authored annotations, not inferred depth, joints,
collision footprints or semantic segmentation.

`alpha` requires a source with actual transparency and measures nonzero
alpha support. `opaque-chroma-review` is intentionally provisional: in
explicit regions it records RGB channel spread >= 8 as chromatic evidence.
Gray pixels are unresolved, and JPEG artifacts can create false positives.
It does not reconstruct alpha or create an exportable sprite. A low or
empty compact signature cannot prove an object is absent. Do not use these
signatures as final silhouettes, collision masks, or complete material masks.

```bash
python -m visitor_forge_2d.reference_static --image source.png --layout layout.json --output report.json
```

## Shipwreck pilot

The user-provided 1536x838 JPEG has a baked-in checkerboard. The annotated
pilot contains 16 part regions and 15 object assemblies: the bow and stern
form one wreck, while fourteen accessories remain independent. The wreck
region extent is 1536x670, touching both horizontal source edges; original
size and completeness outside the image cannot be established. Material
hints and anchor points are manual estimates. The accessory polygons and
ship contours are broad review regions, not pixel-accurate outlines.

Local replay of the actual source passed all 16 region extractions with
nonempty native chromatic evidence. Four synthetic tests passed. The
compact fixture contains source-bound counts and palettes and available
evidence signatures; the original JPEG is not committed. The full report
can be regenerated with the matching source and layout. No 3D reconstruction,
runtime asset, collision geometry or visual approval is claimed. Next:
improve flattened-background extraction and reviewed material region masks;
validate with a real RGBA reference before procedural geometry authoring.

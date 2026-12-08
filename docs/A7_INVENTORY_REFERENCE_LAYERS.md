# Inventory reference layers (issue #177)

Extract the original 82 RGBA inventory cells at native resolution, using the
pinned atlas and original index. No new sprites, Blender, or rasterization.
Each JSON includes exact RGBA and alpha (lossless compressed bytes, hashes),
support (alpha > 0), core silhouette (alpha >= 128), exact directed grid
boundary segments, components, enclosed background holes and bounds.
No erosion, component-size filtering, resizing or quantization.

Tonal information is display-referred Rec.709 luma and an observed dark-region
candidate using the lower quartile of core pixels strictly below the median.
It is not a physical shadow pass: material color, light and occlusion are
confounded in a finished atlas. Source material groups preserve operation
indices, names and kinds, but are not semantic per-pixel masks. Recovering
actual shadow and material ownership would require original separated passes
or an explicitly approved geometry/visibility computation. Do not invent them.

The batch joins every atlas ID to the original captured source recipe and
checks pinned Git blob hashes. Each asset JSON is suitable for future
reference-comparison upgrades; it does not promote art or modify Terrania.


The lossless extractor is `reference_pixel_layers`, separate from the existing
`reference_layers.compare` paired-capture API. Both regression suites run in
the inventory workflow. `verify_layers` uses bounded decompression, checks
hashes and recomputes mask, boundary, topology and tonal data from the stored
original RGBA. Every serialized asset is reopened and verified before it
counts as a completed extraction. Verification does not infer physical
shadows or compare new rendered artwork.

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

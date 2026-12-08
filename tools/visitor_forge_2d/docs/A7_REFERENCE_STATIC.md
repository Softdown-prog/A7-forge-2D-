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

## Checkerboard-aware review evidence

The optional `reference_checker` module is a separate diagnostic for opaque
flattened sources. An explicit SHA-bound policy declares approximate tile
periods, origin, boundary exclusion margin, and disjoint known-empty calibration
and validation boxes. The two background colors are estimated by per-parity RGB
medians; tolerance is the training 95th percentile max-channel residual plus
six, with a floor of 12 and rejection above 32. Low contrast and less than 90%
nearest-palette agreement in either validation parity are rejected. Because
flattened checker patterns can change phase, classification uses distance to
both background colors, never parity alone. Approximate tile boundaries remain
unresolved for neutral pixels. The previous chromatic evidence is unchanged;
neutral interior deviations are additional review candidates, not confirmed
foreground. Colors matching the background may still belong to the object.
The module does not generate final alpha, infer materials, or approve art.

```bash
python -m visitor_forge_2d.reference_checker --image source.jpg --layout reference.layout.json --policy reference.checker-policy.json --output report.json --review review.png
```

Review colors: green = prior chromatic evidence; amber = extra neutral
candidates; dark gray = palette-compatible; gray = unresolved boundary;
black = outside authored regions. On the shipwreck pilot, calibrated colors
were RGB 75 and 2, tolerance 12. Independent selected background regions
agreed with the nearest palette at 98.80% and 97.81% by expected parity,
but phase-specific agreement was only 0.55% and 0.50%. Global phase cannot
be trusted. Across 16 authored regions: 186,774 existing chromatic pixels,
75,963 additional neutral candidates, 50,769 compatible pixels and 343,252
unresolved boundary pixels. These counts are not segmentation accuracy;
JPEG edges and visible background artifacts can still cause false positives.
Four local synthetic tests passed, including phase inversion, neutral detail,
background contamination and source/region validation. The original source
is not committed. Next use explicit reviewed material/foreground annotations
or a genuine alpha source, then build static geometry without inferred depth.

## Material color evidence (abstention required)

The optional `reference_materials` diagnostic consumes the exact static
layout and calibrated checker policy. It uses disjoint, manually annotated
training and held-out validation rectangles, restricted to the existing
foreground evidence. Each training rectangle supplies a median RGB prototype.
Nearest RGB distance must be at most 22 and lead the next allowed material
by at least 8. The layout restricts material names per part; aliases are
explicit. Held-out checks compare against all labels and disable any class
without a strict majority of correct candidate pixels. A disabled class is
not removed from competition to manufacture confidence. The output mask uses
0 for outside evidence, 1 for unknown and 2+ for material color candidates.
No input pixels or earlier evidence are changed; no material is confirmed.

```bash
python -m visitor_forge_2d.reference_materials --image source.jpg --layout reference.layout.json --checker reference.checker-policy.json --policy reference.material-policy.json --output report.json --mask labels.png
```

Shipwreck replay: 15 manually estimated rectangles (10 training, 5 held out),
five labels (wood includes weathered wood), all 16 parts processed. Validation
correct/eligible: cloth 16/56, metal 5/48, rope 6/28, sea-growth 8/49, wood
1/17. No label passed; all 262,737 foreground candidates remain unknown.
Four local synthetic tests passed. This is a negative real-image result,
not a successful semantic segmentation. Sample rectangles are provisional
and pixel counts are not independent observations. Texture, shape and reviewed
spatial regions are needed before labeling the real wreck. Preserve the
failure as a regression fixture; do not lower thresholds to force a result.

## Sample-level texture and directional edge audit

The optional reference_material_texture module reuses the existing source-bound
material samples and validation. Each rectangle is a single descriptor, not
an independent label for each pixel. It measures normalized average RGB,
luminance standard deviation, and mean absolute horizontal and vertical
luminance differences between adjacent foreground-evidence pixels within that
rectangle. Missing directional support causes abstention. A fixed 60/40
color/texture distance is compared with color-only distance, using the same
training and held-out samples, radius 0.22 and margin 0.04. No validation
rectangle contributes to prototypes. These are 2D directional cues, not
inferred cylindrical geometry or semantic material masks.

```bash
python -m visitor_forge_2d.reference_material_texture --image source.jpg --layout reference.layout.json --checker reference.checker-policy.json --policy reference.material-policy.json --output texture-audit.json
```

Shipwreck replay: 10 training rectangles and five held-out rectangles;
all descriptors available. Both methods classify the cloth sample correctly,
leave the other four unknown and produce zero wrong labels. No measurable
improvement on these five samples. This sample-level comparison is not directly
comparable to the previous pixel-level percentages. The 262,737 candidate
pixels retain their prior unknown material status. Three local synthetic
tests passed, including equal-color orthogonal stripes, missing support,
and deterministic end-to-end comparison. Source JPEG is not committed.
The next experiment should use explicitly annotated spatial subregions and
additional independent samples, with geometry and material roles kept distinct.
Do not infer wood grain, rope cross-section or hidden depth from these scores.

## Explicit structural paths and surfaces

`reference_static_structure` measures SHA-bound authored polylines and
polygonal surface patches against the checkerboard-aware evidence. Paths
carry an explicit review-strip width, not an inferred diameter; lengths
are projected image pixels, not world dimensions. Every rasterized feature
must lie within its declared parent part. Features may overlap within a part
because structural relationships are not a disjoint material segmentation;
do not sum their pixels as unique coverage. The report counts chromatic,
additional neutral and unresolved pixels, preserving the previous evidence.
An optional preview draws yellow paths and cyan surface outlines over a copy
of the source. The original image and previous masks are unchanged.

```bash
python -m visitor_forge_2d.reference_static_structure --image source.jpg --layout reference.layout.json --checker reference.checker-policy.json --annotations reference.structure-layout.json --output structure.json --preview review.png
```

Shipwreck pilot: 12 manually annotated features (eight paths and four
surfaces). Mast projected lengths: 388.17 and 305.61 px. Rigging strips have
36.88% and 26.87% candidate evidence; the two plank strips have 100% and
74.47%. These fractions measure agreement with the existing provisional
foreground evidence, not accuracy or confirmed material identity. Hull
patches are visible surface samples, not complete hull silhouettes.
Seven local tests passed: three new structural tests and four checker tests.
No material labels, depth, physical thickness or final geometry are inferred.
Next: define explicitly authored depth and cross-sections for static procedural
blockouts, keep projection validation separate, and review before export.

## East coastal grid-sheet ingestion

`reference_grid` ingests explicitly authored, nonoverlapping rectangular cells
with mixed row lengths. A whole cluster remains one reference object even
when its components are disconnected. Background calibration uses the median
of (R-G, B-G), a brightness-independent color-difference model. Tolerance
is the training 99th percentile maximum-channel difference plus two, with a
floor of five and rejection above twenty. At least 95% of the independently
selected background validation pixels must agree. This model suits a tinted
grid whose lines vary in brightness, not arbitrary backgrounds. Candidate
pixels differ from the calibrated chroma; pixels matching it are unresolved,
not proven transparent. In particular water rings, blue-gray rock faces and
corals may disappear from the evidence, as the review preview demonstrates.
No semantic classification, recovered alpha, world scale, depth or collision
geometry is inferred. Layout cells, categories and placement anchors are
manual annotations; anchors are provisional, not world pivots.

```bash
python -m visitor_forge_2d.reference_grid --image source.jpg --layout reference.layout.json --output report.json --preview review.png
```

East coastal pilot: 31 objects (5 large boulders, 6 medium shoreline clusters,
8 small-stone clusters, 6 coral reefs, 6 wreck-debris clusters), 1536x864 JPEG.
All cells yielded nonempty evidence, 345,534 candidate pixels, no candidate
bounds touching a cell edge, background chroma [-10,8], tolerance 7, and
99.2534% held-out background agreement. Four local synthetic tests passed.
These counts do not establish foreground recall or accuracy. Compact
source-bound evidence retains each candidate bound, count and 32x32 shape
signature; full palettes and report are reproducible with the matching source.
The original JPEG is not committed. The East decoration manifest links these
31 references and the existing shipwreck assembly. They are queued for
procedural blockout, not runtime assets. Preserve the shipwreck structural
annotations; the new sheet broadens the static test corpus rather than
replacing the ship or changing Terrania. Next: author explicit solid shapes
and dimensions, assess faceted rock geometry and compare projections. Do not
promote to runtime or treat missing chroma candidates as holes in a mesh.

## Faceted coastal blockout pilot

The previous grid ingestion CI (47982778013) passed. The first authored
volumetric draft is `east-coastal/large-boulders-01.blockout.json` for the
spire-water reference. Five native faceted parts define the main spire,
two side pillars and two foreground stones. The profile and depth values,
scale, placement, palette and camera are deliberately authored estimates,
not extracted 3D dimensions. The draft contains 180 triangles by topology;
water rings, fine chips, moss and material texture are not yet authored.
The manifest links the draft without marking it art-approved or runtime-ready.
Seven local geometry tests passed (closed directed edges, nondegenerate
triangles, positive signed volume, determinism, invalid profiles). Native
worker and four-view render integration tests are committed for CI; no
visual or projection match has been established. Other 30 coastal reference
objects and the shipwreck remain queued. This generic primitive can support
later rock clusters, irregular masonry and shaped structural solids.

## Stone surface study

The faceted pilot CI 47985048305 passed. The spire blockout now opts into
stone shading without changing its 180 triangles. A separate moss material
study uses identical geometry and authored green tint; it is a comparison
variant, not a second reconstructed reference. Three local surface-function
tests passed. Integration tests check unchanged mesh and alpha, deterministic
output, visible changes and strict profile validation in CI. No visual match,
physical fractures, material segmentation or production approval is claimed.

## Static branching form and coral pilot

The reusable `volume_branching.compile_form` compiles `A7_STATIC_BRANCH_FORM_V1`
to an ordinary native volumetric recipe. A tree has a material, 6..16 tube
sides and 1..32 ordered branches. Child paths start exactly at a declared
node of an earlier parent, taper monotonically and cannot exceed the parent
radius there. Each branch has 2..32 points in bounded world coordinates.
A form supports up to eight trees and 256 total native parts, rejecting
unknown materials and duplicate part IDs. The input is preserved. Output
must still pass the ordinary mesh validator; the compiler is not a mesh
boolean or a topology union. Branch tubes are separate closed shells that
can intersect at connections. It does not guarantee a watertight union or
collision-free geometry, and does not infer a skeleton or depth from art.

```python
import json
from visitor_forge_2d.volume_branching import compile_form
from pathlib import Path
form = json.loads(Path("coral-reefs-01.branch-form.json").read_text())
recipe = compile_form(form)
```

East coral pilot: three colored trees, twelve tapered branch paths and three
faceted stones, 15 native parts, 636 expected triangles. Positions, depth,
radii, camera and colors are authored estimates from the reference category,
not measurements of hidden geometry. The form and compiled blockout are
both persisted; an integration test checks exact compilation, four real
views and determinism. Seven local compiler tests passed. Native render
integration is pending CI. No art approval or Terrania runtime change.

## Static organic form: sea fans and shallow plates

The branching coral pilot CI 47988160674 passed. The optional
`volume_organic.compile_form` consumes `A7_STATIC_ORGANIC_FORM_V1` and expands
radial fans and shallow plates to ordinary `A7_VOLUMETRIC_V1` parts. A fan
has a world-space base, heading, spread (30..150 degrees), stem length,
positive radius, 3..12 authored ray lengths, bend and optional links.
Each ray has a common stem endpoint, midpoint and tapered tip. Neighboring
midpoints can be joined by smaller tubes. A plate has a center, XYZ radii,
rotation and 5..16 outline samples; the thickness radius cannot exceed 35%
of its smaller horizontal radius. Four bounded radial rings make a closed
shallow solid. Neither fan nor plate is a fused surface, curved shell or
inferred reconstruction; they are reusable authored approximations. Output
must pass the native validator. Maximum eight fans, 32 plates and 256 total
parts. Input is not mutated.

Two new review-only forms are registered: coral-reefs-03 (three base stones,
one fan without links, three shallow plates: 12 parts, 480 expected triangles)
and coral-reefs-06 (three base stones, two connected fans: 31 parts, 836
expected triangles). Forms compile on demand, no duplicated native JSON or
runtime assets. Eight local compiler tests passed; native render integration
checks all four real views, deterministic rendering and triangle counts in CI.
Colors, size, bend and depth are authored artistic estimates. Plate surfaces
are not concave dishes, and tube junctions are overlapping shells, not a
watertight union. No art approval or runtime promotion.

## Static timber form and coastal debris pilots

The reusable `volume_timber.compile_form` expands `A7_STATIC_TIMBER_FORM_V1`
into native faceted solids. Each timber specifies center, length, width,
thickness, heading, tilt, material and up to eight optional splinters. The
intact body has a rectangular cross-section represented by eight radial
samples. Splinters extend from either end, with normalized width and length
fractions and lateral offsets. Roots overlap the intact body by 20% of the
extension; their lateral intervals on the same end cannot overlap. Tapered
ends create visible geometric chips without cutting the original solid.
All pieces use the same heading and tilt. At most 32 timbers and 256 total
native parts; output still requires native validation. The shells overlap,
not a Boolean union, and no structural strength or collision is inferred.
The existing grain material provides authored weathered color variation;
it is world-space shading, not physically accurate longitudinal wood fibers.

Two review-only references are registered: wreck-debris-01 crossed timbers
(three rocks, three beams and four splinters: ten parts, 332 expected
triangles), and wreck-debris-03 broken timbers (three rocks, three beams and
five splinters: eleven parts, 364 expected triangles). Eight local compiler
unit tests passed; native four-view integration and ground support checks
are included for CI. Geometry, material colors and dimensions are artistic
estimates, not recovered depth. No final sprite, art approval or runtime
promotion. These are reusable building blocks for a later shipwreck assembly.

## Static nautical accessories

The timber pilot CI 47991951907 passed. The new `volume_nautical.compile_form`
compiles `A7_STATIC_NAUTICAL_FORM_V1` to the existing native torus and tube
parts. A chain has a start, heading, 2..32 links, major radius and wire radius
(maximum 16% of the major radius). Adjacent circular rings alternate between
horizontal and vertical planes; centers are 1.5 major radii apart. This is
an authored straight chain layout, not a physics simulation or a mesh
collision/interlocking guarantee. A rope coil has a center, heading, 1..3
turns, initial radius, radial pitch and wire radius. Pitch and initial radius
must be at least four wire radii. The planar spiral uses 16 steps per turn
and a single closed native tube, with no inferred twist or knots. Both
preserve source forms, validate bounded centers/points, material names and
unique part IDs, and respect the 256 native part limit. Up to eight chains
and 16 coils per form. Output still needs the native mesh validator.

Two coastal references now have initial forms: wreck-debris-02 (three rocks,
a manually assembled anchor with shank, arms, eye and two flukes, and five
chain links: 13 parts, 1,740 expected triangles), and wreck-debris-06 (three
rocks, two native box timbers and a two-turn rope coil: six parts, 656 expected
triangles). Ten local compiler tests passed; integration checks native mesh,
four independent rendered views, determinism and no below-ground vertices.
The anchor geometry and all placements/dimensions/colors are authored
estimates. The straight chain and coil are not simulated ropes, their
intersections with the scene are not checked, and no anchor-eye interlock or
artistic match is certified. The models remain review-only with no runtime
promotion. Eight of 32 references now have authored initial forms or recipes.

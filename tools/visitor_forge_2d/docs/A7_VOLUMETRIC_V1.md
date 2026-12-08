# A7 Volumetric V1 (experimental)

Independent CPU preview for three-dimensional procedural geometry. Only the LHS shape compatibility command and generic animation packaging remain from the previous 2D CLI. This is not a Blender render.

```bash
python -m pip install -e tools/visitor_forge_2d
python -m visitor_forge_2d.volumetric --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json --output out/pirate --size 144
python -m pytest -q tools/visitor_forge_2d/tests/test_volumetric.py
```

Four independent transparent PNGs, a manifest, and OBJ/MTL are emitted. Default 2x supersampling uses alpha-safe filtering; --supersample 1 or 3 selects other modes. OBJ vertices are welded within each part, and the manifest reports per-view opaque height for scale review. Geometry
is shared between the CPU triangle rasterizer and exported mesh. The orthographic
camera uses elevation 28 degrees above horizontal, span 5 and target Z 1.9.
Coordinates are right-handed, Z-up, character facing -Y; the south camera sees
the front. To import the OBJ into Blender use Z up and -Y forward (no axis
conversion). The studio camera and output scale must still be compared against
the pinned CH Blender Terrania preset.

## Contract A7_VOLUMETRIC_V1
- materials: named RGB triples (0..255, opaque).
- parts: unique identifier, material, kind (ellipsoid or box), center and
  positive half-extents/radii in XYZ; optional Euler rotation [X,Y,Z] in degrees.
- tube: ordered XYZ points, matching positive ring radii and optional sides (6..32). Points are world coordinates; tube does not take an extra transform.
- camera: elevation in degrees, square orthographic span, XYZ target.
- assetId: descriptive identifier.
- No random state. Every view uses the same geometry, not mirrored images.

The pirate is a simplified blockout inspired by CH Blender PR #14, not a
lossless conversion of its more detailed model. V1 uses flat Lambert shading,
no baked texture maps, rig or animation; OBJ/MTL carries static
triangles and RGB colors only. The next interoperability gate is a CH Blender
import test and comparison of bounds, material assignment, camera and 70 px
gameplay scale. Neither the contract nor the pilot is approved for runtime use.

## CPU materials and lighting

Optional materialProfiles maps existing material IDs to roughness, metallic and emission (0..1), texture (plain, grain, weave, marble), frequency (0.1..100) contrast (0..0.5), and saturation (0..2, default 1). Saturation adjusts base RGB chroma before lighting and is also applied to MTL base color; existing recipes remain unchanged. Patterns use XYZ coordinates and remain consistent across views of a static mesh. Optional lighting configures a world-space direction, ambient, diffuse, specular and shadows. Shadows use an approximate filtered 192px depth map shared across views. This is a preview, not a physically based path tracer. OBJ/MTL carries approximate base colors and Pr/Pm/Ke; procedural patterns are not baked or transferred as shader nodes. No rig or animation yet.

## Revisão no navegador (Playwright)

O motor continua Python/Pillow. A página estática é apenas uma superfície de revisão dos PNGs e do manifesto gerados pela CPU. Não replica geometria em JavaScript. O CI separado usa Ubuntu 24.04 explicitamente: o runner `ubuntu-latest` passou a usar 26.04, incompatível com a versão fixada do Playwright. O CI valida Chromium desktop e emulação Pixel 7, as quatro direções, transparência, dimensões, escala visual de 70 px, fundo e erros de página. Capturas são anexadas como artefatos. Emulação não equivale a teste Android físico; teste funcional não equivale a aprovação artística.

```bash
python -m pip install -e tools/visitor_forge_2d pytest playwright==1.56.0
python -m playwright install chromium
python -m pytest -q tools/visitor_forge_2d/tests_browser
```

Para revisão manual, gere a saída com o comando volumétrico acima, copie `tools/visitor_forge_2d/review/volumetric.html` como `out/pirate/index.html` e execute `python -m http.server 8000 --bind 127.0.0.1 --directory out/pirate`. Abra http://127.0.0.1:8000 no navegador. Não exige Node nem servidor de produção. O visualizador ainda não edita receitas ou reproduz animações; isso depende das etapas de rig e timeline.

## Native torus (inventory compatibility)

A part with `kind: "torus"` accepts `center`, `majorRadius`, `minorRadius`,
optional `majorSegments` (3–64, default 32), `minorSegments` (3–32,
default 12) and optional XYZ Euler `rotation` in degrees. The ring lies
in XY before rotation. Both radii must be positive, minor strictly smaller
than major, and their sum at most 10. The closed indexed mesh preserves the
hole, transforms and material and uses the existing CPU renderer and OBJ
export. Example provenance: Terrania inventory ring band (major .55,
minor .12, 32 × 12 segments, rotation X 75°). This is not yet a complete
ring recipe or artistic compatibility approval. See issue #177.

## Native faceted radial-profile solid

`kind: "faceted"` uses the normal solid center, positive XYZ radii and
optional Euler rotation, plus `rings`: 2..8 records with normalized z in
[-1,1] (strictly increasing by at least .02) and 3..16 positive radial
samples in [.05,1], with the same count on each ring. Angular rays are
uniform and shared by all rings. The primitive closes both ends with a
triangle fan; adjacent rings use deterministic side triangles. Maximum
256 triangles per part. This is a bounded radial-profile solid, not an
arbitrary mesh or automatic reconstruction. It shares the normal native
mesh, material, preview and OBJ export path. Example: the east-coastal
spire blockout combines five independently positioned faceted solids.

## Stone surface preview

Optional material profile texture `stone` uses bounded deterministic
world-space mineral variation and two warped seam patterns. Existing
frequency and contrast control scale and intensity. This is a shading
pattern, not physical fractures, displacement or erosion. Optional
`mossCoverage` (0..1 artistic tint strength, not measured surface coverage)
and `mossColor` (RGB8) must be provided together and require stone texture.
Moss tint uses a lower-frequency patch field and favors upward-facing
preview normals. The material uses existing lighting, with unchanged mesh
and alpha; moss works even at zero contrast. MTL still exports base RGB
and approximate scalar properties, not the CPU pattern or moss tint.


## Native cylinder and frustum (issue #177)

`cylinder` accepts radius; `frustum` accepts bottomRadius and topRadius
(one may be exactly zero). Both require center, height, sides (3–128),
and material; optional local scale XYZ, Euler rotation XYZ in degrees,
and polygon phase in degrees from +X. The mesh uses closed caps and
single tip vertices, with no degenerate triangles or radius substitution.
Local scale precedes rotation. Native extents are bounded by the existing
volume dimensions. The source inspection probes each actual radial operation
via mesh(), retaining all original parameters in the source batch JSON.
Smooth shading and exact Blender angular registration remain explicit gaps;
the geometry upgrade is not a complete material or visual compatibility claim.


## Native icosphere and cubic Bezier tube (issue #177)

`icosphere` requires center, radii, subdivisions (1–5; 20 × 4^(level−1)
triangles) and accepts XYZ rotation. Edge midpoints are shared and normalized.
`bezierTube` requires points, matching positive radii, resolution (1–32 samples
per segment) and bevelResolution (0–7; native ring sides = 4 × (level+1)).
Optional fillCaps defaults true; optional paired leftHandles/rightHandles
specify absolute cubic controls. Without controls, native automatic handles use
the incident chord bisector and one-third chord lengths. Radius interpolation
is linear per segment. The shared sweep maintains ring frames along the sampled
path. A cusp requires explicit handles; degenerate paths are rejected, not
simplified. A combined budget of 300000 triangles for these new primitives
rejects oversized requests instead of reducing geometry settings.
Source inspections exercise the actual native mesh for every captured sphere
and tube, preserving original source parameters in JSON. Blender-specific
icosphere orientation, AUTO handles, radius interpolation, bevel tessellation
and frames remain explicit parity gaps, as do displacement and smooth shading.
No inventory image is rendered by these inspections.


## Native polygonSolid (issue #177)

A simple planar polygon of 3–128 XYZ points is triangulated with concave
ear clipping and extruded into a closed mesh. Specify thickness, optional
offset [-1,1] (default 0, centered), optional center translation and XYZ
Euler rotation. Original vertex coordinates and winding are retained.
Self-intersection, nonplanarity and numerical degeneracy are rejected,
not flattened, approximated, or repaired. These remain explicit source
compatibility gaps, as do source solidify triangulation parity and smooth
normals. The inspection probes each source polygon through the native mesh
path, without rasterization. It does not fill arbitrary holes or infer 3D
geometry from an atlas silhouette.


These inventory-derived volumetric experiments are optional diagnostics, not the procedural 2D authoring engine and not a prerequisite for it. No artistic equivalence with the original 2D recipes is asserted.

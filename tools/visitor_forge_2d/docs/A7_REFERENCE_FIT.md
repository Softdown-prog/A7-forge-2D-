# Bounded reference fitting — A7_REFERENCE_FIT_V1

This is a generic static CPU fitting tool, not a 3D reconstruction or
semantic recognition model. It measures silhouette IoU against the
existing reference report's 24×24 mask (restores source-cell aspect ratio),
then proposes small authored group changes. It does not infer depth,
match hidden regions, evaluate colors or approve art.

```sh
python -m visitor_forge_2d.reference_fit \
  --recipe projects/terrania/wizard/wizard_v01.recipe.json \
  --report projects/terrania/wizard/reference.summary.json \
  --groups projects/terrania/wizard/reference.fit-groups.json \
  --action idle --index 0 --direction south --height 96 --output /tmp/wizard-fit.json
```

Direction south is an explicit author hypothesis for the oblique reference,
not a measured camera. Groups and pivots are authored. Test two uniform
scale factors (0.9, 1.1) per nonoverlapping group, with a maximum of four
groups and nine attempts. All comparisons use a fixed camera and pixel
scale, with horizontal bounding-box center and bottom alignment; the
comparison grid is diagnostic only. No per-candidate camera zoom. Reject
clipping in all canonical projected bounds. Retain visible reference height
within 5% (minimum 2 pixels) and require IoU gain at least 0.01. Bands give
coarse missing/excess silhouette information, not semantic attribution.

The proposed recipe is embedded in the report; input files remain unchanged.
An improvement in one view does not guarantee better art. Review all four
directions and the original image, then update the authored form and mask
spec consistently if accepting a proposal. Rigged recipes are rejected:
joint pivots/attachments cannot safely be modified by this static tool.
No runtime promotion. Next: full-resolution
reference and semantic region scoring, validated constraints for attachments,
and measured timing. No speedup claim until measured.


## Higher-resolution reference and measured pilot

The optional `--detail projects/terrania/wizard/reference.detail.idle.json`
selects the existing 64×64 packed-mask contract, verifies its packed hash
and source identity against the report, and checks frame membership.
A subset of frames is allowed, but the requested frame must be present;
there is no silent fallback to the coarser signature. Without this option
the previous 24×24 path is unchanged.

The six idle masks were packed from the actual local extracted native
masks using BOX resampling, threshold 64, row-major MSB-first bit packing
and zlib/base64, as defined by reference_detail. Original segmentation
limitations remain. This is not native-resolution recovery or proof of
correct anatomy. The other 26 reference frames remain in the existing
24×24 summary. The pilot retains the 96-pixel comparison height and
explicit south hypothesis. Its regression test emits A7_WIZARD_FIT_METRICS
with measured baseline, proposed change, candidate scores, attempt count,
hashes and wall time. Timing is runner-dependent, not a deterministic
field or a measurement of human productivity.


## Bounded chained search

Optional `--rounds 3` runs up to three rounds. Default remains one round.
Each round evaluates the adjacent ±10 percentage-point scale steps for
each explicit group, using the best accepted combination as its starting
point. All factors refer to the original recipe and stay within 0.8–1.2;
every candidate uses the original fixed camera and pixel scale. Repeated
states reuse their cached score, including rejected states. Stop if no
candidate gains at least 0.01 IoU over the current best. At most 25 distinct
evaluation attempts (19 for the three-group wizard). The report records
accepted changes, per-round scores and final group factors. renderAttempts
counts distinct evaluation attempts, which may reject before rasterization.
bestChange means the last accepted change, not the entire combination.
The state map in each trial uses integer tenths (10 = original scale).

Evidence from PR #165, corrected commit fc2ed0b: seven evaluations,
baseline IoU 0.4587112172, best 0.4736098021 (robe_skirt 1.1), elapsed
1.708 seconds on GitHub Actions. This is single-view silhouette overlap,
not visual fidelity or a measured VPS benchmark. The chained pilot emits
A7_WIZARD_ITERATIVE_METRICS with its own timing and measured scores.


## Multi-reference static fitting

Add `--additional-indices 1 2 3 4 5` to the idle frame 0 command with
`--detail projects/terrania/wizard/reference.detail.idle.json --rounds 3`.
This compares each static candidate to up to six frames from the same
reference action and caller-selected view. All references are normalized
independently using the existing aspect-preserving method. No extra
rasterization per reference: the candidate silhouette is reused.

The objective is equal-weight mean IoU. A trial is ineligible if any
reference frame loses more than 0.01 absolute IoU compared to the
original baseline; the existing height, bounds and minimum-gain gates
remain. This is deliberately conservative. The primary frame's
missing/excess pixels and bands are retained for compatibility; per-frame
IoUs and counts are in referenceScores, and primaryIou identifies the
primary frame. Without additional indices the original objective is
unchanged. Missing/duplicate frames fail; no silent fallback.

This is an aggregate static-shape proxy, not a motion or rig test.
All frames may have different poses; matching the same static model to
them can favor a compromise silhouette rather than correct anatomy.
The source segmentation and assumed south view remain limitations.
The regression logs A7_WIZARD_MULTI_REFERENCE_METRICS. Prior PR #167
measured single-frame IoU 0.4587112172 -> 0.4865740741, 16 evaluations,
6.708 seconds, 326 tests passed. These single-frame values are not
directly comparable to the new mean across six references.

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
No automated chained search or runtime promotion. Next: full-resolution
reference and semantic region scoring, validated constraints for attachments,
and measured timing. No speedup claim until measured.

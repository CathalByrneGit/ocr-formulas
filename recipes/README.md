# Experimental line recipes

This directory is a design experiment outside the published catalogue.
The R prototype in tools/recipe-demo.R reads english-line.json. Run it
from the R package root with the sibling catalogue and cached English
line model. The acceptance test compares text, confidence and review
against the existing reader on fixtures/line.png.

A recipe selects an existing immutable formula by ID at the same catalogue
commit. The formula supplies artifact roles, hashes, presets and license.
The prototype still uses the legacy formula validator. For independent
models, a future schema could allow a recipe in place of the pipeline field
and derive required artifact roles from its steps. Keep schemas 1 and 2
unchanged. Never run a recipe implicitly for an existing formula ID.

## Execution contract

Validate the entire operation list and its parameters before loading models.
Reject unknown operations, extra fields and incompatible data types. Dispatch
only to built-in operations. No imports, code strings or filesystem paths.
A step consumes the preceding value, starting with RGB pixels in [0,1].

1. Resize with nearest pixel centres, preserving aspect ratio and rounding
   width up. Reject widths over the declared limit.
2. Reorder channels, multiply by scale, add offset, then zero-pad on the
   right to at least min_width. Pack a batch of one in NCHW order.
3. Run a single-input, single-output ONNX model producing [1,time,class]
   probabilities.
4. Prepend a blank to the dictionary and optionally append a space. Take
   the first maximum, collapse consecutive repeats, remove blanks and
   average retained probabilities (zero for empty output). Review below
   the selected preset threshold.

The document profiles in pipelines/ describe stage behavior and upstream
implementations. Keep those as references. Next test a second recognizer
with different preprocessing, then add typed boxes and bounded crop mapping
for page detection. Require fixture parity before migrating any profile.
Stateful math decoding and layout grouping need separate operation contracts.

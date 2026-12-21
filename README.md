# OCR formulas

A language-independent catalogue of immutable model inputs and named operations.
Both initial formulas are experimental. R is the first consumer, in the
[ocrformulas](https://github.com/CathalByrneGit/ocrformulas) package. OCRKit is
the reference for Pleias and model pins. Go does not yet read these files.

## Contract v1

Read formulas/<id>.json as UTF-8. Reject duplicate keys, unknown fields,
unknown pipelines and unsupported schema versions. IDs and preset names
match [a-z][a-z0-9-]*. Version is a numeric major.minor.patch. Each preset
has one threshold strictly between zero and one. Require default.
The license describes model assets. Check upstream terms before redistribution.
Fetch each artifact from https://huggingface.co/{repository}/resolve/{revision}/{path}
with a full Git commit and verify the SHA-256 before use. Configuration
contains data only. Never evaluate scripts or dynamically import operations.

* rel2-lines-v1 uses network and glyphs. Sort by rounded vertical centre
  divided by eight, then left edge. Compute 18 geometric/text features and
  192 mean glyph dimensions from CRC32 trigrams modulo 4096. Append 16 zeros
  for absent pixel features. Run f, ge, rec_emb and has_emb with absent
  recogniser embeddings. Group positive symmetric same logits, classify by
  majority, then greedily attach lines above the mean probability threshold
  for row, column and cell membership. See the R implementation for details.
* paddle-ctc-v1 uses network and config. Take one line, composite on white,
  nearest resize to height 48 preserving aspect, ceil width, right-pad
  normalised BGR values [-1,1] with zeros to at least 320 pixels. Use NCHW.
  Collapse repeated argmax indices before removing blank zero. Append space
  to the config alphabet. Flag mean selected probability below threshold.

## Contributing

1. Add a JSON formula with a new ID or bump the changed formula version.
   Include provenance, artifact hashes, licence and an explanation of presets.
2. Add redistributable test input and expected output, with source and licence.
   New pipeline IDs need reviewed runtime support before catalogue inclusion.
3. Validate using ocrformulas::ocr_validate(path). Copy reviewed JSON into
   ocrformulas/inst/formulas, rebuild and run the offline verification script.
4. Record runtime, platform, preset, fixture coverage and failures in verification.md.
   A successful load alone does not establish accuracy. Keep verification
   claims separate from contributor-controlled model settings.

The four JSON fixtures and adapted algorithms originate in CathalByrneGit/ocrkit
commit 34b434e494cdd8d94d42962a9d804d130d804cd0, layout/pleias (MIT, see LICENSE).
line.png is a generated DejaVu Sans sample reading Invoice 12345.
Weights remain upstream.

## Full-page detection

The paddle-page-v1 profile adds a detector artifact with its own required
repository and revision. These override the formula source for that file
only. Reuse paddle-ctc-v1 for line crops. Render PDFs at 150 DPI. Resize
to a maximum side of 1280 and round dimensions to multiples of 32. Normalise
BGR channels by means (0.485,0.456,0.406) and SDs (0.229,0.224,0.225).
Group 8-connected pixels above 0.3. Keep boxes at least 3 by 3 with mean
score at least 0.5. Expand by 1.5 times area divided by perimeter and clip
to page bounds. The preset threshold applies to recognition review only.

Invoice fixtures come from models/testdata/review in the same OCRKit
commit and under the same MIT licence as the Pleias fixtures.

## Pleias reference and native profiles

reference/pleias.json locks macrox's PleIAs/Pleias-OCR revision, original
manifest defaults and SHA-256 digests of the 60 upstream files under
onnx/ and pleias_ocr/. It is a development reference, outside the executable
formula directory. Model weights and upstream Python source stay upstream.

These profiles use fixed artifact sets, keyed by filename stem. The R
runtime requires the package's pinned source and hashes. The threshold is
for review only. All are experimental.

| Pipeline | Input | Result |
|---|---|---|
| pleias-printed-v1 | Image or rendered PDF | OCRKit printed text, layout, Markdown and cells |
| pleias-linenet-v1 | Image or rendered PDF | Latin handwriting lines from LineNet boxes |
| pleias-hw-v1 | Prepared 64 px high crop | Latin CTC transcription |
| pleias-math-v1 | Prepared 96 px high crop | Greedy Math1D v2 text, token IDs and confidence |
| pleias-auto-v1 | Image or rendered PDF | Printed results plus second-pass specialist suggestions |

The auto profile includes the complete upstream ONNX file set. The execution
order differs. The R client reroutes upright printed lines and shows
specialist alternatives, preserving the initial Markdown and layout.
The original Python result remains the target for future parity work.

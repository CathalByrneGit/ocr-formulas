# OCR formulas

A language-independent catalogue of immutable model inputs and named operations.
This repository is the source of truth for which models exist, which files
they use and how they run. Runtimes read it:

| Runtime | Language | Reads | Pipelines |
|---|---|---|---|
| [ocrformulas](https://github.com/CathalByrneGit/ocrformulas) | R, on onnxr | a bundled snapshot of formulas/ | paddle-page-v1, paddle-ctc-v1, rel2-lines-v1, pleias-linenet-v1, pleias-hw-v1, pleias-math-v1 |
| [OCRKit](https://github.com/CathalByrneGit/ocrkit) | Go, on goonnx | a built-in snapshot, or this repository at a commit via `ocrkit models update` | paddle-page-v1; its own Go ports of the whole-document profiles below |

No runtime offers pleias-printed-v1 or pleias-auto-v1 at present. OCRKit's
layout/pleias package implements the printed engine but does not read
these formulas yet; ocrformulas used to reach it through a Go bridge and
dropped it in 0.1.5 to stay pure R.

A formula ID means the same files and the same pipeline in every runtime,
so two runtimes reading one formula return the same lines. All formulas are
experimental.

## Contract

Read formulas/<id>.json as UTF-8. Reject duplicate keys, unknown fields
and unsupported schema versions. A runtime lists only formulas whose pipeline
it implements, and refuses to load any other. IDs and preset names
match [a-z][a-z0-9-]*. Version is a numeric major.minor.patch. Each preset
has one threshold strictly between zero and one. Require default.
The license describes model assets. Check upstream terms before redistribution.
Fetch each artifact from https://huggingface.co/{repository}/resolve/{revision}/{path}
with a full Git commit and verify the SHA-256 before use. Configuration
contains data only. Never evaluate scripts or dynamically import operations.

Schema 1 has the fields schema, id, version, license, repository, revision,
pipeline, artifacts and presets. Schema 2 adds two optional parts:

* display: strings shown to people, family (required) and any of variant,
  languages and note. Display text never changes behaviour.
* size: on any artifact, its length in bytes, checked along with the hash.

Runtimes accept both schemas.

The R runtime also supports [schema 3 recipes](recipes/README.md) from version 1.0. These live outside formulas/ so older clients can continue reading that directory.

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
  Collapse repeated argmax indices (first maximum on ties) before removing
  blank zero. Confidence is the mean probability of the kept indices, zero
  when none. Reject lines wider than 3200 after resizing. Flag confidence
  below threshold. The alphabet is blank, the config's classes, then space.
  The config is a PaddleOCR inference.yml or dictionary .txt. In the .yml,
  classes are the "  - " entries after the single character_dict: line, with
  one layer of single quotes removed and '' read as '. In the .txt, each line
  is one class, kept as written, ignoring one trailing newline and carriage
  returns. A class may be several code points, such as a flag emoji.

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
5. Runtimes keep machine-readable claims in verification/<runtime>.json:
   per formula ID, the reviewed version, the date, the review score ("N/M"
   expected strings found, or null when not scored) and a note. OCRKit only
   offers formulas listed in verification/ocrkit.json at their current version.

The four JSON fixtures and adapted algorithms originate in CathalByrneGit/ocrkit
commit 34b434e494cdd8d94d42962a9d804d130d804cd0, layout/pleias (MIT, see LICENSE).
line.png is a generated DejaVu Sans sample reading Invoice 12345.
Weights remain upstream.

## Full-page detection

The paddle-page-v1 profile adds a detector artifact with its own required
repository and revision. These override the formula source for that file
only. Reuse paddle-ctc-v1 for line crops. Render PDFs at 150 DPI.
Coordinates below count pixels from zero, with exclusive right and bottom
edges. Rounding is to the nearest integer, halves to even.

1. Scale = min(1, 1280 / longest side). Each detector dimension is
   max(32, 32 * round(side * scale / 32)). Sample nearest pixels: output
   index i reads input floor((i + 0.5) * input / output).
2. Feed BGR values in [0,1], less means (0.485,0.456,0.406), divided by
   SDs (0.229,0.224,0.225), as NCHW. Use output channel 0 as probability.
3. Find 8-connected components of probability above 0.3. For each, take its
   bounding box [x0,x1) by [y0,y1) on the map, w by h. Drop it if w or h is
   under 3, or if mean probability over the whole box is under 0.5.
4. Pad = 1.5 * w * h / (2 * (w + h)). The box (x0 - pad, y0 - pad,
   x1 + pad, y1 + pad) is scaled by page width over map width and page
   height over map height, rounded, and clipped to the page.
5. Read each crop with paddle-ctc-v1.
6. Order lines by vertical centre. A line starts a new row when its centre
   is more than 0.45 times its height below the first centre of the
   current row. Equal centres keep the row. Within rows, order by left
   edge, then top, right and bottom edges.

The preset threshold applies to recognition review only.
Runtimes may expose the numbers in steps 1, 3 and 4 as settings; their
defaults are the values above, and changing one leaves the pipeline.

Invoice fixtures come from models/testdata/review in the same OCRKit
commit and under the same MIT licence as the Pleias fixtures.

## Pleias reference and native profiles

reference/pleias.json locks macrox's PleIAs/Pleias-OCR revision, original
manifest defaults and SHA-256 digests of the 60 upstream files under
onnx/ and pleias_ocr/. It is a development reference, outside the executable
formula directory. Model weights and upstream Python source stay upstream.

These profiles use fixed artifact sets, keyed by filename stem. A runtime
requires its own pinned copy of the formula's files and hashes. The
threshold is for review only. All are experimental.

| Pipeline | Input | Result |
|---|---|---|
| pleias-printed-v1 | Image or rendered PDF | OCRKit printed text, layout, Markdown and cells |
| pleias-linenet-v1 | Image or rendered PDF | Latin handwriting lines from LineNet boxes |
| pleias-hw-v1 | Prepared 64 px high crop | Latin CTC transcription |
| pleias-math-v1 | Prepared 96 px high crop | Greedy Math1D v2 text, token IDs and confidence |
| pleias-auto-v1 | Image or rendered PDF | Printed results plus second-pass specialist suggestions |

The auto profile includes the complete upstream ONNX file set. Its last
implementation, ocrformulas 0.1.4, rerouted upright printed lines and showed
specialist alternatives, preserving the initial Markdown and layout. The
original Python result remains the target for future parity work.

## Using a formula from R

See the [R usage guide](r-usage.md) for model inputs, outputs, examples and verification.

Pass the local JSON path to ocrformulas::ocr_install() and
ocrformulas::ocr_read(model = ...), or point the ocrformulas.catalogue
option at this repository's formulas directory and use an ID. The
catalogue owns the artifact revisions, digests and presets. R implements
each supported pipeline and checks that the formula supplies its required
artifact roles. Verify new artifact combinations before marking them reviewed.

## Additional OCR pipelines

See [OCR pipeline trials](model-trials.md) for tested runtimes, pinned bundles and known gaps.

## Investigating a model

Use the [OCR model to formula skill](.agents/skills/ocr-model-to-formula/SKILL.md) to trace upstream inference code, define artifact roles, and verify a runnable formula.

## Whole-document formulas

See [Myna document OCR](pipelines/myna-document.json) for the full pipeline contract and [model trials](model-trials.md#myna-whole-document-profile) for its verified upstream adapter.

The catalogue also contains whole-document profiles for
[Pleias-OCR](pipelines/pleias-document.json),
[Pleias-OCR-Extended](pipelines/pleias-extended-document.json), and
[OCRia-nano](pipelines/ocria-nano-document.json). See
[verification and adapter commands](model-trials.md#whole-document-pleias-and-ocria-profiles).

OCRKit runs all four with `-model <profile id>`; what was compared with the
upstream code is in [verification.md](verification.md). Its file lists are
copies of the artifact locks in reference/.

## Structured extraction

See [extraction schemas](extraction/README.md) to turn OCR results into typed R records and line items.

# OCR pipeline trials

| Model | Runtime and result |
|---|---|
| Myna OCR | Full page ran offline with Python `myna-ocr==1.0.0` and ONNX Runtime 1.32.0 on CPU. The synthetic invoice yielded HTML with a four-column table, the correct invoice ID and both item descriptions. The second quantity was blank. |
| OCRia-nano | The model card documents LiteParse 2.23 or later as the full runtime. The ONNX inventory is pinned in the reference lock. Inference is untested. The custom licence sets revenue, funding and competing-service conditions. Confirm your use is permitted before downloading weights. |
| Pleias-OCR | The full upstream Python CPU pipeline at the revision in [the reference lock](reference/pleias.json) extracted one 3-by-4 table on the invoice. The current snapshot's maths and Latin handwriting line components also ran offline through ocrformulas. |
| Pleias-OCR-Extended | Maths and Latin handwriting line components ran offline through ocrformulas. Extended multilingual handwriting, historical scripts, music and full-page routing remain untested. |

## Myna

Use [the reference lock](reference/myna-ocr.json) to download the listed
files from its exact revision, preserving filenames and verifying SHA-256.
Then run this smoke test from the catalogue root with the pinned Python
package installed.

```python
from myna_ocr import Converter

converter = Converter("myna-models", threads=1)
for _, page in converter.convert("fixtures/invoices/invoice.png"):
    assert "INV-2026-0042" in page.html
    assert "Steel bracket" in page.html
    assert "<table>" in page.html
```

The lock records the tested release bundle and its optional resources. Myna uses its own preprocessing,
recognition and layout runtime. A reference lock is outside the R formula
registry and cannot be passed to ocr_read().

## Pleias components

```r
library(ocrformulas)
formula <- "formulas/pleias-extended-math-line.json"
ocr_install(formula)
result <- ocr_read("fixtures/pleias/math.png", formula, offline = TRUE)
stopifnot(result$text == "$$x+2=42$$")
```

The two maths formulas returned the same equation. The Latin handwriting
formulas returned `Invoice 12345` on the same prepared **printed** crop
used in previous decoder tests. The test checks decoder compatibility.
The four formulas use the artifact pins in their own JSON files and can
run through the R engine without changing its bundled catalogue.

## OCRia-nano

See the [ONNX inventory](reference/ocria-nano.json), [upstream instructions](https://huggingface.co/llamaindex/OCRia-nano) and [licence for the pinned revision](https://huggingface.co/llamaindex/OCRia-nano/blob/10a92129ae8185c0b46404e72b6130b127465824/LICENSE).

## Source-traced line formulas

These formula contracts describe image inputs, artifact roles, and decoding.
The same JSON can be read by either language. Runtime support is checked
separately.

| Formula | Source and input contract | Verification |
|---|---|---|
| `myna-latin-greedy-line` | Myna 1.0.0, `crop.py::crop_box` and `recognize.py::Recognizer._run`. Supply 32-pixel-high prepared grayscale ink, zero for background, values in [0,1]. Right-pad with zeros to a multiple of eight. Pass NCHW float32 ink as `x` and the unpadded width as int64 `widths`. Collapse adjacent repeats and remove blank IDs within `lengths`. Map IDs through `meta.json` and average the emitted confidence values. Scope is ASCII, without lexicon or script repairs. | R matched upstream text, including a stray trailing bar, and confidence within 0.00001 on the prepared fixture. The Go probe reached model loading. Its pinned goonnx reported missing GatherElements, NonZero, Pad, ScatterElements, ScatterND, TopK and com.microsoft::Attention support. |
| `pleias-printed-line`, `pleias-extended-printed-line` | Pleias `rec.py::_make_batch`, `TextRecognizer._run_rec` and `ctc_greedy`. Supply a prepared 64-pixel-high grayscale line with dark text on a light background. Invert pixels, right-pad with zero ink to a multiple of four, and pass the unpadded width. Select `base` from the vocabulary. Decode valid `lg` frames up to `ln`, collapsing repeats and dropping the blank and empty classes. Average maximum softmax probabilities across valid frames. | R matched `Invoice 12345` and confidence within 0.00001 for both bundles. This specific formula path has not been run in Go. |

The Myna ink fixture comes from the existing line fixture passed through
Myna 1.0.0 `crop_box` and stored as 8-bit grayscale. The reference decoder ran
on those same stored pixels. For R, install the three formulas and run
`source("tools/verify-line-formulas.R")` from the catalogue root.

### OCRia source trace

LiteParse commit `1d7542d827d0adf7c20c2babce4a5ff7703324a8` implements
OCRia under `crates/liteparse/src/ocr/ocria`. The engine in `mod.rs` loads
model sessions and invokes detector and recogniser stages. `det.rs` handles
quad detection and merging, `page.rs` crops quads, and `rec.rs` resizes the
crop, normalises grayscale to [-1,1], pads with white (+1), and feeds an
NCHW tensor. The decoder uses `ids` and `conf` frames up to unpadded width
divided by model stride, collapses repeats and blanks, then maps the charset
and computes word extents. This differs from Myna's zero-ink padding and
explicit width input. The pinned OCRia inventory is still a reference entry.
No OCRia weights were run in this pass.

## Myna whole-document profile

The [Myna document formula](pipelines/myna-document.json) describes page
ingestion, orientation, detection, routed recognition, maths, layout and
HTML output. It pins the Python implementation separately from the weight
revision. The [artifact lock](reference/myna-ocr.json) now includes the
released lexicons, language model and inline maths gate. These files can
change which paths the upstream converter runs.

With Python 3.12 and `myna-ocr==1.0.0` installed, use a dedicated directory
containing exactly the locked files. Fetch each file from
`https://huggingface.co/<repository>/resolve/<revision>/<filename>`
using the repository and revision in the lock. From the catalogue root:

```sh
python tools/run-myna-pipeline.py pipelines/myna-document.json myna-models fixtures/invoices/invoice.png
```

The adapter verifies the local files, clears MYNA overrides before import,
then calls the converter using the formula defaults. It returns JSON
containing zero-based page indices and HTML. The stage descriptions document
the pipeline. The upstream converter schedules the stages and chooses the
conditional branches. This profile is separate from the R component registry
until a native engine implements the full contract.

The locked profile reproduced the upstream HTML exactly on the synthetic
invoice PNG. It captured the invoice ID and both descriptions, with the
second quantity still blank. The same profile also ran on an image-only PDF
made from that fixture. Neither case establishes specialist-stage accuracy.

## Whole-document Pleias and OCRia profiles

| Profile | Implementation | Verification |
|---|---|---|
| [Pleias-OCR](pipelines/pleias-document.json) | Pinned upstream Python snapshot at the macrox reference revision | On the invoice PNG, recovered the invoice ID and item description and returned one 3 × 4 table in structured JSON. |
| [Pleias-OCR-Extended](pipelines/pleias-extended-document.json) | Pinned upstream Python snapshot with standalone ONNX files | Passed the same invoice checks. The profile includes the multilingual handwriting models. It omits the external Engram language pack and does not invoke the separate historical OCR or music OMR entry points. |
| [OCRia-nano](pipelines/ocria-nano-document.json) | LiteParse 2.26.0 CLI contract at source revision `1d7542d827d0adf7c20c2babce4a5ff7703324a8` | Matched artifact sizes and available LFS digests against upstream metadata. Inference is untested with this adapter. |

The Pleias runner uses the repository and revision from each formula's lock.
Prepare a local directory containing exactly the locked `onnx/` and
`pleias_ocr/` files and install the upstream Python dependencies. Run from
the catalogue root:

```sh
python tools/run-pleias-pipeline.py pipelines/pleias-document.json core-snapshot fixtures/invoices/invoice.png
python tools/run-pleias-pipeline.py pipelines/pleias-extended-document.json extended-snapshot fixtures/invoices/invoice.png
```

The runner validates source and model digests and returns Markdown and
structured JSON. These profiles take a page image. PDF rendering is outside
the Pleias image entry point.

OCRia's runner uses a preinstalled LiteParse executable and an existing
licensed bundle under `models-root/ocria-nano`. Provide ONNX Runtime through
LiteParse's runtime directory or `ORT_DYLIB_PATH`. Review the model licence
before obtaining the weights. The runner never downloads them.

```sh
python tools/run-ocria-pipeline.py pipelines/ocria-nano-document.json models-root report.pdf
```

These contracts are shared data for future R and Go implementations. This
verification covers the upstream adapters shown above.

## Native Pleias upright page

The [upright-page formula](formulas/pleias-upright-page.json) runs onnxr
from R. DetFast uses the manifest's first-pass canvas and detection
threshold. The R implementation uses bilinear image scaling, axis-aligned
distance-decoded boxes and padded rectangular crops. It reads all crops
with the base printed recogniser and groups the resulting lines with rel2
geometry and glyph features. The formula threshold controls recognition
review flags.

All twelve cells on the invoice fixture matched the upstream table text,
rows and columns on both the original PNG and an image-only PDF created
from it. Run `source("tools/verify-pleias-upright.R")` from the catalogue root
after installing the formula's artifacts. This checks the table, not full
document parity. Orientation, quad crops, adaptive detection, script routing,
handwriting, maths, region layout and Markdown generation are outside this
initial profile. Go support has not been tested for this profile.

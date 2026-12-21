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

The lock records the tested bundle. Myna uses its own preprocessing,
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

# Schema 3 recipes for ocrformulas 1.0

These examples live outside formulas/ to maintain compatibility with older
runtimes. Use ocrformulas 1.0 or later. Run tools/recipe-demo.R and
tools/verify-document.R from that package with the recipes cached. Each recipe copies the pins and
presets of its reference formula. Check parity whenever updating pins.

Schema 3 uses schema 2 metadata, pipeline recipe-v1 and a required steps
array of 1–8 operations. For line recipes use network and config artifacts.
Start line recognition with RGB pixels in [0,1] and end with a line. Each operation consumes
the preceding output. Validate all operations before fetching artifacts.
Only built-in operations are allowed. Never evaluate code from a formula.

| Operation | Input → output | Contract |
|---|---|---|
| resize-nearest | RGB → RGB | Sample pixel centres at height, round proportional width up, enforce max_width |
| pack-nchw | RGB → tensor | Reorder channels (rgb or bgr), multiply by scale, add offset, zero pad on right to min_width |
| onnx-single | tensor → probabilities | Run model with one input, expect [1,time,class] |
| ctc-greedy | probabilities → line | Prepend blank to dictionary, optionally append space, collapse repeats and omit blanks |
| pack-ink | RGB → widths | Require grayscale ink of given height and width 8–4096, pad right to multiple and preserve original width |
| onnx-widths | widths → IDs | Run model with x and widths, return ids, lengths and conf |
| decode-ids | IDs → line | Read JSON vocabulary from dictionary, collapse repeats, omit blank and emit printable ASCII |

Both decoders average retained probabilities (zero for empty output) and flag
scores below the preset threshold. Image dimensions in steps are integers
1–4096 and the padding multiple is 1–64. Use network for model and config
for dictionary. Compare english-line against ppocr-v5-english-line and
ink-line against myna-latin-greedy-line.

## Additional supported sequences

| Recipe | Operations | Input and output |
|---|---|---|
| english-page | detect-db → map-crops | RGB, PNG or PDF to lines with pixel coordinates |
| equation-line | encode-math1d → greedy-kv → decode-math1d | 96-pixel high line, width 16–2048, to equation, tokens and review flag |
| table-layout | rel2-layout → optional resolve-headers | Positioned text or embedded PDF to table groups |
| english-document | prefer-embedded → detect-db → map-crops → rel2-layout → resolve-headers | Mixed pages to lines and tables |

The order and fields of these sequences are checked before model downloads.
Use the JSON examples as exact templates. Each operation has a fixed tensor
contract. Models with other tensor interfaces require new built-in operations.

* detect-db uses a separately pinned detector (repository and revision required).
  max_side is an integer from 32 to 4096. The detector uses BGR input rounded
  to multiples of 32 and DB probability maps.
* map-crops runs its nested line steps once per detected region. No recursion
  or arbitrary code is permitted. Crops must satisfy the line input contract.
* encode-math1d uses math1d_v2_enc. greedy-kv carries decoder key and value
  tensors until EOS or the lower of max_tokens (1–4096) and the model limit.
  It uses math1d_v2_dec_step_kv and math1d_v2_config. decode-math1d uses
  math1d_v2_vocab and flags unfinished output.
* Standalone rel2-layout uses network and glyphs and the preset threshold.
  resolve-headers infers a limited two-tier header structure.
* prefer-embedded uses PDF words when their trimmed character count reaches
  min_chars (positive integer). Other pages go through detection and mapping.
  Rotation or deskew forces raster processing. In this combined recipe, layout
  and glyphs have independent repository and revision pins. The layout step
  has its own threshold strictly between zero and one. The preset applies to
  recognition. English recognition uses Apache-2.0 assets and layout uses MIT
  assets. Coordinate units are points for embedded words and pixels for OCR.

## Reproduce

From the catalogue root with ocrformulas 1.0 and ONNX Runtime installed.

```r
library(ocrformulas)
for (file in list.files("recipes", "[.]json$", full.names = TRUE)) ocr_install(file)
doc <- ocr_read("fixtures/invoices/invoice.png",
                "recipes/english-document.json", offline = TRUE)
ocr_text(doc)
ocr_tables(doc, format = "wide")
```

The whole-document profiles in pipelines/ remain separate reference material.
These recipes do not claim parity with their full upstream engines.

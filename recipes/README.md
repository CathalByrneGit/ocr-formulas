# Experimental schema 3 line recipes

These examples live outside formulas/ to maintain compatibility with older
runtimes. Use the ocrformulas design/recipes branch. Run tools/recipe-demo.R
from that package with both models cached. Each recipe copies the pins and
presets of its reference formula. Check parity whenever updating pins.

Schema 3 uses schema 2 metadata, exactly two artifact roles (network and
config), pipeline recipe-v1 and a required steps array of 1–8 operations.
Start with RGB pixels in [0,1] and end with a line. Each operation consumes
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

Page detection, crop mapping, stateful math and layout are future work.
The stage descriptions in pipelines/ remain reference material.

# Running catalogue formulas in R

## Digital PDF tables

Run these examples from the root of this catalogue checkout after installing
[the R engine](https://github.com/CathalByrneGit/ocrformulas#quick-start).

```r
library(ocrformulas)
options(ocrformulas.catalogue = "formulas")
ocr_install("pleias-tables")
ocr_install("ppocr-v5-english-line")
```

Supply a local PDF and adjust the page number.

```r
doc <- ocr_read("AIM_Stats_Report_060525.pdf", pages=8, offline=TRUE)
lines <- ocr_tables(doc)[[1]]
# A simple rectangular table with one line per cell
stopifnot(all(table(lines$row,lines$column)==1))
grid <- matrix(lines$text[order(lines$row,lines$column)],
               ncol=max(lines$column),byrow=TRUE)
print(grid)

ocr_read("fixtures/line.png", "ppocr-v5-english-line",
         preset="strict", offline=TRUE)$text
```

Pleias accepts a digital PDF or a data frame of text, x0, y0, x1, y1
with width and height in the same units. Coordinates increase right and down.
Each output line retains its box, one-based row, column and cell groups,
header flag and zero-based span classes. Group IDs follow model traversal.
Multiple lines may occupy a cell. Check spans before flattening. Blank or
image-only PDF pages warn and return no tables. Limit 2048 lines per page.
PDF word clustering is heuristic. The 16 image features are zero-filled.

The Paddle line model accepts a single horizontal line crop as PNG or numeric pixels in
[0,1]. It returns text, mean selected CTC probability and a review flag.
The probability is uncalibrated. Use a page formula for detection.
The strict preset raises the review threshold. For Pleias it raises the
grouping threshold. See ocr_info() for the actual settings.

## Two-tier headers

The R reader separates a collapsed first header row when distinct parent
cells sit above and within 20% of the midpoint (relative to column spacing)
of two adjacent child labels. It reports row_span and column_span in grid
units, including standalone labels spanning both tiers. A value of one is
the default when no such pattern is resolved. These fields do not cover
arbitrary merged cells. Raw model span classes remain unchanged.

## Full-page OCR

```r
ocr_install("ppocr-v5-english")
doc <- ocr_read("scanned.pdf", "ppocr-v5-english", pages=1:2, offline=TRUE)
p <- doc$pages[[1]]
p$lines
subset(p$lines, review)

# Optional table grouping with the separately installed Pleias model
if (nrow(p$lines)) {
  layout <- ocr_read(p$lines, model = "pleias-tables", width=p$width, height=p$height, offline=TRUE)
  print(ocr_tables(layout))
}
```

The page model also accepts a PNG or numeric image without pages. PDFs
render at 150 DPI. Boxes use zero-based pixel edges from the top left,
with exclusive right and bottom edges. Each page contains its pixel width,
height, page number and recognised lines. The review flag uses the recognition
threshold. Strict increases it to 0.9. Empty pages yield zero lines.
The detector uses axis-aligned crops and approximate row ordering. Use
upright scans. Dense pages, rotation and complex columns can reduce accuracy.

## Pleias line readers and handwriting pages

Two line readers take one line each. Prepare grayscale crops
before calling ocr_read. The maths reader expects a 96-pixel high line
(width 16–2048), the Latin handwriting reader a padded 64-pixel high line
(width 8–4096). Neither performs page segmentation or formula selection.

```r
ocr_install("pleias-math-line")
ocr_read("equation.png", "pleias-math-line", offline=TRUE)$text
ocr_install("pleias-handwriting-line")
ocr_read("handwriting.png", "pleias-handwriting-line", offline=TRUE)$text
```

After installing `pleias-handwriting`, `ocr_read(input, "pleias-handwriting")` reads a page with LineNet and the
Latin handwriting reader. Test real manuscripts before relying on it.

## Verification

From the ocrformulas repository root, run `source("tools/compare-pleias.R")` after installing the package and caching the models. Keep this catalogue checked out alongside the engine. Regenerate
them for review with python tools/pleias_reference.py SNAPSHOT OUTPUT using
the trusted upstream Python checkout, NumPy, OpenCV, Pillow and ONNX Runtime.
The script checks snapshot files against the catalogue's reference lock.

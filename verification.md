# Verification report for 0.1.0

Linux x86-64, R 4.5.0, onnxr 0.1.2, ONNX Runtime CPU 1.25.1, default preset.
Both downloads passed SHA-256 checks. Offline execution passed.

| OCRKit case | Max absolute error, 10 outputs with saved inputs | Text-only table count | Text-only line, row and column groups match |
|---|---:|---:|---|
| borderless | 0.000399 | 1 | yes |
| multiline | 0.000238 | 1 | yes |
| spanning | 0.000324 | 1 | no |
| two | 0.000171 | 2 | yes |

Computed geometry, text and glyph features agreed within 0.000001.
With saved full features all four matched table membership, row, column,
cell, header and span classes. The public text-only pipeline omits visual
features. Final merged cell reconstruction has not been validated.

AIM_Stats_Report_060525.pdf page 8 yielded 14 rows including header and
total, four columns and 56 occupied positions. Total was 2,339,250.
Manual smoke test only. The report is in macrox.

Paddle recognised Invoice 12345 exactly on line.png. Mean selected probability
was 0.974. This single synthetic example does not measure general accuracy.
Neither pipeline has been verified on other platforms or the strict preset.

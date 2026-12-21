# Run from the catalogue root with the three formulas cached.
for (id in c("myna-latin-greedy-line", "pleias-printed-line",
             "pleias-extended-printed-line")) {
  myna <- startsWith(id, "myna")
  img <- if (myna) "fixtures/myna-ink.png" else "fixtures/pleias/hw.png"
  expected <- if (myna) jsonlite::read_json("fixtures/myna-ink.json") else
    list(text="Invoice 12345", confidence=0.9777618646621704)
  result <- ocrformulas::ocr_read(img, file.path("formulas", paste0(id, ".json")),
                                  offline=TRUE)
  stopifnot(identical(result$text, expected$text),
            abs(result$confidence - expected$confidence) < 1e-5)
  message(id, " matched upstream text and confidence")
}

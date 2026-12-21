# Run from the catalogue root after installing the formula's artifacts.
library(ocrformulas)
formula <- "formulas/pleias-upright-page.json"
fixture <- "fixtures/invoices/invoice.png"
expected <- jsonlite::read_json("fixtures/pleias/invoice.json")$elements
expected <- Filter(function(e) identical(e$type,"table"),expected)[[1L]]$cells

verify <- function(result) {
  tables <- ocr_tables(result)
  stopifnot(length(tables)==1L)
  tab <- tables[[1L]]
  ordered <- tab[order(tab$row,tab$column),]
  stopifnot(nrow(ordered)==length(expected),
            identical(ordered$text,vapply(expected,function(c) c$text,character(1))),
            all(ordered$row==vapply(expected,function(c) c$row+1L,integer(1))),
            all(ordered$column==vapply(expected,function(c) c$col+1L,integer(1))))
}

verify(ocr_read(fixture,formula,offline=TRUE))
scan <- tempfile(fileext=".pdf")
grDevices::pdf(scan,width=6,height=1100/150)
grid::grid.raster(png::readPNG(fixture),width=1,height=1)
grDevices::dev.off()
stopifnot(!nzchar(trimws(pdftools::pdf_text(scan))))
verify(ocr_read(scan,formula,pages=1,offline=TRUE))
unlink(scan)

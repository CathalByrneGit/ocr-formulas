# Extraction schemas

Use [invoice.json](invoice.json) with ocrformulas 1.1 or later.
From this catalogue root, with the two auto models installed, run

```r
library(ocrformulas)
bill <- ocr_extract("fixtures/invoices/invoice.png", "extraction/invoice.json", offline = TRUE)
bill$items
subset(ocr_evidence(bill), review)
```

The schema describes fields after recognition. It contains no executable R
or model references. A named object uses properties. An array uses items.
Scalar fields support literal label aliases, inline/right/below positioning,
regex validation, numeric bounds, date formats and optional values.
Missing or ambiguous totals stay missing. “Bill to” is a customer label.

The example uses day/month/year dates and a decimal point. It expects two
items and a total of 203.57 for invoice.png. For nested.png it expects three
items, a total of 183.40 and absent VAT. Inspect the positional alignment
flags on that document before using its item values.

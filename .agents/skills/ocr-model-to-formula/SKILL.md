---
name: ocr-model-to-formula
description: Investigate an OCR model from its upstream inference source and turn a verified pipeline or reusable component into an ocr-formulas catalogue entry. Use when asked to check out, compare, port, or catalogue an OCR model.
---

# Trace the model from source

1. Find the official runtime repository through the model card, package
   metadata, or upstream links. Search for the actual CLI or library entry
   point and follow its calls. For Myna trace the myna_ocr package, for
   OCRia-nano trace LiteParse, and for Pleias trace the pleias_ocr package
   matching the model snapshot. Pin the code commit or package version
   separately from the weights revision. Read the upstream licence.
2. Trace the default path and the branches that the requested mode enables.
   Record source paths and symbols for model selection, preprocessing,
   tensor names, shapes, layouts and dtypes, intermediate representations,
   routing thresholds, decoding, layout assembly, and output coordinates.
   Track ancillary config, vocabularies, embeddings, and runtime dependencies.
   Where a model card and the implementation differ, verify the implemented
   behavior at the pinned revision.
3. Compare the trace with the installed runtime's registered pipelines
   and their artifact roles. Reuse an existing pipeline only when its input,
   outputs, preprocessing and decoder agree. Put revision pins, checksums,
   presets and supported parameter choices in the catalogue. Implement novel
   operations in the appropriate engine. Keep formulas declarative.
4. If the full pipeline needs new runtime operations, look for a useful
   component with a defined input and output. A detector graph accepting a
   tensor is a graph smoke test. To qualify as a runnable detector formula,
   demonstrate image preparation and decoded regions as well.
5. Establish a reference using the pinned upstream code and a redistributable
   fixture. Test the candidate through the consumer's public API with the
   actual JSON file, cached artifacts and offline inference. Compare relevant
   intermediate outputs and final text, boxes, order or cells. Record exact
   matches, tolerances, disagreements, and any untested modes.
6. Add runnable definitions to `formulas/` following the catalogue contract.
   Put source notes, unimplemented stage mappings and inventory-only entries
   under `reference/` or in the model trials guide. Record the licence, code
   version, model revision, tested runtime, fixtures, and reproduction commands
   with the verification result. A successful upstream run establishes that
   upstream runtime's coverage. Verify native R separately.

Read the catalogue README and existing entries before editing. Keep model
weights and upstream code at their source. Update the engine and catalogue
together when a formula needs new execution support, and distinguish which
changes are ready for release.

## Whole-document pipelines

- Prefer an end-to-end upstream baseline when the request covers a complete
  model. Trace the document entry point through final serialisation and
  map branch points, including the PDF text layer, image OCR, optional
  stages, and reading order. Stage descriptions show responsibilities;
  they need not imply a linear execution order.
- Check feature activation by file presence and environment switches.
  Lock optional files needed for the baseline, including language
  resources and gates. Record which settings the adapter fixes and which
  fall back to upstream defaults. Verify the exact bundle before execution.
- Describe the pipeline in a language-neutral contract under `pipelines/`.
  Keep executable adapters separate. An adapter should select a known
  implementation through explicit dispatch. Do not execute arbitrary
  commands or import names from catalogue data.
- Exercise the contract through the adapter using the same fixture as the
  upstream baseline. Label runtime compatibility separately. A verified
  upstream adapter can serve as the reference for an R or Go port.

- Bundle scope matters for large model variants. Declare which optional
  packs and separate entry points the profile covers. Capture upstream
  package pins when available and cross-check them against model metadata.
  Keep a source-traced contract with an untested status when a runtime,
  licensed artifact, or suitable fixture is unavailable.

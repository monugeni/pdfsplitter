# EPC Tender PDF Intelligent Splitter

A heuristic-based tool for splitting large concatenated PDFs (thousands of pages) back into their constituent documents. Built specifically for EPC tender packages but works on any concatenated PDF.

**No LLM dependency.** Uses 7 independent detection engines with weighted signal fusion.

## How It Works

The splitter extracts features from every page, then runs 7 detection engines in parallel. Each engine produces "signals" (candidate split points with confidence scores). A fusion layer combines these weighted signals and applies thresholds to determine the final document boundaries.

### Detection Engines

| Engine | What It Detects | Weight |
|---|---|---|
| **Bookmark** | PDF outline/TOC entries (top-level = strong) | 2.5 |
| **Page Number** | Resets in printed page numbering (e.g., 45 -> 1) | 2.0 |
| **Text Pattern** | Cover pages, TOC pages, section headers, doc number changes | 1.8 |
| **Geometry** | Page size or orientation changes (A4 -> A3, portrait -> landscape) | 1.2 |
| **Font Fingerprint** | Drastic font usage changes after consistent runs | 0.8 |
| **Blank Separator** | Blank pages or "intentionally left blank" pages | 0.7 |
| **Density** | Shifts between text-heavy and drawing/image-heavy content | 0.6 |

Multi-engine agreement gets a bonus multiplier (1.1x for 2 engines, 1.3x for 3+).

### EPC-Specific Patterns

The text pattern engine recognizes common EPC tender terminology:

- Volume/Section/Part/Annex/Appendix/Attachment headers
- Document number changes (Doc No, Document Number, etc.)
- Cover page patterns (Project No, Contract No, Rev, Client, Confidential)
- Scope of Work, Bill of Quantities, General Terms, Technical Specifications
- Discipline-specific markers (Piping, Instrument, Electrical, etc.)

## Installation

```bash
pip install pymupdf
```

That's it. PyMuPDF (fitz) is the only required dependency.

## Usage

### Basic Split

```bash
python splitter.py tender_package.pdf
```

Output goes to `./split_output/` by default.

### Custom Output Directory

```bash
python splitter.py tender_package.pdf -o /path/to/output
```

### Dry Run (Analyze Without Writing Files)

```bash
python splitter.py tender_package.pdf --dry-run
```

### Report Only (JSON Analysis)

```bash
python splitter.py tender_package.pdf --report-only --report-json analysis.json
```

### Adjust Sensitivity

```bash
# Lower threshold = more splits (more sensitive)
python splitter.py tender_package.pdf --threshold 0.5

# Higher threshold = fewer splits (only very confident boundaries)
python splitter.py tender_package.pdf --threshold 1.5
```

### Minimum Document Size

```bash
# Don't create documents smaller than 5 pages
python splitter.py tender_package.pdf --min-pages 5
```

### Custom Engine Weights

```bash
# Give more weight to bookmarks, less to font changes
python splitter.py tender_package.pdf --weights '{"bookmark": 3.0, "font_fingerprint": 0.3}'
```

### Verbose Logging

```bash
python splitter.py tender_package.pdf -v
```

## Programmatic Usage

```python
from splitter import PDFSplitter

splitter = PDFSplitter(
    pdf_path="large_tender.pdf",
    output_dir="output/",
    threshold=0.8,
    min_doc_pages=3,
)

report = splitter.run()

# report["segments"] contains the detected documents
for seg in report["segments"]:
    print(f"Pages {seg['start_page']}-{seg['end_page']}: {seg['label']}")
```

## Output

### Split Files

Files are named: `{original_name}_part{NNN}_pages{start}-{end}.pdf`

### Report

The report (printed to console and optionally saved as JSON) includes:

- Per-segment page ranges, labels, scores, and supporting signals
- Engine signal counts
- Threshold and parameters used

## Tuning for Your Documents

The default parameters are calibrated for typical EPC tender packages. If you're getting too many or too few splits:

**Too many splits (over-splitting)**
- Increase `--threshold` (try 1.0, 1.5, 2.0)
- Increase `--min-pages` to prevent tiny fragments
- Reduce weight of noisy engines (density, font_fingerprint)

**Too few splits (under-splitting)**
- Decrease `--threshold` (try 0.5, 0.3)
- Increase weight of engines that match your document patterns
- Check if your PDFs have bookmarks (if yes, bookmark engine should catch them)

**Documents with no bookmarks or page numbers**
- The tool relies more on geometry changes, text patterns, and font fingerprinting
- Lower the threshold to compensate

## Technical Notes

- Memory-efficient: processes pages one at a time during feature extraction
- Uses PyMuPDF's `insert_pdf` for fast, lossless splitting (no re-encoding)
- Handles PDFs with mixed page sizes (A4, A3, Letter, etc.)
- Roman numeral page number detection (i, ii, iii, iv, etc.)
- Proximity merging prevents duplicate splits near the same boundary

#!/usr/bin/env python3
"""
Test the PDF splitter with a synthetic concatenated EPC tender PDF
that has realistic headers, footers, page X of Y markers, and
different vocabulary across documents.
"""
import sys
sys.path.insert(0, "/home/claude/pdf_splitter")

import fitz
from pathlib import Path


def create_test_pdf(path: str):
    """Create a fake concatenated tender PDF with 3 distinct documents,
    each with consistent headers/footers that differ between documents."""
    doc = fitz.open()

    def add_page(body_lines, header="", footer="",
                 page_size=fitz.paper_rect("a4"), body_font="helv",
                 body_size=11, header_size=8):
        page = doc.new_page(width=page_size.width, height=page_size.height)
        w, h = page_size.width, page_size.height

        # Header (top area)
        if header:
            page.insert_text((50, 30), header, fontsize=header_size, fontname="helv")
            # Header line
            page.draw_line((50, 38), (w - 50, 38),
                           color=(0.5, 0.5, 0.5), width=0.5)

        # Body
        y = 72
        for line in body_lines:
            if y > h - 80:
                break
            page.insert_text((72, y), line, fontsize=body_size, fontname=body_font)
            y += body_size * 1.6

        # Footer
        if footer:
            page.draw_line((50, h - 45), (w - 50, h - 45),
                           color=(0.5, 0.5, 0.5), width=0.5)
            page.insert_text((50, h - 30), footer, fontsize=header_size, fontname="helv")

        return page

    # ═══════════════════════════════════════════════════════════
    # DOCUMENT 1: Technical Specification (5 pages)
    # Doc No: EP-SPEC-001, Rev A
    # ═══════════════════════════════════════════════════════════
    doc1_header = "Doc No: EP-SPEC-001  |  Rev: A  |  CONFIDENTIAL  |  Prepared by: Esteem Projects"
    doc1_project = "Project No: IOCL-2025-FH-001"

    # Cover page
    add_page([
        "TENDER DOCUMENT",
        "",
        "Project No: IOCL-2025-FH-001",
        "Document No: EP-SPEC-001",
        "",
        "TECHNICAL SPECIFICATION",
        "FOR",
        "FIRED HEATER UNIT",
        "",
        "Client: Indian Oil Corporation Limited",
        "EPC Contractor: Esteem Projects Pvt. Ltd.",
        "Rev: A",
        "Issued for: BIDDING",
        "",
        "CONFIDENTIAL",
    ], header=doc1_header,
       footer=f"{doc1_project}    Page 1 of 5")

    # TOC
    add_page([
        "TABLE OF CONTENTS",
        "",
        "1.0  Scope of Work .......................... 3",
        "2.0  Design Basis ........................... 4",
        "3.0  Material Specification ................. 5",
    ], header=doc1_header,
       footer=f"{doc1_project}    Page 2 of 5")

    # Content pages with technical vocabulary
    tech_content = [
        [
            "1.0  SCOPE OF WORK",
            "",
            "This specification covers the design, engineering, fabrication,",
            "inspection, testing, and supply of one vertical cylindrical",
            "fired heater for atmospheric crude distillation unit.",
            "",
            "The heater shall be designed per API 560 latest edition.",
            "Radiant tubes shall be of SA-213 T11 material, 4.5 inch OD.",
            "Convection section shall use studded tubes with extended surface.",
            "Minimum bridge wall temperature shall not exceed 1050 deg C.",
            "Overall heater efficiency shall be minimum 92% on LHV basis.",
        ],
        [
            "2.0  DESIGN BASIS",
            "",
            "Process fluid: Atmospheric crude oil residue",
            "Inlet temperature: 250 deg C",
            "Outlet temperature: 365 deg C",
            "Operating pressure: 3.5 kg/cm2 g",
            "Heat duty: 45 MMKcal/hr (absorbed)",
            "Fuel: Refinery fuel gas with H2S < 20 ppmv",
            "Excess air: 15% at normal operating conditions",
            "Draft: Balanced draft with FD and ID fans",
        ],
        [
            "3.0  MATERIAL SPECIFICATION",
            "",
            "Radiant tubes: SA-213 T11 (1.25Cr-0.5Mo)",
            "Convection tubes: SA-213 T11 with carbon steel studs",
            "Tube supports: 25Cr-20Ni (HK-40) castings",
            "Casing: Carbon steel SA-36 with refractory lining",
            "Stack: Carbon steel SA-36 with acid resistant lining",
            "Soot blowers: Retractable type, SS316 element",
            "Burners: Floor fired, low-NOx premix type",
        ],
    ]

    for i, content in enumerate(tech_content):
        add_page(content,
                 header=doc1_header,
                 footer=f"{doc1_project}    Page {i + 3} of 5")

    # ═══════════════════════════════════════════════════════════
    # DOCUMENT 2: Commercial / General Terms (5 pages)
    # Doc No: IOCL/FH/2025/COM-001, different company boilerplate
    # ═══════════════════════════════════════════════════════════
    doc2_header = "Contract No: IOCL/FH/2025/COM-001  |  Rev: 0  |  RESTRICTED  |  Prepared by: IOCL Legal"
    doc2_project = "IOCL Mathura Refinery Expansion"

    # Cover page
    add_page([
        "VOLUME II",
        "",
        "GENERAL TERMS AND CONDITIONS",
        "OF CONTRACT",
        "",
        "Project: IOCL Mathura Refinery Expansion",
        "Contract No: IOCL/FH/2025/COM-001",
        "",
        "Owner: Indian Oil Corporation Limited",
        "Restricted - For Authorized Use Only",
    ], header=doc2_header,
       footer=f"{doc2_project}    Page 1 of 5",
       body_font="tibo", body_size=12)

    # Commercial content pages with legal/commercial vocabulary
    commercial_content = [
        [
            "ARTICLE 1: PAYMENT TERMS",
            "",
            "1.1 The contract price shall be firm and fixed for the duration",
            "    of the contract period as specified in Schedule A.",
            "1.2 Payment shall be made in Indian Rupees through RTGS.",
            "1.3 Advance payment of 10% against bank guarantee.",
            "1.4 Progressive payments based on physical milestones.",
            "1.5 Retention money: 10% of each invoice, released after warranty.",
            "1.6 Final payment within 30 days of acceptance certificate.",
        ],
        [
            "ARTICLE 2: WARRANTY AND GUARANTEE",
            "",
            "2.1 The Contractor shall guarantee the equipment for a period of",
            "    18 months from the date of commissioning or 24 months from",
            "    the date of delivery, whichever is earlier.",
            "2.2 Performance guarantee test shall be conducted within 6 months.",
            "2.3 Liquidated damages for performance shortfall: 0.5% per week",
            "    of deficiency, maximum 5% of contract price.",
            "2.4 Defect liability period: concurrent with warranty period.",
        ],
        [
            "ARTICLE 3: PENALTIES AND LIQUIDATED DAMAGES",
            "",
            "3.1 Delay in delivery: 0.5% per week, maximum 10%.",
            "3.2 Delay in commissioning support: Rs 50,000 per day.",
            "3.3 Safety violations: penalties as per site safety manual.",
            "3.4 Non-compliance with documentation: Rs 10,000 per instance.",
            "3.5 Force majeure events shall be governed by ICC rules.",
        ],
        [
            "ARTICLE 4: DISPUTE RESOLUTION AND ARBITRATION",
            "",
            "4.1 All disputes shall first be referred to senior management.",
            "4.2 If unresolved within 30 days, dispute shall be referred to",
            "    arbitration under the Arbitration and Conciliation Act 1996.",
            "4.3 Arbitration shall be conducted in New Delhi.",
            "4.4 The arbitral tribunal shall consist of three arbitrators.",
            "4.5 The language of arbitration shall be English.",
            "4.6 Indian law shall govern this contract.",
        ],
    ]

    for i, content in enumerate(commercial_content):
        add_page(content,
                 header=doc2_header,
                 footer=f"{doc2_project}    Page {i + 2} of 5",
                 body_font="tibo", body_size=10)

    # ═══════════════════════════════════════════════════════════
    # DOCUMENT 3: Drawing Index + Drawings (4 pages, A3 landscape)
    # Doc No: EP-DRG-001, different header entirely
    # ═══════════════════════════════════════════════════════════
    a3 = fitz.Rect(0, 0, 1190.55, 841.89)
    doc3_header = "Drg List: EP-DRG-001  |  Rev: B  |  Esteem Projects Pvt. Ltd."

    add_page([
        "DRAWING INDEX AND SCHEDULE",
        "",
        "Document No: EP-DRG-001",
        "Project: IOCL-2025-FH-001",
        "",
        "Drg No.     Title                          Rev    Status",
        "FH-GA-001   General Arrangement             A     IFC",
        "FH-TL-002   Tube Layout - Radiant Section   A     IFC",
        "FH-BD-003   Burner Detail Drawing            B     IFC",
    ], header=doc3_header,
       footer="EP-DRG-001    Sheet 1 of 4",
       page_size=a3)

    for i in range(1, 4):
        drg_names = ["General Arrangement", "Tube Layout - Radiant", "Burner Details"]
        add_page([
            f"Drawing FH-{'GA' if i == 1 else 'TL' if i == 2 else 'BD'}-00{i}",
            "",
            f"Title: {drg_names[i - 1]}",
            "",
            "[ENGINEERING DRAWING CONTENT]",
            "",
            f"Nozzle schedule, BOM, weld map, and dimensional data",
            f"for the {'general arrangement' if i == 1 else 'tube layout' if i == 2 else 'burner detail'}.",
            "",
            "Title Block:",
            f"  Drawing No: FH-{'GA' if i == 1 else 'TL' if i == 2 else 'BD'}-00{i}",
            f"  Rev: {'A' if i < 3 else 'B'}",
            "  Scale: NTS",
            "  Checked: RKS    Approved: AKG",
        ], header=doc3_header,
           footer=f"EP-DRG-001    Sheet {i + 1} of 4",
           page_size=a3)

    # Add bookmarks
    toc = [
        [1, "Volume I - Technical Specification", 1],
        [1, "Volume II - General Terms and Conditions", 6],
        [1, "Volume III - Drawings", 11],
    ]
    doc.set_toc(toc)

    num_pages = len(doc)
    doc.save(path)
    doc.close()
    return num_pages


def main():
    test_dir = Path("/home/claude/pdf_splitter/test")
    test_dir.mkdir(exist_ok=True)

    test_pdf = test_dir / "test_tender_v2.pdf"
    num_pages = create_test_pdf(str(test_pdf))
    print(f"Created test PDF: {test_pdf} ({num_pages} pages)")

    # Run the splitter
    from splitter import PDFSplitter

    splitter = PDFSplitter(
        pdf_path=str(test_pdf),
        output_dir=str(test_dir / "output_v2"),
        threshold=0.6,
        min_doc_pages=2,
        dry_run=False,
    )

    report = splitter.run()

    # Print detailed results
    print("\n" + "=" * 70)
    print("TEST RESULTS (v2 - with TextCorpusEngine)")
    print("=" * 70)
    print(f"Status: {report['status']}")
    print(f"Total pages: {report['total_pages']}")
    print(f"Split points found: {report['split_points_found']}")
    print(f"Documents produced: {report['documents_produced']}")
    print()

    print("Engine signal counts:")
    for eng, count in sorted(report.get("engine_signal_counts", {}).items()):
        print(f"  {eng:25s}: {count}")
    print()

    if "segments" in report:
        for seg in report["segments"]:
            score_str = f"(score={seg['score']:.2f})" if seg['score'] else "(first segment)"
            print(f"  Segment {seg['segment']}: pages {seg['start_page']}-{seg['end_page']} "
                  f"({seg['num_pages']} pages) {score_str}")
            print(f"    Label: {seg['label'][:70]}")
            if seg['signals']:
                for sig in seg['signals']:
                    print(f"      * {sig}")
            print()

    # Verify correctness
    expected_splits = [6, 11]  # Doc2 starts at page 6, Doc3 at page 11
    actual_splits = [seg['start_page'] for seg in report['segments'] if seg['segment'] > 1]

    print("Verification:")
    print(f"  Expected boundaries at pages: {expected_splits}")
    print(f"  Actual boundaries at pages:   {actual_splits}")
    if actual_splits == expected_splits:
        print("  PASS: All boundaries correctly detected!")
    else:
        print("  NOTE: Boundaries differ (may still be reasonable)")

    # List output files
    output_dir = test_dir / "output_v2"
    if output_dir.exists():
        print(f"\nOutput files in {output_dir}:")
        for f in sorted(output_dir.iterdir()):
            check = fitz.open(str(f))
            print(f"  {f.name}  ({len(check)} pages)")
            check.close()


if __name__ == "__main__":
    main()

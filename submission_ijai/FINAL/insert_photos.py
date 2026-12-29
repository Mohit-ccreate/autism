"""Insert six 3 x 4 cm author portrait photographs into ijai_manuscript_final.docx.

Usage:
    Place 1_ratna.jpg, 2_mohit.jpg, 3_tanay.jpg, 4_yogita.jpg, 5_shreyash.jpg, 6_vibhav.jpg
    inside the adjacent photos/ folder, then run:
        python insert_photos.py

Outputs:
    ijai_manuscript_final_with_photos.docx
"""

import argparse
import io
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt
from PIL import Image, ImageOps


PHOTO_SPECS = [
    ("photo_1_ratna", "1_ratna.jpg", 0),
    ("photo_2_mohit", "2_mohit.jpg", 1),
    ("photo_3_tanay", "3_tanay.jpg", 2),
    ("photo_4_yogita", "4_yogita.jpg", 3),
    ("photo_5_shreyash", "5_shreyash.jpg", 4),
    ("photo_6_vibhav", "6_vibhav.jpg", 5),
]

TARGET_RATIO = 3.0 / 4.0  # width / height (3 cm x 4 cm)


def center_crop_3x4(img_path: Path) -> io.BytesIO:
    """Apply EXIF orientation and center-crop image to exact 3:4 portrait ratio without distortion."""
    with Image.open(img_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        src_ratio = w / float(h)
        if src_ratio > TARGET_RATIO:
            new_w = int(round(h * TARGET_RATIO))
            left = max(0, (w - new_w) // 2)
            im = im.crop((left, 0, left + new_w, h))
        elif src_ratio < TARGET_RATIO:
            new_h = int(round(w / TARGET_RATIO))
            top = max(0, (h - new_h) // 2)
            im = im.crop((0, top, w, top + new_h))
        # Normalize high-res portraits to crisp ~300 DPI (354 x 472 px) minimum/reasonable ceiling
        if im.width > 900:
            im = im.resize((900, 1200), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=95, dpi=(300, 300))
        buf.seek(0)
        return buf


def find_cell_by_bookmark(doc: docx.Document, bookmark_name: str, fallback_row_idx: int):
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for bm in p._p.findall(qn("w:bookmarkStart")):
                        if bm.get(qn("w:name")) == bookmark_name:
                            return cell
    # Fallback: final table (Biographies) left column
    bio_tbl = doc.tables[-1]
    if fallback_row_idx < len(bio_tbl.rows):
        return bio_tbl.rows[fallback_row_idx].cells[0]
    raise KeyError(f"Could not locate biography cell for bookmark '{bookmark_name}'")


def main():
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Insert 3x4 cm author portraits into IJ-AI manuscript.")
    parser.add_argument("--input", type=Path, default=base_dir / "ijai_manuscript_final.docx")
    parser.add_argument("--photos-dir", type=Path, default=base_dir / "photos")
    parser.add_argument("--output", type=Path, default=base_dir / "ijai_manuscript_final_with_photos.docx")
    args = parser.parse_args()

    missing = [fname for _, fname, _ in PHOTO_SPECS if not (args.photos_dir / fname).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing photo file(s) in {args.photos_dir}: {', '.join(missing)}. "
            "Expected: 1_ratna.jpg, 2_mohit.jpg, 3_tanay.jpg, 4_yogita.jpg, 5_shreyash.jpg, 6_vibhav.jpg"
        )

    doc = docx.Document(str(args.input))
    for bm_name, fname, row_idx in PHOTO_SPECS:
        cell = find_cell_by_bookmark(doc, bm_name, row_idx)
        tcPr = cell._tc.get_or_add_tcPr()
        for old_mar in tcPr.findall(qn("w:tcMar")):
            tcPr.remove(old_mar)
        tcPr.append(parse_xml(
            f'<w:tcMar {nsdecls("w")}><w:top w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/>'
            f'<w:left w:w="20" w:type="dxa"/><w:right w:w="20" w:type="dxa"/></w:tcMar>'
        ))
        for extra_p in list(cell.paragraphs[1:]):
            extra_p._element.getparent().remove(extra_p._element)
        p = cell.paragraphs[0]
        for r in list(p.runs):
            p._p.remove(r._r)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        img_buf = center_crop_3x4(args.photos_dir / fname)
        p.add_run().add_picture(img_buf, width=Cm(3.0), height=Cm(4.0))

    doc.save(str(args.output))
    print(f"Saved {args.output} with 6 centered 3 x 4 cm portraits.")


if __name__ == "__main__":
    main()

"""Embed or refresh normalized 3x4 cm author portrait photos into the IJ-AI manuscript docx.

Usage:
    python insert_photos.py --docx ijai_manuscript_final_with_photos.docx --photos overleaf/photos
"""
import argparse
from pathlib import Path
import docx
from docx.shared import Cm
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

SLOTS = [
    ("photo_1_ratna", "1_ratna.jpg"),
    ("photo_2_yogita", "2_yogita.jpg"),
    ("photo_3_mohit", "3_mohit.jpg"),
    ("photo_4_tanay", "4_tanay.jpg"),
    ("photo_5_shreyash", "5_shreyash.jpg"),
    ("photo_6_vibhav", "6_vibhav.jpg"),
]


def main():
    parser = argparse.ArgumentParser(description="Insert 3x4 cm author portraits at biography bookmarks.")
    parser.add_argument("--docx", default="ijai_manuscript_final_with_photos.docx")
    parser.add_argument("--photos", default="overleaf/photos")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    docx_path = Path(args.docx)
    photos_dir = Path(args.photos)
    out_path = Path(args.out) if args.out else docx_path

    doc = docx.Document(str(docx_path))
    replaced = 0
    for tbl in doc.tables:
        for row in tbl.rows:
            cell0 = row.cells[0]
            for p in cell0.paragraphs:
                bms = [bm.get(qn("w:name")) for bm in p._p.findall(qn("w:bookmarkStart"))]
                for bm_name, fname in SLOTS:
                    if bm_name in bms:
                        img_path = photos_dir / fname
                        if not img_path.exists():
                            raise FileNotFoundError(f"Missing portrait file: {img_path}")
                        for r in list(p.runs):
                            r._r.getparent().remove(r._r)
                        p.add_run().add_picture(str(img_path), width=Cm(3.0), height=Cm(4.0))
                        replaced += 1
    doc.save(str(out_path))
    print(f"Embedded {replaced}/6 portraits (3.0 x 4.0 cm) into {out_path}")


if __name__ == "__main__":
    main()

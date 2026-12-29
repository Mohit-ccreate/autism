import zipfile
import os
from pathlib import Path

source_dir = Path("final_overleaf")
zip_path = Path("final_overleaf.zip")

if zip_path.exists():
    zip_path.unlink()

with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(source_dir):
        for file in files:
            p = Path(root) / file
            rel_p = p.relative_to(source_dir)
            zf.write(p, arcname=str(rel_p))

print(f"Created {zip_path} with {len(zipfile.ZipFile(zip_path).namelist())} files.")

# Verify contents
with zipfile.ZipFile(zip_path, "r") as zf:
    names = zf.namelist()
    print("Files in archive:")
    for n in sorted(names):
        print("  ", n)

    # Check key files
    assert "main.tex" in names
    assert "references.bib" in names
    assert "numbers.tex" in names
    assert "llncs.cls" in names
    assert "splncs04.bst" in names
    assert any(n.startswith("figures/") for n in names)
    print("\nAll assertions passed! final_overleaf.zip is verified.")

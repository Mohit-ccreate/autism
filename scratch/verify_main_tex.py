import re
from pathlib import Path

main_path = Path("final_overleaf/main.tex")
bib_path = Path("final_overleaf/references.bib")
numbers_path = Path("final_overleaf/numbers.tex")

main_text = main_path.read_text(encoding="utf-8")
bib_text = bib_path.read_text(encoding="utf-8")
num_text = numbers_path.read_text(encoding="utf-8")

# 1. Bib checks
bib_keys = set(re.findall(r"@\w+\s*{\s*([^,\s]+)", bib_text))
# Find citations in main.tex
citations = set()
for m in re.finditer(r"\\cite[a-z]*\{([^}]+)\}", main_text):
    keys = [k.strip() for k in m.group(1).split(",")]
    citations.update(keys)

missing_in_bib = citations - bib_keys
uncited_in_bib = bib_keys - citations

print(f"Total bib entries: {len(bib_keys)}")
print(f"Total cited keys: {len(citations)}")
print(f"Missing in bib: {missing_in_bib}")
print(f"Uncited in bib: {uncited_in_bib}")

# Year distribution in bib
years = [int(y) for y in re.findall(r"year\s*=\s*\{?(\d{4})\}?", bib_text, re.IGNORECASE)]
recent_years = [y for y in years if y >= 2024]
print(f"Total years found: {len(years)}, 2024-2026: {len(recent_years)} ({recent_years})")

# 2. Macro checks
defined_macros = set(re.findall(r"\\(?:newcommand|def)\{\\([a-zA-Z0-9]+)\}", num_text))
# Check used macros in main_text that might be numbers macros
used_macros = set(re.findall(r"\\([a-zA-Z0-9]+)", main_text))
# Specifically check any macro starting with num or related
num_macros_used = {m for m in used_macros if m.startswith("Num") or m.startswith("Macro") or m.startswith("Site") or m.startswith("Acc") or m.startswith("Tau") or m.startswith("PVal")}
undefined_num_macros = num_macros_used - defined_macros
print(f"Undefined num macros: {undefined_num_macros}")

# 3. Label/Ref checks
defined_labels = set(re.findall(r"\\label\{([^}]+)\}", main_text))
used_refs = set()
for m in re.finditer(r"\\(?:ref|eqref|autoref|pageref)\{([^}]+)\}", main_text):
    for r in m.group(1).split(","):
        used_refs.add(r.strip())

undefined_refs = used_refs - defined_labels
print(f"Total labels defined: {len(defined_labels)}")
print(f"Total refs used: {len(used_refs)}")
print(f"Undefined refs: {undefined_refs}")

# 4. Abstract word count
# Extract abstract
abs_match = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", main_text, re.DOTALL)
if abs_match:
    abstract_content = abs_match.group(1)
    # Strip comments
    abstract_clean = re.sub(r"%.*", "", abstract_content)
    # Strip TeX commands
    abstract_clean = re.sub(r"\\[a-zA-Z]+(?:\[[^\]]*\])?(?:\{[^}]*\})*", " ", abstract_clean)
    abstract_clean = re.sub(r"[{}\$\\]", " ", abstract_clean)
    words = abstract_clean.split()
    print(f"Abstract word count: {len(words)}")
    print("Cleaned abstract preview:\n" + " ".join(words[:40]) + " ... " + " ".join(words[-20:]))
else:
    print("Abstract NOT found!")

# 5. Phrasing / banned string check
banned = [
    "conclusively proves",
    "marginal validity holds robustly",
    "20 clinical scanning sites",
    "20 clinical scanning centers",
    "valid conformal",
    "linear models remain invariant",
    "guaranteeing memorization",
    "explaining the tautology",
    "We attribute this to three distinct factors",
    "proved that",
    "proves that",
]

found_banned = []
for b in banned:
    if re.search(rf"\b{re.escape(b)}\b", main_text, re.IGNORECASE):
        found_banned.append(b)

print(f"Banned phrases found: {found_banned}")

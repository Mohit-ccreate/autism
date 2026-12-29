import re
from pathlib import Path

# Let's inspect response_to_reviewers.md structure
md_path = Path("final_overleaf/response_to_reviewers.md")
md_text = md_path.read_text(encoding="utf-8")

# Let's see the sections of response_to_reviewers.md
sections = re.findall(r"^##\s+(.*)", md_text, re.MULTILINE)
print("Sections in response_to_reviewers.md:", sections)

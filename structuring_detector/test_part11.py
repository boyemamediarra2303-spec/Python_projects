import os
 
# --- the repository itself is part of the exam
assert os.path.exists("requirements.txt")
reqs = open("requirements.txt", encoding="utf-8").read().lower()
for lib in ["pandas", "numpy", "matplotlib", "statsmodels"]:
    assert lib in reqs, lib
 
assert os.path.exists(".gitignore")
ignore = open(".gitignore", encoding="utf-8").read()
for entry in ["venv", "__pycache__", "output"]:
    assert entry in ignore, entry
 
# --- README.md: Q1..Q10 each answered in your own words (this checks the format only, not the quality)
readme = open("README.md", encoding="utf-8").read()
for i in range(1, 11):
    start = readme.find(f"Q{i}")
    assert start != -1, f"Q{i} missing"
    end = readme.find(f"Q{i + 1}", start + 1) if i < 10 else len(readme)
    answer = readme[start:end] if end != -1 else readme[start:]
    assert len(answer) >= 200, f"Q{i} looks too short"
print("Part 11 OK")
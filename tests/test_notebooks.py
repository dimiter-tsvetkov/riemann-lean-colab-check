"""Бърза проверка на четирите тетрадки: валидност, синтаксис на кодовите клетки, език.
Quick checks of the four notebooks: valid nbformat, every code cell parses, language is right.
Run:  python3 tests/test_notebooks.py"""
import ast, os, re, sys
import nbformat
try:
    from IPython.core.inputtransformer2 import TransformerManager
    transform = TransformerManager().transform_cell
except ImportError:                      # IPython is only needed to translate !shell lines and %magics
    transform = lambda s: "\n".join("pass" if l.lstrip().startswith(("!", "%")) else l for l in s.splitlines())

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "page")
# (file, has Cyrillic, number of code cells)
EXPECT = [("GRH_Lean_check_BG.ipynb", True, 8), ("GRH_Lean_check_EN.ipynb", False, 8),
          ("GRH_Lean_full_check_BG.ipynb", True, 17), ("GRH_Lean_full_check_EN.ipynb", False, 17)]
bad = 0
for fname, cyr, ncode in EXPECT:
    nb = nbformat.read(os.path.join(PAGE, fname), as_version=4)
    nbformat.validate(nb)
    code = [c.source for c in nb.cells if c.cell_type == "code"]
    for i, src in enumerate(code, 1):
        ast.parse(transform(src))
    text = "\n".join(c.source for c in nb.cells)
    ids = [c["id"] for c in nb.cells]
    checks = {
        "кодови клетки / code cells = %d" % ncode: len(code) == ncode,
        "език / language (Cyrillic=%s)" % cyr: bool(re.search(r"[А-Яа-я]", text)) == cyr,
        "без неосвободени заместители / no leftover placeholders": "@@" not in text,
        "уникални идентификатори на клетките / unique cell ids": len(ids) == len(set(ids)),
    }
    for name, ok in checks.items():
        print(("ok   " if ok else "FAIL ") + fname + ": " + name)
        bad += not ok
sys.exit(1 if bad else 0)

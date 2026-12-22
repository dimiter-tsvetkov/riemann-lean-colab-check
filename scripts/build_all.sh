#!/usr/bin/env bash
# Строи наново тетрадките, страницата и двата Word документа от изходните файлове.
# Rebuilds the notebooks, the web page and both Word documents from the sources.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 page/make_nb2.py          # GRH_Lean_check_BG/EN.ipynb
python3 page/make_nb_extra.py     # GRH_Lean_full_check_BG/EN.ipynb (ползва основните тетрадки)
python3 page/build_page.py        # page/index.html
bash docx/build_docs.sh           # docx/*.docx (четат page/index.html)
python3 tests/test_notebooks.py

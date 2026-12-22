#!/usr/bin/env bash
# Строи двата Word документа (BG и EN) от ../colab_work/index.html. Изпълнява се от docx_work/.
set -e
cd "$(dirname "$0")"
[ -f ref0.docx ] || pandoc -o ref0.docx --print-default-data-file reference.docx
# --- български ---
python3 mkref.py
python3 prep.py
pandoc clean.html -f html -t docx --reference-doc=ref.docx -o raw.docx
python3 post.py
zip -d out.docx '*/' >/dev/null 2>&1 || true
python3 fix_order.py out.docx final.docx
cp final.docx "Проверка_на_доказателството_на_хипотезата_на_Риман.docx"
# --- английски ---
mkdir -p en
python3 mkref_en.py
python3 prep_en.py
pandoc en/clean.html -f html -t docx --reference-doc=en/ref.docx -o en/raw.docx
python3 post_en.py
(cd en && zip -d out.docx '*/' >/dev/null 2>&1 || true)
python3 fix_order.py en/out.docx en/final.docx
cp en/final.docx Checking_the_proof_of_the_Riemann_Hypothesis.docx
echo "Документите са готови в $(pwd)"

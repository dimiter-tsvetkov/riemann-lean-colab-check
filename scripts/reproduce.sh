#!/usr/bin/env bash
# Проверка на възпроизводимостта: строи всичко във временно копие и сравнява
# с файловете в хранилището. Нищо в хранилището не се променя.
# Reproducibility check: builds everything in a temporary copy and compares it
# with the files committed here. Nothing in the repository is modified.
#   bash scripts/reproduce.sh
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
(cd "$ROOT" && tar --exclude=.git -cf - .) | (cd "$TMP" && tar xf -)
bash "$TMP/scripts/build_all.sh" >"$TMP/build.log" 2>&1 || { echo "Построяването пропадна / build failed:"; tail -20 "$TMP/build.log"; exit 2; }
fail=0
for f in page/index.html page/GRH_Lean_check_BG.ipynb page/GRH_Lean_check_EN.ipynb page/GRH_Lean_full_check_BG.ipynb page/GRH_Lean_full_check_EN.ipynb; do
  if cmp -s "$ROOT/$f" "$TMP/$f"; then echo "съвпада байт по байт / identical   $f"; else echo "РАЗЛИКА / DIFFERENT               $f"; fail=1; fi
done
for f in docx/Checking_the_proof_of_the_Riemann_Hypothesis.docx "docx/Проверка_на_доказателството_на_хипотезата_на_Риман.docx"; do
  a=$(python3 "$ROOT/docx/dump.py" "$ROOT/$f" | sha256sum); b=$(python3 "$TMP/docx/dump.py" "$TMP/$f" | sha256sum)
  if [ "$a" = "$b" ]; then echo "същият текст / same text           $f"; else echo "РАЗЛИКА / DIFFERENT               $f"; fail=1; fi
done
[ $fail -eq 0 ] && echo "Резултатите се възпроизвеждат. / Everything reproduces." || echo "Има разлики. / Differences found."
exit $fail

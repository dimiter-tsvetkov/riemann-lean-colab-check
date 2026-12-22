# Проверка на доказателството на хипотезата на Риман с помощта на Claude, Lean и Colab
# Checking the proof of the Riemann Hypothesis with Claude, Lean and Colab

**BG.** Практическо ръководство как всеки може да повтори в Google Colab машинната проверка на Lean доказателството на хипотезата на Риман
(бележка на Левент Алпьоге от 20 ноември 2026 г.; компактна версия на Люк Сернау, хранилище [`lsernau/grh-lean`](https://github.com/lsernau/grh-lean)).
Хранилището съдържа двуезичната страница, четирите тетрадки и двата документа, заедно с всичко, което е нужно, за да се построят наново и да се провери, че резултатите съвпадат.

**EN.** A practical guide to repeating, in Google Colab, the machine check of the Lean proof of the Riemann Hypothesis
(note by Levent Alpöge, 20 November 2026; compact edition by Luke Sernau, repository [`lsernau/grh-lean`](https://github.com/lsernau/grh-lean)).
This repository holds the bilingual web page, the four notebooks and the two documents, together with everything needed to rebuild them and to check that the results match.

Страница / Page: <https://claude.ai/artifact/GALHYzhe4sXJMjvGEUhdj2>

> Проверката установява само, че доказателството се компилира с Lean 4.35.0 и че петте крайни теореми зависят единствено от стандартните аксиоми
> `propext`, `Classical.choice` и `Quot.sound`. Тя не оценява математическия аргумент и не заменя рецензията.
> The check establishes only that the proof compiles with Lean 4.35.0 and that the five final theorems depend on nothing but the standard axioms.
> It does not assess the mathematical argument and is no substitute for peer review.

## 1. Повторете проверката в Colab / Repeat the check in Colab

| | Основна проверка / Basic check | Пълна проверка / Full check |
|---|---|---|
| Български | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dimiter-tsvetkov/riemann-lean-colab-check/blob/main/page/GRH_Lean_check_BG.ipynb) | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dimiter-tsvetkov/riemann-lean-colab-check/blob/main/page/GRH_Lean_full_check_BG.ipynb) |
| English | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dimiter-tsvetkov/riemann-lean-colab-check/blob/main/page/GRH_Lean_check_EN.ipynb) | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dimiter-tsvetkov/riemann-lean-colab-check/blob/main/page/GRH_Lean_full_check_EN.ipynb) |

1. Отворете тетрадката. В *Runtime → Change runtime type* изберете процесор (CPU) и включете **High-RAM**. Препоръчва се поне 24 GB RAM, затова безплатният план вероятно не стига.
2. Пускайте клетките по ред и изчаквайте всяка да приключи. Компилирането (клетка 6) е единствената продължителна стъпка.
3. Проверката е завършила едва когато клетка 8 изпише петте реда с аксиоми и под тях зеления ред „✓ ПРОВЕРКАТА МИНА“ (в английския вариант „✓ CHECK PASSED“).

Open a notebook, choose a CPU runtime with **High-RAM** (at least 24 GB RAM is recommended, so the free plan will probably not do), run the cells in order, and wait for cell 8 to print the five axiom lines and the green “✓ CHECK PASSED” line.
Пълната проверка включва и независимите проверители (nanoda, lean4lean, con-leche, con-ron) и `lake comparator --paranoid`.
The full check adds the independent checkers and `lake comparator --paranoid`.

Тетрадките теглят доказателството от `lsernau/grh-lean` на закрепения commit `72fead102f663d5c7a407964a13dc0cf9d977207`.
Резервно копие на архива (SHA-256 `e6743c8068c1bfaf426f459a5b1e5468e09f23da82c5792421b014b1f0513ea3`, 12 427 464 байта):
[Google Drive](https://drive.google.com/file/d/14y6g16t7GZb7dwryBEC0c0XYxVs8kcP7/view).

### Резултати от изпълненията на 29 ноември 2026 г. / Results of the runs of 29 November 2026

| Изпълнение / Run | Машина / Machine | Резултат / Result |
|---|---|---|
| Основна тетрадка | CPU, High-RAM: 51 GB, 8 ядра | клетки 1–8 ✓, около 150 мин |
| Пълна проверка | същата / same | клетки 1–8 ✓ за под 130 мин; допълнителните проверки (9–14) ✓ за около 2 ч 20 мин |
| Пълна проверка с Comparator | A100, High-RAM: 83 GB, 12 ядра | компилиране около 82 мин; `lake comparator --paranoid` ✓ „Your solution is okay!“, около 4 ч |

Подробностите, очакваните изходи на всяка клетка и обясненията са на страницата.

## 2. Построете наново / Rebuild

Нужни са Python 3, `pandoc` (3.1 или по-нов), `rsvg-convert` (пакет `librsvg2-bin`) и `zip`:

```bash
pip install -r requirements.txt
bash scripts/build_all.sh      # тетрадки → страница → документи → тестове
```

Резултатите се записват на място: `page/index.html`, `page/*.ipynb`, `docx/*.docx`.
Страницата се чете от `page/build_page.py` (текст), `page/page.css` и `page/page.js`; документите се строят от `page/index.html`, затова след промяна на страницата `docx/build_docs.sh` се изпълнява наново.

## 3. Проверете, че резултатът съвпада / Check that it reproduces

```bash
bash scripts/reproduce.sh
```

Скриптът строи всичко във временно копие и сравнява с файловете в хранилището: страницата и тетрадките трябва да съвпадат байт по байт,
документите: по текст (Word файловете носят времеви отпечатъци, затова не се сравняват по байтове). Нищо в хранилището не се променя.

## Съдържание / Layout

| Път | Какво е |
|---|---|
| `page/` | `build_page.py`, `page.css`, `page.js` (страницата), `make_nb2.py`, `make_nb_extra.py` (тетрадките) и готовите `index.html` и четири `.ipynb` |
| `page/third_party/grh-lean/` | файлът с формулировките от upstream хранилището с лиценза му (Apache-2.0) |
| `docx/` | конвейерът за Word документите и готовите български и английски `.docx` |
| `scripts/` | `build_all.sh`, `reproduce.sh` |
| `tests/` | проверка на тетрадките (валидност, синтаксис, език) |

## Автор и лиценз / Author and license

Димитър Петков Цветков, НВУ „Васил Левски“, Велико Търново. Съставено със съдействието на Claude (Anthropic) в духа на AIoT.
Лиценз: MIT (`LICENSE`); външните материали са описани в `NOTICE.md`.

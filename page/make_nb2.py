import os
import nbformat as nbf

HERE = os.path.dirname(os.path.abspath(__file__))

TEXT = {
"bg": dict(
title="# Проверка на формалното доказателство на хипотезата на Риман в Lean",
intro=r"""
Тази тетрадка повтаря **основната машинна проверка** на «компактната» версия на формалното доказателство на хипотезата на Риман (ХР) и на обобщената хипотеза (GRH) за L-функциите на Дирихле. Доказателството е на Левент Алпьоге (с Claude), а тази по-кратка версия е публикувана от Люк Сернау: <https://github.com/lsernau/grh-lean>.

**Какво прави:** изтегля Lean 4.35.0 и Mathlib, компилира около 800 файла на доказателството (Lean проверява всяка логическа стъпка) и накрая показва от кои аксиоми зависят петте крайни теореми.

**Какво ти трябва**
- Google Colab с режим **Процесор** (CPU, без GPU) и включено **High-RAM** («Много RAM»): *Runtime → Change runtime type*. Това е достатъчно и е най-евтино (около 0,26 изчислителни единици на час). По-бърз вариант е **A100 GPU** с High-RAM (около 8 единици на час): Lean не използва видеокартата, но машината има повече памет и ядра.
- Поне **24 GB RAM**. При настоящите изпълнения: процесор с High-RAM (51 GB, 8 ядра) — около **150 минути** за цялата тетрадка; A100 с High-RAM (83 GB, 12 ядра) — компилиране за около **82 минути**.
- Такива ресурси се осигуряват от платен план, например **Google AI Pro** (около 20 долара месечно), който включва premium възможностите на Colab.
- Тетрадката да остане **отворена и свързана**, докато върви компилирането.

**Как се ползва:** пускай клетките една по една, като изчакваш всяка да приключи. Клетката за компилиране **се пуска само веднъж**.
""",
h1="## 1. Проверка на ресурсите",
h2="## 2. Инсталиране на Lean (elan)",
h3="## 3. Изтегляне на проекта на закрепена версия",
p3="Закрепваме точния commit, за да проверяваш същото, което и ние. Папката `grh-compact` е компактната версия (около 76 000 реда код).",
h4="## 4. Какво точно се твърди (прочети това!)",
p4=r"""
Най-важното за доверието е **формулировката**: Lean гарантира, че нещо е доказано, но не че е доказано точно това, което искаш. Файлът `src/Statements.lean` е само 16 реда, импортира единствено `Mathlib` и не дефинира нови ζ или L. Прочети го:
""",
p4b="Накратко: първото твърдение е ХР (всяка нетривиална нула на ζ има реална част 1/2). Следващите са обобщената ХР за всички характери на Дирихле. Теоремата `riemannHypothesis` в `src/Main.lean` е от тип `RiemannHypothesis` на самия Mathlib.",
h5="## 5. Изтегляне на готовия Mathlib (кеш)",
h6="## 6. Компилиране (дългата стъпка)",
p6=r"""
Пуска се **веднъж**, във фонов режим. Клетката има защита срещу двойно стартиране, защото два процеса в една и съща папка могат да си пречат (при нас първият опит се провали със състезание за файлове). Ако първото компилиране пропадне, автоматично се прави второ: Lake не започва отначало, а продължава с липсващото.
""",
h7="## 7. Следене на напредъка",
p7=r"""
Пускай тази клетка от време на време (например на 10–15 минути). Броячът `[N/9843]` се вижда в лога: когато стигне края и процесът изчезне, компилирането е приключило. Предупреждения за `linter`, `deprecated` и `peel` са нормални.
""",
h8="## 8. Окончателната проверка: от какви аксиоми зависят теоремите",
p8=r"""
Когато компилирането е завършило успешно, питаме Lean от какво зависи всяка от петте крайни теореми. Очакваме само три стандартни аксиоми: `propext`, `Classical.choice`, `Quot.sound`. Ако се появи `sorryAx` или нещо друго, доказателството не е пълно.
""",
hend="## Какво означава резултатът",
pend=r"""
**Какво е потвърдено.** Ядрото на Lean е приело доказателствата на петте теореми. Те зависят само от трите стандартни аксиоми (`propext`, `Classical.choice`, `Quot.sound`), без `sorry` и без допълнителни аксиоми. Първата от петте теореми, `riemannHypothesis`, доказва твърдението `RiemannHypothesis` точно във вида, в който то е формулирано в Mathlib, т.е. самата хипотеза на Риман.

**Какво не е потвърдено**
- **Независимост на проверката.** Използвано е стандартното ядро на Lean. Проверки на компактната версия с други, независимо написани ядра и с `lake comparator --paranoid` са публикувани от Andrew Sutherland (MIT): <https://math.mit.edu/~drew/shortgrh/>. Те могат да се повторят в Colab с тетрадката „Пълна проверка“ (клетки 9–17), която е изпълнена успешно на 29 ноември 2026 г.
- **Математическо разбиране.** Машинната проверка удостоверява, че доказателството е коректно, но не го обяснява. Към момента няма четим математически текст на доказателството и то не е рецензирано.
- **Оригиналната версия.** Проверена е по-кратката версия на доказателството, публикувана от Люк Сернау, а не оригиналната библиотека на Алпьоге от около 17 милиона реда. Формулировките на теоремите в двете версии са едни и същи.

**На какво се основава доверието.** На три неща: ядрото на Lean, определенията на ζ и на L-функциите в Mathlib и прочита на файла `Statements.lean` (клетка 4).

**При грешка.** Грешката `no such file or directory` по време на компилирането е срещана и вероятно се дължи на временен проблем на средата. Клетка 6 автоматично прави второ преминаване, което продължава от мястото на спиране. Ако грешката се повтори, се преглежда краят на файла `build2.log`.
""",
m_res="RAM: {mem_gb:.0f} GB | ядра: {cores} | свободен диск: {free_gb:.0f} GB",
m_lowram="⚠ Малко RAM. Включи High-RAM: Runtime → Change runtime type → «Много RAM», и пусни клетката отново.",
m_okram="✓ Паметта стига. Повече ядра значи по-бързо компилиране.",
c_clone="# Клонира само ако папката още я няма, за да не се изтрие вече компилираното при повторно пускане.",
m_already="⚠ Компилирането вече върви (PID:",
m_already2="). Не го стартирай втори път.",
m_started="✓ Стартирано във фонов режим. Следи напредъка със следващата клетка и не затваряй тетрадката.",
m_prog="Напредък: {done}/{total} задачи ({100*done/total:.1f}%) | изминали: {el:.0f} мин | лог: {logs[-1]}",
m_nocounter="Все още няма брояч в лога.",
m_proc="Процес:",
m_run="работи",
m_norun="не работи",
m_still="→ Още върви. Изчакай и пусни клетката пак.",
m_done="✓ Компилирането приключи успешно. Продължи със следващата клетка.",
m_fail="✗ Компилирането завърши с грешка. Последните редове на лога:\n",
m_unk="? Процесът не работи, но няма и съобщение за успех. Последните редове:\n",
h7b="## 7. Следене на напредъка (опреснява се на всеки 5 минути)",
p7b="Клетката проверява състоянието на компилирането на всеки 5 минути и опреснява изхода си, докато то приключи успешно или с грешка; тогава спира сама. Докато тя върви, другите клетки чакат. Спира се по всяко време с бутона ■ до клетката; това спира само следенето, не и компилирането. За ново следене клетката се пуска отново. Часът в изхода е по UTC.",
m_upd="Обновено: {now} (следваща проверка след 5 минути; спиране: бутонът ■ до клетката)",
m_stop="Автоматичното следене е спряно. Компилирането продължава във фонов режим; за ново следене клетката се пуска отново.",
m_pass="✓ ПРОВЕРКАТА МИНА: и петте теореми (включително riemannHypothesis) зависят само от propext, Classical.choice, Quot.sound.",
m_nopass="✗ Нещо не е както се очаква (брой теореми или аксиоми). Провери дали компилирането е минало докрай.",
name="GRH_Lean_check_BG.ipynb",
),
"en": dict(
title="# Checking the formal proof of the Riemann Hypothesis in Lean",
intro=r"""
This notebook repeats the **main machine check** of the "compact" edition of the formal proof of the Riemann Hypothesis (RH) and of the Generalized Riemann Hypothesis (GRH) for Dirichlet L-functions. The proof is by Levent Alpöge (with Claude); this shorter edition was published by Luke Sernau: <https://github.com/lsernau/grh-lean>.

**What it does:** it downloads Lean 4.35.0 and Mathlib, compiles about 800 files of the proof (Lean checks every logical step) and finally shows which axioms the five final theorems depend on.

**What you need**
- Google Colab with **CPU** (no GPU) and **High-RAM** switched on: *Runtime → Change runtime type*. This is enough and the cheapest (about 0.26 compute units per hour). A faster option is the **A100 GPU** with High-RAM (about 8 units per hour): Lean does not use the GPU, but the machine has more memory and cores.
- At least **24 GB of RAM**. In these runs: CPU with High-RAM (51 GB, 8 cores) — about **150 minutes** for the whole notebook; A100 with High-RAM (83 GB, 12 cores) — build in about **82 minutes**.
- Such resources come with a paid plan, for example **Google AI Pro** (about 20 dollars a month), which includes Colab's premium features.
- Keep the notebook **open and connected** while it compiles.

**How to use it:** run the cells one by one, waiting for each to finish. The build cell is run **only once**.
""",
h1="## 1. Check the resources",
h2="## 2. Install Lean (elan)",
h3="## 3. Download the project at a pinned version",
p3="We pin the exact commit so that you check the same thing we did. The `grh-compact` folder is the compact edition (about 76,000 lines of code).",
h4="## 4. What exactly is claimed (read this!)",
p4=r"""
The most important thing for trust is the **statement**: Lean guarantees that something is proved, but not that it is the thing you wanted proved. The file `src/Statements.lean` is only 16 lines, imports only `Mathlib` and defines no new ζ or L. Read it:
""",
p4b="In short: the first statement is RH (every nontrivial zero of ζ has real part 1/2). The next ones are the generalized RH for all Dirichlet characters. The theorem `riemannHypothesis` in `src/Main.lean` has the type `RiemannHypothesis` from Mathlib itself.",
h5="## 5. Download the prebuilt Mathlib (cache)",
h6="## 6. Build (the long step)",
p6=r"""
Run it **once**, in the background. The cell guards against starting twice, because two processes in the same folder can interfere with each other (in our run the first attempt failed with a file race). If the first build fails, a second pass runs automatically: Lake does not start over, it continues with what is missing.
""",
h7="## 7. Monitor progress",
p7=r"""
Run this cell from time to time (for example every 10–15 minutes). The counter `[N/9843]` appears in the log; when it reaches the end and the process disappears, the build is finished. Warnings about `linter`, `deprecated` and `peel` are normal.
""",
h8="## 8. The final check: which axioms do the theorems depend on",
p8=r"""
When the build has finished successfully, we ask Lean what each of the five final theorems depends on. We expect only three standard axioms: `propext`, `Classical.choice`, `Quot.sound`. If `sorryAx` or anything else appears, the proof is not complete.
""",
hend="## What the result means",
pend=r"""
**What is confirmed.** Lean's kernel accepted the proofs of the five theorems. They depend only on the three standard axioms (`propext`, `Classical.choice`, `Quot.sound`), with no `sorry` and no extra axioms. The first of the five theorems, `riemannHypothesis`, proves the statement `RiemannHypothesis` exactly as it is formulated in Mathlib, that is, the Riemann Hypothesis itself.

**What is not confirmed**
- **Independence of the check.** Lean's standard kernel was used. Checks of the compact edition with other, independently written kernels and with `lake comparator --paranoid` have been published by Andrew Sutherland (MIT): <https://math.mit.edu/~drew/shortgrh/>. They can be repeated in Colab with the “Full check” notebook (cells 9–17), which was run successfully on 29 November 2026.
- **Mathematical understanding.** The machine check certifies that the proof is correct but does not explain it. There is currently no readable mathematical text of the proof, and it has not been peer reviewed.
- **The original version.** What was checked is the shorter version of the proof published by Luke Sernau, not Alpöge's original library of about 17 million lines. The statements of the theorems are the same in both versions.

**What trust rests on.** Three things: Lean's kernel, Mathlib's definitions of ζ and of L-functions, and a reading of the file `Statements.lean` (cell 4).

**If an error occurs.** The error `no such file or directory` during the build has been seen and is probably due to a temporary problem of the environment. Cell 6 automatically runs a second pass, which resumes where the first one stopped. If the error repeats, look at the end of the file `build2.log`.
""",
m_res="RAM: {mem_gb:.0f} GB | cores: {cores} | free disk: {free_gb:.0f} GB",
m_lowram="⚠ Low RAM. Turn on High-RAM: Runtime → Change runtime type → High-RAM, then run this cell again.",
m_okram="✓ Enough memory. More cores means a faster build.",
c_clone="# Clone only if the folder does not exist yet, so that re-running does not delete what was already built.",
m_already="⚠ The build is already running (PID:",
m_already2="). Do not start it a second time.",
m_started="✓ Started in the background. Monitor progress with the next cell and do not close the notebook.",
m_prog="Progress: {done}/{total} jobs ({100*done/total:.1f}%) | elapsed: {el:.0f} min | log: {logs[-1]}",
m_nocounter="No counter in the log yet.",
m_proc="Process:",
m_run="running",
m_norun="not running",
m_still="→ Still running. Wait and run this cell again.",
m_done="✓ The build finished successfully. Continue with the next cell.",
m_fail="✗ The build ended with an error. Last lines of the log:\n",
m_unk="? The process is not running, but there is no success message either. Last lines:\n",
h7b="## 7. Monitor progress (refreshes every 5 minutes)",
p7b="The cell checks the state of the build every 5 minutes and refreshes its output until the build ends, successfully or with an error; then it stops by itself. While it runs, other cells wait. It can be stopped at any time with the ■ button next to the cell; that stops only the monitoring, not the build. To monitor again, run the cell again. The time in the output is UTC.",
m_upd="Updated: {now} (next check in 5 minutes; to stop: the ■ button next to the cell)",
m_stop="Automatic monitoring stopped. The build keeps running in the background; to monitor again, run the cell again.",
m_pass="✓ CHECK PASSED: all five theorems (including riemannHypothesis) depend only on propext, Classical.choice, Quot.sound.",
m_nopass="✗ Something is not as expected (number of theorems or axioms). Check that the build finished completely.",
name="GRH_Lean_check_EN.ipynb",
),
}

def build(lang):
    T = {k: (v.replace("\n", "\\n") if k.startswith("m_") else v) for k, v in TEXT[lang].items()}
    cells = []
    md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
    code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n"), metadata={"cellView": "form", "jupyter": {"source_hidden": True}}))

    md(T["title"]); md(T["intro"])

    md(T["h1"])
    code(f'''
import os, shutil

mem_gb = int(next(l for l in open("/proc/meminfo") if l.startswith("MemTotal")).split()[1]) / 1024 / 1024
cores = os.cpu_count()
free_gb = shutil.disk_usage("/content").free / 1e9
print(f"{T["m_res"]}")

if mem_gb < 24:
    print("{T["m_lowram"]}")
else:
    print("{T["m_okram"]}")
''')

    md(T["h2"])
    code(r'''
!curl -sSf https://elan.lean-lang.org/elan-init.sh | sh -s -- -y --default-toolchain none
import os
os.environ["PATH"] += ":/root/.elan/bin"
''')

    md(T["h3"] + "\n\n" + T["p3"])
    code(f'''
COMMIT = "72fead102f663d5c7a407964a13dc0cf9d977207"

{T["c_clone"]}
!test -d /content/grh-lean/.git || git clone -q https://github.com/lsernau/grh-lean.git /content/grh-lean
!cd /content/grh-lean && git checkout -q {{COMMIT}} && git log -1 --format="commit: %H"
%cd /content/grh-lean/grh-compact
!cat lean-toolchain
!lean --version
''')

    md(T["h4"] + "\n" + T["p4"])
    code("!cat src/Statements.lean")
    md(T["p4b"])

    md(T["h5"])
    code("!lake exe cache get")

    md(T["h6"] + "\n" + T["p6"])
    code(f'''
import subprocess, os
os.chdir("/content/grh-lean/grh-compact")

running = subprocess.run("pgrep -f '[l]ake build'", shell=True, capture_output=True, text=True).stdout.split()
if running:
    print("{T["m_already"]}", ", ".join(running), "{T["m_already2"]}")
else:
    for f in ("build.log", "build2.log"):
        if os.path.exists(f):
            os.remove(f)
    subprocess.Popen(
        "touch build.started; nohup sh -c 'lake build > build.log 2>&1; lake build > build2.log 2>&1' > /dev/null 2>&1 &",
        shell=True,
    )
    print("{T["m_started"]}")
''')

    md(T["h7b"] + "\n\n" + T["p7b"])
    code(f'''
import subprocess, os, re, time, datetime
from IPython.display import clear_output
os.chdir("/content/grh-lean/grh-compact")

def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True).stdout

try:
    while True:
        running = sh("pgrep -f '[l]ake build'").split()
        logs = [f for f in ("build.log", "build2.log") if os.path.exists(f) and os.path.getsize(f) > 0]
        logs.sort(key=os.path.getmtime)
        text = open(logs[-1], errors="ignore").read() if logs else ""
        clear_output(wait=True)
        now = datetime.datetime.now().strftime("%H:%M:%S UTC")
        nums = re.findall(r"\\[(\\d+)/(\\d+)\\]", text)
        if nums:
            done, total = map(int, nums[-1])
            st = os.path.getmtime("build.started") if os.path.exists("build.started") else None
            el = (((time.time() if running else os.path.getmtime(logs[-1])) - st) / 60) if st else 0
            print(f"{T["m_prog"]}")
        else:
            print("{T["m_nocounter"]}")
        print("{T["m_proc"]}", "{T["m_run"]}" if running else "{T["m_norun"]}")
        if running:
            print(f"{T["m_upd"]}")
            time.sleep(300)
            continue
        if "Build completed successfully" in text:
            print("{T["m_done"]}")
        elif ("error: build failed" in text) or ("✖" in text):
            print("{T["m_fail"]}")
            print("\\n".join(text.splitlines()[-25:]))
        else:
            print("{T["m_unk"]}")
            print("\\n".join(text.splitlines()[-15:]))
        break
except KeyboardInterrupt:
    print("{T["m_stop"]}")
''')

    md(T["h8"] + "\n" + T["p8"])
    code(f'''
import subprocess, os, re
os.chdir("/content/grh-lean/grh-compact")

out = subprocess.run("lake env lean scripts/PrintAxioms.lean 2>&1", shell=True, capture_output=True, text=True).stdout
print(out)

ALLOWED = {{"propext", "Classical.choice", "Quot.sound"}}
lines = [l for l in out.splitlines() if "depends on axioms" in l]
ok = len(lines) == 5
for l in lines:
    m = re.search(r"\\[(.*)\\]", l)
    axioms = {{a.strip() for a in m.group(1).split(",")}} if m else {{"?"}}
    if not axioms <= ALLOWED:
        ok = False

if ok:
    print("{T["m_pass"]}")
else:
    print("{T["m_nopass"]}")
''')

    md(T["hend"] + "\n" + T["pend"])

    nb = nbf.v4.new_notebook()
    nb["cells"] = cells
    nb["metadata"] = {
        "colab": {"provenance": [], "name": T["name"]},
        "kernelspec": {"name": "python3", "display_name": "Python 3"},
        "language_info": {"name": "python"},
    }
    for i, c in enumerate(nb["cells"]):
        c["id"] = "cell-%02d" % i   # deterministic ids: a rebuild gives identical files
    nbf.write(nb, os.path.join(HERE, T["name"]))
    print("written", T["name"], len(cells), "cells")

for lang in ("bg", "en"):
    build(lang)

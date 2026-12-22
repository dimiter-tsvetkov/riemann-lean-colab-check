import os
import nbformat as nbf

HERE = os.path.dirname(os.path.abspath(__file__))

EXP_BYTES = 5173283067
EXP_SHA = "e4e38359ab72d85b9ac058c768ca98c20b0538c9c99e23998e8748fa64b8297a"
THMS = "riemannHypothesis riemannZeta_eq_zero_re LFunction_ne_zero_of_half_lt_re LFunction_eq_zero_re LFunction_eq_zero_re_of_isPrimitive"
SUTH = "https://math.mit.edu/~drew/shortgrh/"

T = {
"bg": dict(
title="# Пълна проверка на доказателството на хипотезата на Риман в Lean: основна и допълнителни проверки",
intro=f"""Тази тетрадка съдържа основната проверка на компактната версия на доказателството (клетки 1–8) и след нея допълнителни проверки (клетки 9–17). Допълнителните проверки повтарят всички машинни проверки на компактната версия, публикувани от Andrew Sutherland (MIT): {SUTH}

**Какво се проверява**
1. **Повторна проверка на модулите** с `leanchecker`: ядрото на Lean преминава отново през всеки от компилираните модули на доказателството.
2. **Експорт на доказателството** в общ текстов формат и сравнение на отпечатъка му (SHA-256) с публикувания от Sutherland. Съвпадението означава, че компилирането е дало байт по байт същия резултат.
3. **Независими проверители** върху експорта: `con-ron`, `con-leche`, `lean4lean` и стандартното ядро на Lean (`leanchecker --from-export`). Те са написани отделно от Lean и проверяват доказателството наново.

**Защо всичко е в една тетрадка:** всяка тетрадка в Colab работи на собствена виртуална машина. Допълнителните проверки използват компилирания в клетки 1–8 проект, затова трябва да се изпълнят в същата тетрадка и в същата сесия.

**Препоръчителна машина:** *Runtime → Change runtime type* → **A100 GPU** с включено **High-RAM**, която в Colab дава **12 ядра** и около 83 GB RAM. При настоящото изпълнение Comparator (клетки 15–17) е изпълнен именно на такава машина; клетки 9–14 са изпълнени на процесор с High-RAM (8 ядра). С 12 ядра компилирането и проверките вървят осезаемо по-бързо, а цялата тетрадка отнема много часове.

**Ресурси и време:** клетки 1–8 изискват същото като основната тетрадка: поне 24 GB RAM; около 150 минути на процесор с High-RAM (51 GB, 8 ядра) или компилиране за около 82 минути на A100 GPU с High-RAM (83 GB, 12 ядра, около 8 изчислителни единици на час срещу 0,26). Допълнителните проверки изискват около 15 GB RAM в пиковия момент и около 6 GB свободен диск и при настоящото изпълнение отнеха около 2 ч 20 мин на 8 ядра; при Sutherland, на по-мощни машини, отделните стъпки отнемат от 1 до 33 минути.

**4. Comparator по избор (клетки 15–17):** `lake comparator --paranoid`. Авторите на хранилището grh-lean препоръчват за него около 64 GB RAM, но при настоящото изпълнение той не надхвърли около 13 GB и отне около 4 часа (A100 с High-RAM, 12 ядра). Машината с процесор и High-RAM също е достатъчна по памет; вж. бележката преди клетка 15.

Клетките се пускат по ред, като се изчаква всяка да приключи. Клетки 9–17 се пускат след като клетка 8 е показала „✓ ПРОВЕРКАТА МИНА“.""",
hx="# Допълнителни проверки",
h1="## 9. Предварителни условия",
p1="Проверява се дали проектът е компилиран, дали са налични нужните програми и колко памет и диск има.",
h2="## 10. Повторна проверка на модулите с `leanchecker`",
p2="За всеки от модулите на доказателството (очакват се 794) `leanchecker` зарежда компилирания резултат и го предава отново на ядрото на Lean. Проверката тече паралелно; изходът се опреснява на всеки 30 секунди. При Sutherland тази стъпка отнема около 12 минути.",
h3="## 11. Експорт и сравнение на отпечатъка",
p3=f"Доказателството на петте теореми се записва в общ текстов формат (около 5,2 GB) с `leanexport`, със същата команда като при Sutherland. После се изчисляват размерът и отпечатъкът SHA-256 и се сравняват с публикуваните: **{EXP_BYTES:,} байта**, `{EXP_SHA}`. При Sutherland експортът отнема около 5 минути.".replace("5,173,283,067", "5 173 283 067"),
h4="## 12. Независими проверители (във фонов режим)",
p4="Стартират се четири проверителя върху експорта: първо `con-ron` и `con-leche` (по няколко минути), след това едновременно `leanchecker --from-export` и `lean4lean` (по около половин час при Sutherland). Клетката приключва веднага, а проверката продължава във фонов режим. Разделът с тетрадката се държи отворен.",
h5="## 13. Следене на проверителите (опреснява се на всеки 2 минути)",
p5="Клетката показва състоянието на всеки проверител и спира сама, когато всички приключат. Спира се по всяко време с бутона ■; това не спира проверителите.",
h6="## 14. Обобщение",
p6="Обобщение на всички допълнителни проверки.",
hend="## Какво означава резултатът",
pend="""**Ако всички редове са с ✓**, доказателството е прието не само от стандартното ядро на Lean, но и от независимо написани проверители, а експортът съвпада байт по байт с публикувания от Sutherland. Заедно с Comparator (клетки 15–17) това е повторение на всички машинни проверки на компактната версия.

**Comparator (клетки 15–17).** Ако клетка 17 покаже „✓ COMPARATOR ПРИЕ ДОКАЗАТЕЛСТВОТО“, машинно е потвърдено и че доказаните теореми съвпадат точно с формулировките в `Challenge.lean` и използват само разрешените аксиоми. Ако проверката спре поради недостиг на памет, това не говори нищо срещу доказателството; нужна е машина с повече памет.

**Ако отпечатъкът не съвпада, но проверителите приемат експорта**, доказателството пак е прието, но компилирането е дало различен по байтове експорт. Причината трябва да се изясни отделно; възможно е например различие във версията на някоя програма.""",
m_noproj="✗ Проектът не е намерен. Първо се изпълняват клетки 1–8 от тази тетрадка.",
m_nobuild="✗ Не е намерено съобщение за успешно компилиране. Първо се изпълняват клетки 1–8 от тази тетрадка.",
m_buildok="✓ Проектът е компилиран.",
m_tools="Програми в инструментариума на Lean:",
m_missing="липсва",
m_res="RAM: {mem:.0f} GB | ядра: {cores} | свободен диск: {disk:.0f} GB",
m_ready="✓ Всичко е готово за допълнителните проверки.",
m_notready="⚠ Някое от условията не е изпълнено. Проверките, които зависят от липсваща програма, ще бъдат пропуснати.",
m_mods="Модули за проверка: {n} (очакват се 794)",
m_prog="Проверени: {done}/{n} | ✓ {ok} | ✗ {fail} | {mins:.0f} мин",
m_replay_ok="✓ Всички {n} модула са приети от ядрото на Lean.",
m_replay_fail="✗ {fail} модула не са приети. Първите от тях:",
m_skip="Пропуснато: липсва програмата {t}.",
m_exp_run="Експортът тече… записани {gb:.2f} GB | {mins:.0f} мин",
m_exp_fail="✗ Експортът завърши с грешка. Последните редове от съобщенията:",
m_exp_done="Експорт: {b} байта",
m_sha="SHA-256: {h}",
m_match="✓ Експортът съвпада байт по байт с публикувания от Sutherland.",
m_nomatch="⚠ Отпечатъкът се различава от публикувания. Проверителите в следващата клетка пак могат да приемат експорта; вж. бележката в края.",
m_started="✓ Проверителите са стартирани във фонов режим. Състоянието се следи със следващата клетка.",
m_already="⚠ Проверителите вече работят. Не се стартират повторно.",
m_noexport="✗ Няма експорт. Първо се изпълнява клетка 11.",
m_upd="Обновено: {now} UTC (следваща проверка след 2 минути; спиране: бутонът ■)",
m_alldone="✓ Всички проверители приключиха. Продължава се с клетка 14.",
m_stop="Следенето е спряно. Проверителите продължават във фонов режим.",
m_min="мин", st_wait="чака", st_run="работи", st_ok="приет", st_fail="отхвърлен (код {c})", st_skip="пропуснат",
s_title="Обобщение на допълнителните проверки",
s_replay="Повторна проверка на модулите (leanchecker)",
s_export="Експорт, съвпадение със Sutherland",
s_all="✓ ВСИЧКИ ДОПЪЛНИТЕЛНИ ПРОВЕРКИ МИНАХА.",
s_some="Не всички проверки минаха или не всички са изпълнени; вж. редовете по-горе.",
s_na="не е изпълнено",
hc="# Comparator (`lake comparator --paranoid`)",
pc="""`lake comparator --paranoid` сравнява машинно петте доказани теореми с формулировките в `Challenge.lean` (същите теореми, със `sorry` вместо доказателство), проверява, че се използват само трите разрешени аксиоми, и проверява доказателството отново със стандартното ядро на Lean в параноичен режим и с nanoda. Командата е същата като при Sutherland.

**Важно за ресурсите.** Авторите на хранилището grh-lean препоръчват около 64 GB RAM и няколко часа. Машината с процесор и High-RAM в Colab има около 51 GB, а A100 с High-RAM около 83 GB. При Sutherland тя отнема 2 ч 11 мин до 2 ч 32 мин на машини със 128 GB и повече; на 8 ядра може да отнеме значително повече. Пиковата памет не е публикувана; при настоящото изпълнение (A100 с High-RAM, 12 ядра) тя не надхвърли около 13 GB, а проверката отне около 4 часа.

**Застъпване с клетки 12–14.** Comparator пуска сам и проверителите от клетки 12–13 (`con-ron`, `con-leche`, `lean4lean`, стандартното ядро), а освен тях nanoda и параноичното ядро. Клетки 12–14 дават същия резултат по-бързо, върху експорта от клетка 11. Клетки 10 и 11 не се покриват от Comparator.

**Изолирана среда.** Comparator изпълнява компилирането в изолирана среда (`bwrap`). Ако тя не може да се създаде в Colab, клетка 15 използва заместител, който изпълнява командите без изолация, както са постъпили и авторите на хранилището grh-lean (README: „with a stand-in for its sandbox“). Заместителят не влияе на самата проверка, а само премахва защитата срещу код, който би се опитал да повлияе на проверката отвън.""",
h15="## 15. Comparator: предварителни условия",
p15="Проверява се дали `nanoda_bin` е в инструментариума, инсталира се `bwrap` и се проверява дали работи. Ако не работи, се подготвя заместител.",
h16="## 16. Стартиране на Comparator (във фонов режим)",
p16="Клетката приключва веднага, а проверката продължава във фонов режим. Разделът с тетрадката се държи отворен.",
h17="## 17. Следене на Comparator (опреснява се на всеки 5 минути)",
p17="Клетката показва времето, използваната памет и последните редове от лога и спира сама в края. Спира се по всяко време с бутона ■; това не спира проверката.",
c_nanoda="nanoda_bin в инструментариума:",
c_bwrap_ok="✓ bwrap работи: проверката ще се изпълни в изолирана среда.",
c_bwrap_no="⚠ bwrap не може да създаде изолирана среда в Colab (това е очаквано). Поставен е заместител без изолация, както при авторите на хранилището grh-lean. Проверка на заместителя:",
c_mem="RAM: {mem:.0f} GB. Авторите на хранилището grh-lean препоръчват около 64 GB, но при настоящото изпълнение Comparator не надхвърли около 13 GB, така че паметта би трябвало да стигне.",
c_mem_ok="✓ RAM: {mem:.0f} GB.",
c_ready="Може да се продължи с клетка 16.",
c_started="✓ Comparator е стартиран във фонов режим. Състоянието се следи с клетка 17.",
c_already="⚠ Comparator вече работи. Не се стартира повторно.",
c_run="работи | {mins:.0f} мин | използвана RAM: {used:.1f} GB от {tot:.0f} GB",
c_last="Последни редове от лога:",
c_ok="✓ COMPARATOR ПРИЕ ДОКАЗАТЕЛСТВОТО („Your solution is okay!“).",
c_fail="✗ Comparator завърши без потвърждение (код {c}). Последните редове от лога са по-горе.",
c_oom="Възможна причина: недостиг на памет (кодът 137 обикновено означава, че процесът е спрян от системата).",
c_nolog="Comparator не е стартиран. Първо се изпълнява клетка 16.",

),
"en": dict(
title="# Full check of the proof of the Riemann Hypothesis in Lean: main and extra checks",
intro=f"""This notebook contains the main check of the compact edition of the proof (cells 1–8) followed by extra checks (cells 9–17). The extra checks repeat all the machine checks of the compact edition published by Andrew Sutherland (MIT): {SUTH}

**What is checked**
1. **Module replay** with `leanchecker`: Lean's kernel goes again through each compiled module of the proof.
2. **Export of the proof** into a common text format and comparison of its fingerprint (SHA-256) with the one published by Sutherland. A match means the build produced byte-for-byte the same result.
3. **Independent checkers** on the export: `con-ron`, `con-leche`, `lean4lean` and Lean's standard kernel (`leanchecker --from-export`). They are written separately from Lean and check the proof again.

**Why everything is in one notebook:** each Colab notebook runs on its own virtual machine. The extra checks use the project built in cells 1–8, so they must run in the same notebook and the same session.

**Recommended machine:** *Runtime → Change runtime type* → **A100 GPU** with **High-RAM** on, which in Colab gives **12 cores** and about 83 GB of RAM. In this run Comparator (cells 15–17) ran on exactly such a machine; cells 9–14 ran on CPU with High-RAM (8 cores). With 12 cores the build and the checks run noticeably faster, and the whole notebook takes many hours.

**Resources and time:** cells 1–8 need the same as the main notebook: at least 24 GB of RAM; about 150 minutes on CPU with High-RAM (51 GB, 8 cores), or a build in about 82 minutes on an A100 GPU with High-RAM (83 GB, 12 cores, about 8 compute units per hour versus 0.26). The extra checks need about 15 GB of RAM at peak and about 6 GB of free disk and took about 2 h 20 min on 8 cores in this run; for Sutherland, on more powerful machines, the individual steps take 1 to 33 minutes.

**4. Optional Comparator (cells 15–17):** `lake comparator --paranoid`. The authors of the grh-lean repository recommend about 64 GB of RAM for it, but in this run it did not exceed about 13 GB and took about 4 hours (A100 with High-RAM, 12 cores). The CPU machine with High-RAM also has enough memory; see the note before cell 15.

Run the cells in order and wait for each to finish. Run cells 9–17 after cell 8 has shown “✓ CHECK PASSED”.""",
hx="# Extra checks",
h1="## 9. Prerequisites",
p1="Checks that the project is built, that the needed programs are available, and how much memory and disk there is.",
h2="## 10. Module replay with `leanchecker`",
p2="For each module of the proof (794 expected), `leanchecker` loads the compiled result and passes it to Lean's kernel again. The check runs in parallel; the output refreshes every 30 seconds. For Sutherland this step takes about 12 minutes.",
h3="## 11. Export and fingerprint comparison",
p3=f"The proof of the five theorems is written in a common text format (about 5.2 GB) with `leanexport`, using the same command as Sutherland. Then its size and SHA-256 fingerprint are computed and compared with the published ones: **{EXP_BYTES:,} bytes**, `{EXP_SHA}`. For Sutherland the export takes about 5 minutes.",
h4="## 12. Independent checkers (in the background)",
p4="Four checkers are started on the export: first `con-ron` and `con-leche` (a few minutes each), then `leanchecker --from-export` and `lean4lean` together (about half an hour each for Sutherland). The cell finishes at once and the check keeps running in the background. Keep the notebook tab open.",
h5="## 13. Monitoring the checkers (refreshes every 2 minutes)",
p5="The cell shows the state of each checker and stops by itself when all have finished. Stop it at any time with the ■ button; that does not stop the checkers.",
h6="## 14. Summary",
p6="A summary of all extra checks.",
hend="## What the result means",
pend="""**If every line has ✓**, the proof is accepted not only by Lean's standard kernel but also by independently written checkers, and the export matches the one published by Sutherland byte for byte. Together with Comparator (cells 15–17), this repeats all the machine checks of the compact edition.

**Comparator (cells 15–17).** If cell 17 shows “✓ COMPARATOR ACCEPTED THE PROOF”, it is also confirmed by machine that the proved theorems match the statements in `Challenge.lean` exactly and use only the permitted axioms. If the check stops for lack of memory, that says nothing against the proof; a machine with more memory is needed.

**If the fingerprint does not match but the checkers accept the export**, the proof is still accepted, but the build produced an export that differs in its bytes. The reason has to be found separately; one possibility is a different version of some program.""",
m_noproj="✗ The project was not found. Run cells 1–8 of this notebook first.",
m_nobuild="✗ No successful-build message found. Run cells 1–8 of this notebook first.",
m_buildok="✓ The project is built.",
m_tools="Programs in the Lean toolchain:",
m_missing="missing",
m_res="RAM: {mem:.0f} GB | cores: {cores} | free disk: {disk:.0f} GB",
m_ready="✓ Everything is ready for the extra checks.",
m_notready="⚠ A prerequisite is not met. Checks that depend on a missing program will be skipped.",
m_mods="Modules to check: {n} (794 expected)",
m_prog="Checked: {done}/{n} | ✓ {ok} | ✗ {fail} | {mins:.0f} min",
m_replay_ok="✓ All {n} modules were accepted by Lean's kernel.",
m_replay_fail="✗ {fail} modules were not accepted. The first of them:",
m_skip="Skipped: the program {t} is missing.",
m_exp_run="Export running… written {gb:.2f} GB | {mins:.0f} min",
m_exp_fail="✗ The export ended with an error. The last lines of the messages:",
m_exp_done="Export: {b:,} bytes",
m_sha="SHA-256: {h}",
m_match="✓ The export matches the one published by Sutherland byte for byte.",
m_nomatch="⚠ The fingerprint differs from the published one. The checkers in the next cell may still accept the export; see the note at the end.",
m_started="✓ The checkers were started in the background. Monitor them with the next cell.",
m_already="⚠ The checkers are already running. Not starting them again.",
m_noexport="✗ No export. Run cell 11 first.",
m_upd="Updated: {now} UTC (next check in 2 minutes; to stop: the ■ button)",
m_alldone="✓ All checkers have finished. Continue with cell 14.",
m_stop="Monitoring stopped. The checkers keep running in the background.",
m_min="min", st_wait="waiting", st_run="running", st_ok="accepted", st_fail="rejected (code {c})", st_skip="skipped",
s_title="Summary of the extra checks",
s_replay="Module replay (leanchecker)",
s_export="Export, match with Sutherland",
s_all="✓ ALL EXTRA CHECKS PASSED.",
s_some="Not all checks passed or not all were run; see the lines above.",
s_na="not run",
hc="# Comparator (`lake comparator --paranoid`)",
pc="""`lake comparator --paranoid` compares the five proved theorems by machine with the statements in `Challenge.lean` (the same theorems, with `sorry` in place of proofs), checks that only the three permitted axioms are used, and checks the proof again with Lean's standard kernel in paranoid mode and with nanoda. The command is the same as Sutherland's.

**About resources.** The authors of the grh-lean repository recommend about 64 GB of RAM and a few hours. The CPU machine with High-RAM in Colab has about 51 GB, the A100 with High-RAM about 83 GB. For Sutherland it took 2 h 11 min to 2 h 32 min on machines with 128 GB or more; on 8 cores it may take considerably longer. Peak memory has not been published; in this run (A100 with High-RAM, 12 cores) it did not exceed about 13 GB and the check took about 4 hours.

**Overlap with cells 12–14.** Comparator also runs the checkers of cells 12–13 (`con-ron`, `con-leche`, `lean4lean`, the standard kernel), plus nanoda and the paranoid kernel. Cells 12–14 give the same result faster, on the export from cell 11. Cells 10 and 11 are not covered by Comparator.

**Isolated environment.** Comparator runs the build in an isolated environment (`bwrap`). If that cannot be created in Colab, cell 15 uses a stand-in that runs the commands without isolation, as the authors of the grh-lean repository did (README: “with a stand-in for its sandbox”). The stand-in does not affect the check itself; it only removes the protection against code that would try to influence the check from outside.""",
h15="## 15. Comparator: prerequisites",
p15="Checks that `nanoda_bin` is in the toolchain, installs `bwrap` and checks that it works. If it does not, a stand-in is prepared.",
h16="## 16. Start Comparator (in the background)",
p16="The cell finishes at once and the check keeps running in the background. Keep the notebook tab open.",
h17="## 17. Monitoring Comparator (refreshes every 5 minutes)",
p17="The cell shows the time, the memory used and the last lines of the log, and stops by itself at the end. Stop it at any time with the ■ button; that does not stop the check.",
c_nanoda="nanoda_bin in the toolchain:",
c_bwrap_ok="✓ bwrap works: the check will run in an isolated environment.",
c_bwrap_no="⚠ bwrap cannot create an isolated environment in Colab (this is expected). A stand-in without isolation was installed, as the authors of the grh-lean repository did. Stand-in check:",
c_mem="RAM: {mem:.0f} GB. The authors of the grh-lean repository recommend about 64 GB, but in this run Comparator did not exceed about 13 GB, so memory should be enough.",
c_mem_ok="✓ RAM: {mem:.0f} GB.",
c_ready="You can continue with cell 16.",
c_started="✓ Comparator was started in the background. Monitor it with cell 17.",
c_already="⚠ Comparator is already running. Not starting it again.",
c_run="running | {mins:.0f} min | RAM used: {used:.1f} GB of {tot:.0f} GB",
c_last="Last lines of the log:",
c_ok="✓ COMPARATOR ACCEPTED THE PROOF (“Your solution is okay!”).",
c_fail="✗ Comparator ended without confirmation (code {c}). The last lines of the log are above.",
c_oom="Possible cause: lack of memory (code 137 usually means the process was stopped by the system).",
c_nolog="Comparator has not been started. Run cell 16 first.",

),
}

COMMON = '''import os, subprocess, glob, time, datetime, hashlib, re
P = "/content/grh-lean/grh-compact"
X = "/content/extra"
os.makedirs(X, exist_ok=True)
if os.path.isdir(P):
    os.chdir(P)
os.environ["PATH"] = "/root/.elan/bin:" + os.environ["PATH"]
_pre = subprocess.run("lean --print-prefix", shell=True, capture_output=True, text=True).stdout.strip()
TC = _pre + "/bin" if _pre else ""
if TC and TC not in os.environ["PATH"]:
    os.environ["PATH"] = TC + ":" + os.environ["PATH"]
def have(t):
    return bool(TC) and os.path.exists(os.path.join(TC, t))
'''


def build(lang):
    t = T[lang]
    cells = []
    md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
    code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n"), metadata={"cellView": "form", "jupyter": {"source_hidden": True}}))
    q = lambda k: repr(t[k])

    md(t["title"])
    md(t["intro"])
    main = nbf.read(os.path.join(HERE, "GRH_Lean_check_%s.ipynb" % lang.upper()), as_version=4)
    cells.extend(main.cells[2:-1])
    md(t["hx"])

    md(t["h1"] + "\n\n" + t["p1"])
    code(COMMON + f'''
import shutil
ok = True
if not os.path.isdir(P):
    print({q("m_noproj")}); ok = False
else:
    txt = "".join(open(f, errors="ignore").read() for f in ("build.log", "build2.log") if os.path.exists(f))
    if "Build completed successfully" in txt:
        print({q("m_buildok")})
    else:
        print({q("m_nobuild")}); ok = False
print({q("m_tools")}, TC or "?")
for tool in ("leanchecker", "leanexport", "con-ron", "con-leche", "lean4lean"):
    print("  ", tool.ljust(12), "✓" if have(tool) else "✗ " + {q("m_missing")})
    if not have(tool):
        ok = False
mem = int(next(l for l in open("/proc/meminfo") if l.startswith("MemTotal")).split()[1]) / 1024 / 1024
print({q("m_res")}.format(mem=mem, cores=os.cpu_count(), disk=shutil.disk_usage("/content").free / 1e9))
print({q("m_ready")} if ok else {q("m_notready")})
''')

    md(t["h2"] + "\n\n" + t["p2"])
    code(COMMON + f'''
from IPython.display import clear_output
mods = sorted(os.path.relpath(f, "src")[:-5].replace("/", ".") for f in glob.glob("src/**/*.lean", recursive=True))
open(X + "/modules.txt", "w").write("\\n".join(mods) + "\\n")
n = len(mods)
out = X + "/replay.txt"
if not have("leanchecker"):
    print({q("m_skip")}.format(t="leanchecker"))
else:
    jobs = max(1, (os.cpu_count() or 2) - 1)
    cmd = ("ulimit -s unlimited; cat %s/modules.txt | xargs -P %d -I{{}} sh -c "
           "'if lake env leanchecker {{}} > /dev/null 2>&1; then echo \\"{{}} ok\\"; else echo \\"{{}} FAIL\\"; fi' > %s" % (X, jobs, out))
    t0 = time.time()
    proc = subprocess.Popen(cmd, shell=True, executable="/bin/bash")
    def show():
        lines = open(out).read().split("\\n") if os.path.exists(out) else []
        okc = sum(1 for l in lines if l.endswith(" ok")); fl = [l[:-5] for l in lines if l.endswith(" FAIL")]
        clear_output(wait=True)
        print({q("m_mods")}.format(n=n))
        print({q("m_prog")}.format(done=okc + len(fl), n=n, ok=okc, fail=len(fl), mins=(time.time() - t0) / 60))
        return okc, fl
    while proc.poll() is None:
        show(); time.sleep(30)
    okc, fl = show()
    if not fl and okc == n:
        print({q("m_replay_ok")}.format(n=n))
    else:
        print({q("m_replay_fail")}.format(fail=n - okc))
        print("\\n".join(fl[:20]))
''')

    md(t["h3"] + "\n\n" + t["p3"])
    code(COMMON + f'''
from IPython.display import clear_output
EXP_BYTES = {EXP_BYTES}
EXP_SHA = "{EXP_SHA}"
sol = X + "/solution.ndjson"
if not have("leanexport"):
    print({q("m_skip")}.format(t="leanexport"))
else:
    cmd = "ulimit -s unlimited; lake env leanexport Main -- {THMS} > %s 2> %s/export.err" % (sol, X)
    t0 = time.time()
    proc = subprocess.Popen(cmd, shell=True, executable="/bin/bash")
    while proc.poll() is None:
        clear_output(wait=True)
        gb = os.path.getsize(sol) / 1e9 if os.path.exists(sol) else 0
        print({q("m_exp_run")}.format(gb=gb, mins=(time.time() - t0) / 60))
        time.sleep(30)
    clear_output(wait=True)
    if proc.returncode != 0:
        print({q("m_exp_fail")})
        print("\\n".join(open(X + "/export.err", errors="ignore").read().splitlines()[-15:]))
    else:
        size = os.path.getsize(sol)
        h = hashlib.sha256()
        with open(sol, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 24), b""):
                h.update(chunk)
        sha = h.hexdigest()
        print({q("m_exp_done")}.format(b=size))
        print({q("m_sha")}.format(h=sha))
        match = (size == EXP_BYTES and sha == EXP_SHA)
        open(X + "/export_match.txt", "w").write("yes" if match else "no")
        print({q("m_match")} if match else {q("m_nomatch")})
''')

    md(t["h4"] + "\n\n" + t["p4"])
    code(COMMON + f'''
sol = X + "/solution.ndjson"
running = subprocess.run("pgrep -f '[r]un_checkers.sh'", shell=True, capture_output=True, text=True).stdout.split()
if running:
    print({q("m_already")})
elif not os.path.exists(sol) or os.path.getsize(sol) == 0:
    print({q("m_noexport")})
else:
    for f in glob.glob(X + "/chk-*.log") + [X + "/ALL_DONE"]:
        if os.path.exists(f):
            os.remove(f)
    script = """export PATH=%s:$PATH
cd %s
ulimit -s unlimited
run() {{ n=$1; shift; if ! command -v "$1" > /dev/null; then echo "skip" > chk-$n.log; return; fi
  echo "start $(date -u +%%s)" > chk-$n.log; "$@" >> chk-$n.log 2>&1; echo "exit=$? $(date -u +%%s)" >> chk-$n.log; }}
run con-ron con-ron solution.ndjson
run con-leche con-leche solution.ndjson
run leanchecker leanchecker --from-export solution.ndjson &
run lean4lean lean4lean --import solution.ndjson &
wait
touch ALL_DONE
""" % (TC, X)
    open(X + "/run_checkers.sh", "w").write(script)
    subprocess.Popen("nohup bash %s/run_checkers.sh > /dev/null 2>&1 &" % X, shell=True)
    print({q("m_started")})
''')

    md(t["h5"] + "\n\n" + t["p5"])
    code(COMMON + f'''
from IPython.display import clear_output
NAMES = ("con-ron", "con-leche", "leanchecker", "lean4lean")
def state(n):
    f = X + "/chk-" + n + ".log"
    if not os.path.exists(f):
        return {q("st_wait")}, None
    txt = open(f, errors="ignore").read()
    if txt.startswith("skip"):
        return {q("st_skip")}, None
    m0 = re.search(r"^start (\\d+)", txt, re.M); m1 = re.search(r"^exit=(\\d+) (\\d+)", txt, re.M)
    if m1:
        c = int(m1.group(1)); mins = (int(m1.group(2)) - int(m0.group(1))) / 60
        return ({q("st_ok")} if c == 0 else {q("st_fail")}.format(c=c)) + " | %.0f " % mins + {q("m_min")}, c
    mins = (time.time() - int(m0.group(1))) / 60 if m0 else 0
    return {q("st_run")} + " | %.0f " % mins + {q("m_min")}, None
try:
    while True:
        clear_output(wait=True)
        for n in NAMES:
            print(n.ljust(12), state(n)[0])
        if os.path.exists(X + "/ALL_DONE"):
            print({q("m_alldone")}); break
        print({q("m_upd")}.format(now=datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S")))
        time.sleep(120)
except KeyboardInterrupt:
    print({q("m_stop")})
''')

    md(t["h6"] + "\n\n" + t["p6"])
    code(COMMON + f'''
rows = []; allok = True
rp = X + "/replay.txt"
mods = open(X + "/modules.txt").read().split() if os.path.exists(X + "/modules.txt") else []
if os.path.exists(rp):
    lines = open(rp).read().split("\\n")
    okc = sum(1 for l in lines if l.endswith(" ok"))
    good = bool(mods) and okc == len(mods)
    rows.append(("✓" if good else "✗", {q("s_replay")}, "%d/%d" % (okc, len(mods))))
else:
    good = False; rows.append(("–", {q("s_replay")}, {q("s_na")}))
allok &= good
mf = X + "/export_match.txt"
if os.path.exists(mf):
    good = open(mf).read().strip() == "yes"
    rows.append(("✓" if good else "⚠", {q("s_export")}, "SHA-256"))
else:
    good = False; rows.append(("–", {q("s_export")}, {q("s_na")}))
allok &= good
for n in ("con-ron", "con-leche", "leanchecker", "lean4lean"):
    f = X + "/chk-" + n + ".log"
    txt = open(f, errors="ignore").read() if os.path.exists(f) else ""
    m = re.search(r"^exit=(\\d+)", txt, re.M)
    good = bool(m) and m.group(1) == "0"
    note = next((l for l in txt.splitlines() if "accept" in l.lower()), "") or ("exit=" + m.group(1) if m else {q("s_na")})
    rows.append(("✓" if good else ("✗" if m else "–"), n, note.strip()[:90]))
    allok &= good
print({q("s_title")})
print()
for mark, name, note in rows:
    print(mark, name.ljust(46), note)
print()
print({q("s_all")} if allok else {q("s_some")})
''')

    md(t["hc"] + "\n\n" + t["pc"])
    md(t["h15"] + "\n\n" + t["p15"])
    code(COMMON + f'''
import shutil
STANDIN = '#!/usr/bin/env python3\\n# Stand-in for bwrap: runs the command without isolation (as in the project\\'s README).\\nimport os, sys\\na = sys.argv[1:]\\nN0 = {{"--unshare-all","--unshare-user","--unshare-user-try","--unshare-ipc","--unshare-pid","--unshare-net","--unshare-uts","--unshare-cgroup","--unshare-cgroup-try","--share-net","--die-with-parent","--new-session","--as-pid-1","--clearenv","--disable-userns","--assert-userns-disabled"}}\\nN2 = {{"--bind","--ro-bind","--dev-bind","--bind-try","--ro-bind-try","--dev-bind-try","--symlink","--setenv","--file","--bind-data","--ro-bind-data","--chmod"}}\\ncwd = None; env = dict(os.environ); i = 0\\nwhile i < len(a):\\n    x = a[i]\\n    if x == "--":\\n        i += 1; break\\n    if not x.startswith("--"):\\n        break\\n    if x in N0:\\n        i += 1\\n    elif x in N2:\\n        if x == "--setenv":\\n            env[a[i+1]] = a[i+2]\\n        i += 3\\n    else:\\n        if x == "--chdir":\\n            cwd = a[i+1]\\n        elif x == "--unsetenv":\\n            env.pop(a[i+1], None)\\n        i += 2\\ncmd = a[i:]\\nif cwd:\\n    os.chdir(cwd)\\nos.execvpe(cmd[0], cmd, env)\\n'
print({q("c_nanoda")}, "✓" if have("nanoda_bin") else "✗ " + {q("m_missing")})
subprocess.run("apt-get -qq install -y bubblewrap > /dev/null 2>&1", shell=True)
works = subprocess.run("bwrap --unshare-all --die-with-parent --ro-bind / / --dev /dev --proc /proc true", shell=True, capture_output=True).returncode == 0
if not works:
    if os.path.exists("/usr/bin/bwrap") and not os.path.exists("/usr/bin/bwrap.real"):
        os.rename("/usr/bin/bwrap", "/usr/bin/bwrap.real")
    open("/usr/bin/bwrap", "w").write(STANDIN); os.chmod("/usr/bin/bwrap", 0o755)
    t = subprocess.run("bwrap --unshare-all --ro-bind / / --dev /dev --proc /proc --chdir /tmp -- pwd", shell=True, capture_output=True, text=True).stdout.strip()
    print({q("c_bwrap_no")}, "✓" if t == "/tmp" else "✗ " + t)
else:
    print({q("c_bwrap_ok")})
mem = int(next(l for l in open("/proc/meminfo") if l.startswith("MemTotal")).split()[1]) / 1024 / 1024
print(({q("c_mem")} if mem < 64 else {q("c_mem_ok")}).format(mem=mem))
print({q("c_ready")})
''')

    md(t["h16"] + "\n\n" + t["p16"])
    code(COMMON + f'''
running = subprocess.run("pgrep -f '[r]un_comparator.sh'", shell=True, capture_output=True, text=True).stdout.split()
if running:
    print({q("c_already")})
else:
    for f in (X + "/comparator.log", X + "/comparator.done"):
        if os.path.exists(f):
            os.remove(f)
    pre = ""
    script = """cd %s
export PATH=%s%s:$PATH
ulimit -s unlimited
ulimit -n 65536 2>/dev/null
echo "start $(date -u +%%s)" > %s/comparator.log
lake comparator --paranoid >> %s/comparator.log 2>&1
echo "exit=$? $(date -u +%%s)" >> %s/comparator.log
touch %s/comparator.done
""" % (P, pre, TC, X, X, X, X)
    open(X + "/run_comparator.sh", "w").write(script)
    subprocess.Popen("nohup bash %s/run_comparator.sh > /dev/null 2>&1 &" % X, shell=True)
    time.sleep(3)
    print({q("c_started")})
''')

    md(t["h17"] + "\n\n" + t["p17"])
    code(COMMON + f'''
from IPython.display import clear_output
log = X + "/comparator.log"
def meminfo():
    d = dict((l.split(":")[0], int(l.split()[1])) for l in open("/proc/meminfo"))
    return (d["MemTotal"] - d["MemAvailable"]) / 1048576, d["MemTotal"] / 1048576
if not os.path.exists(log):
    print({q("c_nolog")})
else:
    try:
        while True:
            txt = open(log, errors="ignore").read()
            m0 = re.search(r"^start (\\d+)", txt, re.M); m1 = re.search(r"^exit=(\\d+) (\\d+)", txt, re.M)
            clear_output(wait=True)
            lines = [l for l in txt.splitlines() if not l.startswith(("start ", "exit="))]
            if m1:
                print({q("c_last")}); print("\\n".join(lines[-15:])); print()
                c = int(m1.group(1))
                if c == 0 and "Your solution is okay" in txt:
                    print({q("c_ok")})
                else:
                    print({q("c_fail")}.format(c=c))
                    if c == 137:
                        print({q("c_oom")})
                open(X + "/comparator_result.txt", "w").write("ok" if (c == 0 and "Your solution is okay" in txt) else "fail")
                break
            used, tot = meminfo()
            print({q("c_run")}.format(mins=(time.time() - int(m0.group(1))) / 60 if m0 else 0, used=used, tot=tot))
            print({q("c_last")}); print("\\n".join(lines[-8:]))
            print({q("m_upd")}.format(now=datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S")).replace("2 ", "5 ", 1))
            time.sleep(300)
    except KeyboardInterrupt:
        print({q("m_stop")})
''')

    md(t["hend"] + "\n\n" + t["pend"])
    nb = nbf.v4.new_notebook()
    nb.cells = cells
    nb.metadata = {"kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"},
                   "colab": {"provenance": []}}
    return nb


if __name__ == "__main__":
    for lang, fn in (("bg", "GRH_Lean_full_check_BG.ipynb"), ("en", "GRH_Lean_full_check_EN.ipynb")):
        nb = build(lang)
        for i, c in enumerate(nb.cells):
            c["id"] = "cell-%02d" % i   # deterministic ids
        nbf.validate(nb)
        nbf.write(nb, os.path.join(HERE, fn))
        print("wrote", fn, len(nb.cells))

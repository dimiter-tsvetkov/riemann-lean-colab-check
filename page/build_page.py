import html, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__)) + os.sep
TITLE_BG = "Проверка на доказателството на хипотезата на Риман с помощта на Claude, Lean и Colab"
TITLE_EN = "Checking the proof of the Riemann Hypothesis with Claude, Lean and Colab"


def code_cells(path):
    nb = json.load(open(path, encoding="utf8"))
    return ["".join(c["source"]) if isinstance(c["source"], list) else c["source"]
            for c in nb["cells"] if c["cell_type"] == "code"]


CODE = {"bg": code_cells(ROOT + "GRH_Lean_check_BG.ipynb"),
        "en": code_cells(ROOT + "GRH_Lean_check_EN.ipynb")}
assert len(CODE["bg"]) == 8 and len(CODE["en"]) == 8
STATEMENTS = open(ROOT + "third_party/grh-lean/Statements.lean", encoding="utf8").read().rstrip("\n")


# ------------------------------------------------------------------ helpers
def esc(s):
    return html.escape(s, quote=False)


def sp(bg, en):
    return '<span class="l-bg" lang="bg">' + bg + '</span><span class="l-en" lang="en">' + en + '</span>'


def tw(tag, bg, en, cls=""):
    c = (" " + cls) if cls else ""
    return ('<%s class="l-bg%s" lang="bg">%s</%s><%s class="l-en%s" lang="en">%s</%s>'
            % (tag, c, bg, tag, tag, c, en, tag))


def P(bg, en):
    return tw("p", bg, en)


def ul(items, tag="ul"):
    b = "".join("<li>" + x + "</li>" for x, _ in items)
    e = "".join("<li>" + y + "</li>" for _, y in items)
    return ('<%s class="l-bg" lang="bg">%s</%s><%s class="l-en" lang="en">%s</%s>' % (tag, b, tag, tag, e, tag))


def ol(items):
    return ul(items, "ol")


def table(head, rows, cls=""):
    """head = (bg_cells, en_cells); rows = list of (bg_cells, en_cells)"""
    def one(idx, lang):
        th = "".join("<th>" + h + "</th>" for h in head[idx])
        trs = "".join("<tr>" + "".join("<td>" + c + "</td>" for c in r[idx]) + "</tr>" for r in rows)
        thead = ("<thead><tr>%s</tr></thead>" % th) if head[idx] else ""
        return ('<table class="l-%s %s" lang="%s">%s<tbody>%s</tbody></table>'
                % (lang, cls, lang, thead, trs))
    return '<div class="tablewrap">' + one(0, "bg") + one(1, "en") + "</div>"


def code_block(src):
    return ('<div class="codewrap"><button class="copy" type="button">' + sp("Копиране", "Copy")
            + "</button><pre><code>" + esc(src) + "</code></pre></div>")


def code_pair(i):
    return ('<div class="l-bg" lang="bg">' + code_block(CODE["bg"][i]) + "</div>"
            '<div class="l-en" lang="en">' + code_block(CODE["en"][i]) + "</div>")


def out_block(src):
    return '<pre class="term"><code>' + esc(src) + "</code></pre>"


def out_pair(bg, en):
    return ('<div class="l-bg" lang="bg">' + out_block(bg) + "</div>"
            '<div class="l-en" lang="en">' + out_block(en) + "</div>")


def callout(kind, tb, te, bb, be):
    title = ('<p class="callout-title">%s</p>' % sp(tb, te)) if tb else ""
    return ('<aside class="callout %s">%s%s</aside>'
            % (kind, title, tw("div", bb, be, "callout-body")))


def h2(id_, bg, en):
    return '<h2 id="%s">%s</h2>' % (id_, sp(bg, en))


def h3(bg, en):
    return "<h3>" + sp(bg, en) + "</h3>"


def h4(bg, en):
    return "<h4>" + sp(bg, en) + "</h4>"


# ------------------------------------------------------------------ references (IEEE)
REFS = {
 "alpoge": 'L. Alpöge, “[Untitled note announcing a proof of the Riemann Hypothesis, with a Lean library],” personal website, Nov. 2026. [Online]. Available: <a href="https://alpo.ge/remark.pdf">https://alpo.ge/remark.pdf</a>. Accessed: Nov. 28, 2026. (The note carries no title or author line; authorship follows [@leanfro@].)',
 "alp_mgp": 'Mathematics Genealogy Project, “Levent Hasan Ali Alpöge,” North Dakota State University, Fargo, ND, USA, MGP ID 264243. [Online]. Available: <a href="https://mathgenealogy.com/id.php?id=264243">https://mathgenealogy.com/id.php?id=264243</a>. Accessed: Nov. 30, 2026.',
 "bhargava_mgp": 'Mathematics Genealogy Project, “Manjul Bhargava,” North Dakota State University, Fargo, ND, USA, MGP ID 49593. [Online]. Available: <a href="https://mathgenealogy.org/id.php?id=49593">https://mathgenealogy.org/id.php?id=49593</a>. Accessed: Nov. 30, 2026.',
 "alp_wiki": '“Levent Alpöge,” <i>Wikipedia</i>. [Online]. Available: <a href="https://en.wikipedia.org/wiki/Levent_Alp%C3%B6ge">https://en.wikipedia.org/wiki/Levent_Alpöge</a>. Accessed: Nov. 30, 2026.',
 "leanfro": 'Lean FRO and Mathlib Initiative, “Lean verification of the Riemann Hypothesis,” Lean community blog, Nov. 21, 2026. [Online]. Available: <a href="https://leanprover-community.github.io/blog/posts/riemann-hypothesis/">https://leanprover-community.github.io/blog/posts/riemann-hypothesis/</a>. Accessed: Nov. 28, 2026.',
 "suth_grh": 'A. Sutherland, “RH Lean proof: verification files,” Massachusetts Institute of Technology, Cambridge, MA, USA, updated Nov. 27, 2026. [Online]. Available: <a href="https://math.mit.edu/~drew/grh/">https://math.mit.edu/~drew/grh/</a>. Accessed: Nov. 28, 2026.',
 "suth_short": 'A. Sutherland, “Shorter Lean proof of RH and GRH for Dirichlet L-functions: verification files,” Massachusetts Institute of Technology, Cambridge, MA, USA, Nov. 25, 2026 (updated Nov. 27, 2026). [Online]. Available: <a href="https://math.mit.edu/~drew/shortgrh/">https://math.mit.edu/~drew/shortgrh/</a>. Accessed: Nov. 28, 2026.',
 "sernau": 'L. Sernau, “grh-lean: The Generalized Riemann Hypothesis for Dirichlet L-functions, in Lean 4,” GitHub repository, commit 72fead1, 2026. [Online]. Available: <a href="https://github.com/lsernau/grh-lean">https://github.com/lsernau/grh-lean</a>. Accessed: Nov. 28, 2026.',
 "riemann": 'B. Riemann, “Über die Anzahl der Primzahlen unter einer gegebenen Grösse,” <i>Monatsber. Königl. Preuss. Akad. Wiss. Berlin</i>, pp. 671–680, Nov. 1859.',
 "clay_mp": 'Clay Mathematics Institute, “Millennium Prize Problems.” [Online]. Available: <a href="https://www.claymath.org/millennium-problems/">https://www.claymath.org/millennium-problems/</a>. Accessed: Nov. 30, 2026.',
 "clay": 'Clay Mathematics Institute, “Rules for the Millennium Prize Problems,” rev. Sep. 26, 2018. [Online]. Available: <a href="https://www.claymath.org/millennium-problems/rules/">https://www.claymath.org/millennium-problems/rules/</a>. Accessed: Nov. 28, 2026.',
 "quanta": 'K. Kakaes, “AI proved the quasi-Riemann hypothesis. What happens now?,” <i>Quanta Magazine</i>, Oct. 19, 2026. [Online]. Available: <a href="https://www.quantamagazine.org/ai-proved-the-quasi-riemann-hypothesis-what-happens-now-20261019/">https://www.quantamagazine.org/ai-proved-the-quasi-riemann-hypothesis-what-happens-now-20261019/</a>. Accessed: Nov. 28, 2026.',
 "lean4": 'L. de Moura and S. Ullrich, “The Lean 4 theorem prover and programming language,” in <i>Automated Deduction – CADE 28</i>, A. Platzer and G. Sutcliffe, Eds. Cham, Switzerland: Springer, 2021, pp. 625–635, doi: 10.1007/978-3-030-79876-5_37.',
 "mathlib": 'The mathlib Community, “The Lean mathematical library,” in <i>Proc. 9th ACM SIGPLAN Int. Conf. Certified Programs and Proofs (CPP)</i>, New Orleans, LA, USA, 2020, pp. 367–381, doi: 10.1145/3372885.3373824.',
 "loeffler": 'D. Loeffler and M. Stoll, “Formalizing zeta and L-functions in Lean,” arXiv:2503.00959, Mar. 2025 (rev. Jun. 2025). [Online]. Available: <a href="https://arxiv.org/abs/2503.00959">https://arxiv.org/abs/2503.00959</a>',
 "xena": '“…and the proof is checked in Lean,” Xena Project (blog), Nov. 12, 2026. [Online]. Available: <a href="https://xenaproject.wordpress.com/2026/11/12/and-the-proof-is-checked-in-lean/">https://xenaproject.wordpress.com/2026/11/12/and-the-proof-is-checked-in-lean/</a>. Accessed: Nov. 28, 2026.',
 "colabai": 'S. Shumway, N. Govindaraju, and M. LaPresta, “Colab is now part of your Google AI plan,” Google Developers Blog, Sep. 22, 2026. [Online]. Available: <a href="https://developers.googleblog.com/en/colab-is-now-part-of-your-google-ai-plan/">https://developers.googleblog.com/en/colab-is-now-part-of-your-google-ai-plan/</a>. Accessed: Nov. 28, 2026.',
 "colabfaq": 'Google, “Colaboratory: Frequently asked questions,” Google Research. [Online]. Available: <a href="https://research.google.com/colaboratory/faq.html">https://research.google.com/colaboratory/faq.html</a>. Accessed: Nov. 28, 2026.',
}


# ------------------------------------------------------------------ diagrams
def trust_svg(lang):
    T = {
     "bg": dict(A="Mathlib", As="ζ, L-функции, ℂ", B="Statements.lean", Bs="16 реда: какво се твърди",
                C="Доказателство", Cs="794 модула", K="Ядро на Lean", K1="малка програма,", K2="проверява всяка", K3="логическа стъпка",
                ok="Приема", oks="✓ само 3 аксиоми", no="Отхвърля", nos="✗ грешка или sorry",
                O="Други ядра", Os="nanoda, lean4lean…", uses="ползва", stmt="твърдение", proof="доказателство",
                exp="същият експорт", human="чете се от човек",
                aria="Схема: твърденията и доказателството влизат в ядрото на Lean, което ги приема или отхвърля. Само твърденията се четат от човек. Други ядра повтарят проверката."),
     "en": dict(A="Mathlib", As="ζ, L-functions, ℂ", B="Statements.lean", Bs="16 lines: what is claimed",
                C="Proof", Cs="794 modules", K="Lean kernel", K1="a small program that", K2="checks every", K3="logical step",
                ok="Accepts", oks="✓ only 3 axioms", no="Rejects", nos="✗ error or sorry",
                O="Other kernels", Os="nanoda, lean4lean…", uses="uses", stmt="statement", proof="proof",
                exp="same export", human="you read this",
                aria="Diagram: the statements and the proof enter the Lean kernel, which accepts or rejects them. Only the statements are read by a human. Other kernels repeat the check."),
    }[lang]
    m = "arrow-" + lang
    return f'''<svg class="l-{lang}" lang="{lang}" viewBox="0 0 760 330" role="img" aria-label="{T["aria"]}">
<defs><marker id="{m}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>
<rect class="bx" x="16" y="24" width="220" height="58" rx="8"/><text class="t1" x="126" y="50" text-anchor="middle">{T["A"]}</text><text class="t2" x="126" y="68" text-anchor="middle">{T["As"]}</text>
<rect class="bx acc" x="16" y="118" width="220" height="58" rx="8"/><text class="t1" x="126" y="144" text-anchor="middle">{T["B"]}</text><text class="t2" x="126" y="162" text-anchor="middle">{T["Bs"]}</text>
<text class="t3" x="126" y="198" text-anchor="middle">{T["human"]}</text>
<rect class="bx" x="16" y="212" width="220" height="58" rx="8"/><text class="t1" x="126" y="238" text-anchor="middle">{T["C"]}</text><text class="t2" x="126" y="256" text-anchor="middle">{T["Cs"]}</text>
<line x1="126" y1="82" x2="126" y2="118" stroke="currentColor" stroke-width="1.5" marker-end="url(#{m})"/><text class="t2" x="134" y="104">{T["uses"]}</text>
<rect class="bx" x="330" y="100" width="170" height="112" rx="10"/><text class="t1" x="415" y="128" text-anchor="middle">{T["K"]}</text>
<text class="t2" x="415" y="152" text-anchor="middle">{T["K1"]}</text><text class="t2" x="415" y="170" text-anchor="middle">{T["K2"]}</text><text class="t2" x="415" y="188" text-anchor="middle">{T["K3"]}</text>
<line x1="236" y1="147" x2="330" y2="140" stroke="currentColor" stroke-width="1.5" marker-end="url(#{m})"/><text class="t2" x="283" y="134" text-anchor="middle">{T["stmt"]}</text>
<line x1="236" y1="241" x2="330" y2="190" stroke="currentColor" stroke-width="1.5" marker-end="url(#{m})"/><text class="t2" x="300" y="236">{T["proof"]}</text>
<rect class="bx okc" x="580" y="50" width="164" height="64" rx="8"/><text class="t1" x="662" y="78" text-anchor="middle">{T["ok"]}</text><text class="t2" x="662" y="98" text-anchor="middle">{T["oks"]}</text>
<rect class="bx badc" x="580" y="196" width="164" height="64" rx="8"/><text class="t1" x="662" y="224" text-anchor="middle">{T["no"]}</text><text class="t2" x="662" y="244" text-anchor="middle">{T["nos"]}</text>
<line x1="500" y1="130" x2="580" y2="92" stroke="currentColor" stroke-width="1.5" marker-end="url(#{m})"/>
<line x1="500" y1="182" x2="580" y2="222" stroke="currentColor" stroke-width="1.5" marker-end="url(#{m})"/>
<rect class="bx dash" x="330" y="262" width="170" height="48" rx="8"/><text class="t1" x="415" y="284" text-anchor="middle">{T["O"]}</text><text class="t2" x="415" y="300" text-anchor="middle">{T["Os"]}</text>
<line x1="236" y1="262" x2="330" y2="284" stroke="currentColor" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#{m})"/><text class="t2" x="236" y="300" text-anchor="middle">{T["exp"]}</text>
</svg>'''


def pipeline_svg(lang):
    steps = {
     "bg": [("1", "Ресурси", "<1 с"), ("2", "elan", "секунди"), ("3", "Клониране", "секунди"), ("4", "Формулировка", "<1 с"),
            ("5", "Кеш", "минути"), ("6", "Компилиране", "82–130 мин"), ("7", "Напредък", "до края на 6"), ("8 · КРАЙ", "Аксиоми", "~7 с")],
     "en": [("1", "Resources", "<1 s"), ("2", "elan", "seconds"), ("3", "Clone", "seconds"), ("4", "Statements", "<1 s"),
            ("5", "Cache", "minutes"), ("6", "Build", "82–130 min"), ("7", "Progress", "until 6 ends"), ("8 · END", "Axioms", "~7 s")],
    }[lang]
    aria = {"bg": "Осем клетки в ред: ресурси, elan, клониране, формулировка, кеш, компилиране, напредък, аксиоми, с ориентировъчно време за всяка.",
            "en": "Eight cells in order: resources, elan, clone, statements, cache, build, progress, axioms, with an approximate duration for each."}[lang]
    m = "parrow-" + lang
    parts = [f'<svg class="l-{lang}" lang="{lang}" viewBox="0 0 900 120" role="img" aria-label="{aria}">',
             f'<defs><marker id="{m}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>']
    for i, (n, t, d) in enumerate(steps):
        x = 6 + i * 111
        cls = "bx acc" if n == "6" else ("bx okc" if n.startswith("8") else "bx")
        parts.append(f'<rect class="{cls}" x="{x}" y="14" width="100" height="92" rx="8"/>')
        parts.append(f'<text class="t3" x="{x + 50}" y="36" text-anchor="middle">{n}</text>')
        parts.append(f'<text class="t1 tp" x="{x + 50}" y="62" text-anchor="middle">{t}</text>')
        parts.append(f'<text class="t2" x="{x + 50}" y="86" text-anchor="middle">{d}</text>')
        if i < 7:
            parts.append(f'<line x1="{x + 100}" y1="60" x2="{x + 111}" y2="60" stroke="currentColor" stroke-width="1.5" marker-end="url(#{m})"/>')
    parts.append("</svg>")
    return "".join(parts)


def figure(svg_bg, svg_en, cap_bg, cap_en):
    cap = tw("figcaption", cap_bg, cap_en) if cap_bg else ""
    return "<figure>" + svg_bg + svg_en + cap + "</figure>"


# ------------------------------------------------------------------ cell card
def cell_card(n, title, idx, does, notes, expected, outs, timing, trouble, extra=""):
    parts = ['<article class="cell" id="cell-%d">' % n]
    parts.append('<header class="cell-head"><span class="badge">%d</span><h3>%s</h3></header>'
                 % (n, sp(*title)))
    parts.append(h4("Предназначение", "Purpose") + P(*does))
    parts.append(h4("Кодът", "The code") + code_pair(idx))
    parts.append(h4("Очакван резултат", "Expected result") + P(*expected) + outs)
    parts.append("</article>")
    return "".join(parts)


B = []
add = B.append

# ------------------------------------------------------------------ hero
AX = ("'riemannHypothesis' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
      "'riemannZeta_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
      "'LFunction_ne_zero_of_half_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
      "'LFunction_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
      "'LFunction_eq_zero_re_of_isPrimitive' depends on axioms: [propext, Classical.choice, Quot.sound]")

add('<header class="hero" id="top"><p class="eyebrow">' + sp("Практическо ръководство · обновено на 30 ноември 2026 г.", "Practical guide · updated 30 November 2026") + "</p>"
    "<h1>" + sp(TITLE_BG, TITLE_EN) + "</h1>"
    + tw("p", "Как да се повтори машинната проверка на доказателството на хипотезата на Риман, записано на езика Lean, и как да се разбира резултатът?",
         "How can the machine check of the proof of the Riemann Hypothesis, written in the Lean language, be repeated, and how should the result be read?", "lede")
    + "</header>")

# ------------------------------------------------------------------ 1. status
add('<section>')
add(h2("status", "1. Текущо състояние на решението", "1. Current state of the solution"))
add(P("Хипотезата на Риман, формулирана през 1859 г. {{c:riemann}}, твърди, че всички нетривиални нули на дзета функцията имат реална част 1/2. Хипотезата е един от седемте „Проблема на хилядолетието“, за чието решение Институтът Клей предлага награда от един милион долара {{c:clay_mp}}. За да бъде присъдена наградата, решението трябва да е публикувано в признато научно издание, от публикацията да са изминали поне две години и през това време то да е получило широко признание от математическата общност {{c:clay}}.",
      "The Riemann Hypothesis, stated in 1859 {{c:riemann}}, says that every nontrivial zero of the zeta function has real part 1/2. The hypothesis is one of the seven Millennium Prize Problems, for whose solution the Clay Institute offers a prize of one million dollars {{c:clay_mp}}. For the prize to be awarded, the solution must be published in a recognised scientific venue, at least two years must pass after publication, and during that time it must gain general acceptance in the mathematical community {{c:clay}}."))
add(P("Левент Алпьоге (р. 1992) е американски математик от турски произход, който работи в теорията на числата. Защитава докторат в Принстън (2020) под ръководството на Манджул Баргава {{c:alp_mgp}}, който пък е докторант на Andrew Wiles {{c:bhargava_mgp}}. През 2021–2025 г. е Junior Fellow в Харвард, а към момента на публикацията е изследовател в Anthropic {{c:alp_wiki}}. В бележка от 20 ноември 2026 г. Алпьоге съобщава, че съвместно с Claude е намерил доказателство. Методът обхваща и обобщената хипотеза (GRH), а разширената (ERH) не се твърди за доказана. Доказателството е представено като Lean библиотека, а не като четим текст {{c:alpoge}}. На 21 ноември Lean FRO и Mathlib Initiative обявиха съвместно, че и формулировката, и доказателството са коректни, по четири критерия {{c:leanfro}}.",
      "Levent Alpöge (b. 1992) is an American number theorist of Turkish origin. He received his PhD at Princeton (2020) under Manjul Bhargava {{c:alp_mgp}}, himself a doctoral student of Andrew Wiles {{c:bhargava_mgp}}. From 2021 to 2025 he was a Junior Fellow at Harvard, and at the time of the announcement he is a researcher at Anthropic {{c:alp_wiki}}. In a note of 20 November 2026, Alpöge reports that, together with Claude, he has found a proof. The method covers the generalized hypothesis (GRH); the extended one (ERH) is not claimed. The proof is presented as a Lean library, not as a readable text {{c:alpoge}}. On 21 November Lean FRO and the Mathlib Initiative jointly announced that both the statement and the proof are correct, on four criteria {{c:leanfro}}."))
add('<p class="sig-line">' + sp("Левент Алпьоге се явява научен внук на Sir Andrew John Wiles!", "Levent Alpöge is an academic grandson of Sir Andrew John Wiles!") + '</p>')
add(P("Сред независимите проверки са и тези на Andrew Sutherland (MIT). Според подробно публикуваните от него резултати, оригиналната библиотека (175 187 модула, около 17,4 млн. реда) се компилира без грешки, петте основни теореми зависят единствено от три стандартни аксиоми, а експортираното доказателство е прието от няколко независими ядра {{c:suth_grh}}. На 25 ноември Люк Сернау (Anthropic) публикува по-кратка версия на доказателството {{c:sernau}}. Именно нейната компактна форма се проверява с тетрадката от тази страница. Тя (794 модула, 9 843 задачи) е компилирана в изолирана среда и приета от всички външни проверители {{c:suth_short}}.",
      "Among the independent checks are those of Andrew Sutherland (MIT). According to the results he has published in detail, the original library (175,187 modules, about 17.4 million lines) compiles without errors, the five main theorems depend only on three standard axioms, and the exported proof is accepted by several independent kernels {{c:suth_grh}}. On 25 November Luke Sernau (Anthropic) published a shorter version of the proof {{c:sernau}}. It is the compact form of this version that the notebook on this page checks. It (794 modules, 9,843 jobs) was built in an isolated environment and accepted by all external checkers {{c:suth_short}}."))

tiles = [("17,4 млн.", "реда в оригиналната библиотека", "17.4 M", "lines in the original library"),
         ("76 149", "реда код в компактната версия", "76,149", "lines of code in the compact edition"),
         ("794", "модула в компактната версия", "794", "modules in the compact edition"),
         ("9 843", "задачи на Lake при пълно компилиране", "9,843", "Lake jobs in a full build"),
         ("5", "крайни теореми", "5", "final theorems"),
         ("3", "стандартни аксиоми", "3", "standard axioms")]
add('<div class="tiles">' + "".join(
    '<div class="tile"><span class="num">%s</span><span class="cap">%s</span></div>'
    % (sp(nb, ne), sp(cb, ce)) for nb, cb, ne, ce in tiles) + "</div>")
add(tw("p", "Числата са от страниците на проверките {{c:suth_grh}}, {{c:suth_short}}. Оригиналът е 17 374 215 реда, от които около 15,5 млн. код.",
       "Figures come from the verification pages {{c:suth_grh}}, {{c:suth_short}}. The original has 17,374,215 lines, of which about 15.5 million are code.", "small"))

add(table((["Установено от машинните проверки", "Все още не е установено"], ["Established by the machine checks", "Not yet established"]), [
    (["Библиотеката се компилира, потвърдено от десетки хора {{c:leanfro}}.",
      "Няма математическо разбиране: няма четим текст, а Алпьоге признава, че аргументът е изключително дълъг и вероятно ще бъде опростен {{c:alpoge}}."],
     ["The library compiles, confirmed by dozens of people {{c:leanfro}}.",
      "There is no mathematical understanding yet: there is no readable text, and Alpöge acknowledges the argument is extremely long and will probably be simplified {{c:alpoge}}."]),
    (["Петте теореми зависят само от <code>propext</code>, <code>Classical.choice</code> и <code>Quot.sound</code> {{c:suth_short}}.",
      "Няма рецензия и публикация в научно издание. За наградата трябва да са изминали поне две години от публикацията, а такава още няма, така че срокът дори не е започнал {{c:clay}}."],
     ["The five theorems depend only on <code>propext</code>, <code>Classical.choice</code> and <code>Quot.sound</code> {{c:suth_short}}.",
      "There is no peer review or journal publication. The prize requires at least two years to pass after publication, and there is no publication yet, so that period has not even started {{c:clay}}."]),
    (["Доказателството е прието от няколко независими ядра: nanoda, lean4lean, con-leche, con-ron, стандартното и «параноичното» ядро на Lean {{c:suth_short}}.",
      "Съответствието на формулировките с хипотезата на Риман и с обобщената хипотеза (GRH) е човешка преценка. Проверките не го удостоверяват, а страницата на Sutherland го подчертава {{c:suth_short}}."],
     ["The proof was accepted by several independent kernels: nanoda, lean4lean, con-leche, con-ron, and Lean's standard and “paranoid” kernels {{c:suth_short}}.",
      "Whether the statements match the Riemann Hypothesis and the generalized hypothesis (GRH) is a human judgement. The checks do not certify it, and Sutherland's page stresses this {{c:suth_short}}."]),
    (["Различни машини дават побитово един и същ експорт на доказателството {{c:suth_short}}.",
      ""],
     ["Different machines produce a bit-for-bit identical export of the proof {{c:suth_short}}.",
      ""]),
]))
add(P("През октомври 2026 г. OpenAI обяви Lean-проверено доказателство на по-слабия резултат, че нулите лежат в ивицата между 1/8 и 7/8, наречен от научнопопулярното списание Quanta Magazine „квази-хипотеза на Риман“ {{c:quanta}}.",
      "In October 2026 OpenAI announced a Lean-checked proof of the weaker result that the zeros lie in the strip between 1/8 and 7/8, which the popular-science magazine Quanta Magazine calls the “quasi-Riemann hypothesis” {{c:quanta}}."))
add(callout("accent addon", "", "",
            "<p>Машинните проверки на компактната версия на доказателството, публикувана от Люк Сернау {{c:sernau}}, вече са извършени от Andrew Sutherland {{c:suth_short}}. Настоящата страница показва как всеки може да повтори проверките изцяло в Google Colab и как да разчете резултата без специални познания по Lean. За целта се дават две готови тетрадки във формат Jupyter (<code>.ipynb</code>). Първата извършва основната проверка: компилиране на доказателството и проверка на аксиомите (раздели 3 и 5). Втората извършва пълната проверка, която включва и независимите ядра и Comparator (раздел 6).</p>"
            "<p>Необходимите ресурси са достъпни за обикновения потребител. При настоящата проверка (Colab, A100 GPU с High-RAM: 83 GB RAM, 12 ядра) компилирането на 9 843-те задачи отне около 82 минути, а на машина само с процесор (8 ядра, 51 GB RAM) цялата тетрадка се изпълни за около 150 минути. За сравнение, Sutherland отчита около 33 минути на машина със 128 GB RAM {{c:suth_short}}.</p>"
            "<p>Работата се улеснява съществено от възможността на всеки етап да се потърси съвет от ИИ, например от Claude (Anthropic).</p>",
            "<p>The machine checks of the compact edition of the proof, published by Luke Sernau {{c:sernau}}, have already been carried out by Andrew Sutherland {{c:suth_short}}. This page shows how anyone can repeat them in full in Google Colab, and how to read the result without being a Lean specialist. Two ready-made notebooks in the Jupyter format (<code>.ipynb</code>) are provided for this. The first performs the basic check: building the proof and checking the axioms (sections 3 and 5). The second performs the full check, which also includes the independent kernels and Comparator (section 6).</p>"
            "<p>The resources needed are within reach of an ordinary user. In this check (Colab, A100 GPU with High-RAM: 83 GB RAM, 12 cores) the build of the 9,843 jobs took about 82 minutes, and on a CPU-only machine (8 cores, 51 GB RAM) the whole notebook ran in about 150 minutes. For comparison, Sutherland reports about 33 minutes on a machine with 128 GB RAM {{c:suth_short}}.</p>"
            "<p>The work is made considerably easier by the option of consulting an AI at every stage, for example Claude (Anthropic).</p>"))
add("</section>")

# ------------------------------------------------------------------ 2. Lean
add("<section>")
add(h2("lean", "2. Lean накратко", "2. Lean in brief"))
add(P("Lean е език за програмиране и система за доказване на теореми {{c:lean4}}. Теоремата и доказателството се пишат като код, а малка програма, наречена <b>ядро</b>, проверява механично всяка стъпка. Ако ядрото приеме файла, твърдението следва от аксиомите. Ако не, файлът се отхвърля, независимо колко убедително изглежда.",
      "Lean is a programming language and a proof assistant {{c:lean4}}. A theorem and its proof are written as code, and a small program called the <b>kernel</b> checks every step mechanically. If the kernel accepts the file, the statement follows from the axioms. If not, the file is rejected, however convincing it looks."))
cards = [
    ("Ядро", "Kernel", "Малката програма, на която се опира цялото доверие. Може да се провери от други, независимо написани ядра (nanoda, lean4lean и др.) {{c:suth_short}}.",
     "The small program that all trust rests on. It can be checked by independently written kernels (nanoda, lean4lean and others) {{c:suth_short}}."),
    ("Mathlib", "Mathlib", "Общата библиотека на общността с формализирана математика. В нея са определенията на ζ и на L-функциите, на които се опира тази теорема {{c:mathlib}}, {{c:loeffler}}.",
     "The community's shared library of formalised mathematics. It holds the definitions of ζ and of L-functions that this theorem relies on {{c:mathlib}}, {{c:loeffler}}."),
    ("Аксиоми", "Axioms", "Основата, която се приема без доказателство. Три са стандартни в Lean: <code>propext</code>, <code>Classical.choice</code>, <code>Quot.sound</code>. Всяка допълнителна е предположение извън стандартната логика.",
     "The foundation taken without proof. Three are standard in Lean: <code>propext</code>, <code>Classical.choice</code>, <code>Quot.sound</code>. Any extra axiom is an assumption beyond standard logic."),
    ]
add('<div class="cards">' + "".join(
    '<div class="card"><h4>%s</h4>%s</div>' % (sp(tb, te), P(bb, be)) for tb, te, bb, be in cards) + "</div>")

add(table((["Гарантира", "Не гарантира"], ["Guarantees", "Does not guarantee"]), [
    (["Ако ядрото приеме доказателството, теоремата следва от аксиомите, <b>такава, каквато е написана</b>.",
      "Съответствието на написаното с неформалното твърдение. Затова формулировката се чете от човек {{c:xena}}, {{c:suth_short}}."],
     ["If the kernel accepts the proof, the theorem follows from the axioms, <b>exactly as written</b>.",
      "That what is written matches the informal statement. That is why a human reads the statement {{c:xena}}, {{c:suth_short}}."]),
    (["Липсата на пропусната стъпка и пълнотата на списъка с аксиоми.",
      "Разбиране: файлът може да е правилен и пак да не обяснява защо хипотезата е вярна."],
     ["That no step was skipped and that the axiom list is complete.",
      "Understanding: a file can be correct and still not explain why the hypothesis is true."]),
    (["Възможността проверката да се повтори от всеки със същия резултат.",
      "Защита от грешка в самото ядро. Затова се ползват няколко независими ядра {{c:xena}}, {{c:leanfro}}."],
     ["That anyone can repeat the check and get the same result.",
      "Protection against a bug in the kernel itself. That is why several independent kernels are used {{c:xena}}, {{c:leanfro}}."]),
]))
add(P("Библиотека от 17 милиона реда не може да бъде прочетена от човек. Доверието се премества от автора на доказателството към малко ядро, което проверяват и други програми {{c:leanfro}}.",
      "Nobody can read 17 million lines. Trust moves from the author of the proof to a small kernel that other programs also check {{c:leanfro}}."))
add(figure(trust_svg("bg"), trust_svg("en"),
           "", ""))
add(table((["Дума", "Значение"], ["Term", "Meaning"]), [
    (["<code>lake</code>", "Инструментът за изграждане на Lean проекти: компилира модулите в правилен ред."],
     ["<code>lake</code>", "Lean's build tool: compiles modules in the right order."]),
    (["<code>elan</code>", "Мениджърът на версиите на Lean. Взема версията от файла <code>lean-toolchain</code>."],
     ["<code>elan</code>", "Lean's version manager. It takes the version from the <code>lean-toolchain</code> file."]),
    (["<code>.olean</code>", "Компилираният резултат за един модул."],
     ["<code>.olean</code>", "The compiled result for one module."]),
    (["модул", "Един <code>.lean</code> файл. Компактната версия има 794."],
     ["module", "One <code>.lean</code> file. The compact edition has 794."]),
    (["Comparator", "Инструмент, който сравнява доказаната теорема със зададената формулировка и проверява аксиомите {{c:xena}}."],
     ["Comparator", "A tool that compares the proved theorem with the given statement and checks the axioms {{c:xena}}."]),
]))
add("</section>")

# ------------------------------------------------------------------ 3. notebook
add("<section>")
add(h2("notebook", "3. Първата тетрадка клетка по клетка", "3. The first notebook, cell by cell"))
add(callout("accent", "", "",
    "<p>Тетрадка (на английски <i>notebook</i>) е документ във формат Jupyter (<code>.ipynb</code>), в който текстът и програмният код са наредени в поредица от <b>клетки</b>. Всяка кодова клетка се пуска с бутона до нея и под нея се показва резултатът. Настоящата тетрадка се отваря в <b>Google Colab</b>: уеб услуга на Google, която изпълнява такива тетрадки на свои сървъри, така че на собствения компютър не се инсталира нищо. Цялостният файл е даден в раздел 5 и съдържа точно командите, описани по-долу: инсталира Lean, сваля доказателството, компилира го и накрая проверява аксиомите.</p>",
    "<p>A notebook is a document in the Jupyter format (<code>.ipynb</code>) in which text and program code are arranged as a series of <b>cells</b>. You run each code cell with the button next to it and the result appears below it. Our notebook opens in <b>Google Colab</b>: a web service from Google that runs such notebooks on its servers, so you install nothing on your own computer. The file is in section 5 and contains exactly the commands described below: it installs Lean, downloads the proof, builds it and finally checks the axioms.</p>"))
add(callout("", "", "",
    "<p>Colab (Colaboratory) е услуга на Google, която дава в браузъра виртуална Linux машина с Python и Jupyter тетрадки. За работа с Colab е нужен Google акаунт (същият като за Gmail). Не се инсталира нищо: всичко се прави в прозореца на браузъра, на адрес colab.research.google.com. Виртуалната машина е временна. Сесията се прекратява ръчно (<i>Runtime → Disconnect and delete runtime</i>), след продължително бездействие или при достигане на максималното време на работа, което зависи от плана {{c:colabfaq}}. Тогава машината се изтрива заедно с всички файлове на нея, включително изтегления проект и вече компилираните модули. При нова сесия работата започва отначало, затова проверката е по-добре да се извърши наведнъж.</p><p>Ресурсите (памет, ядра, време на работа) не са гарантирани и зависят от плана {{c:colabfaq}}. Premium възможностите на Colab вече влизат в плановете на Google AI {{c:colabai}}. При настоящите изпълнения са използвани машина с процесор и High-RAM (51 GB RAM, 8 ядра) и машина с A100 GPU и High-RAM (83 GB RAM, 12 ядра). Проектът препоръчва поне 24 GB RAM {{c:sernau}}, а с безплатен план такава памет вероятно няма да бъде предоставена. Докато върви компилирането, тетрадката трябва да остане отворена в браузъра, а компютърът да не заспива.</p>",
    "<p>Colab (Colaboratory) is a Google service that gives you, in the browser, a virtual Linux machine with Python and Jupyter notebooks. Colab requires a Google account (the same one used for Gmail). Nothing needs to be installed: everything is done in the browser window, at colab.research.google.com. The virtual machine is temporary. The session ends when it is stopped by hand (<i>Runtime → Disconnect and delete runtime</i>), after a long period of inactivity, or when the maximum running time, which depends on the plan, is reached {{c:colabfaq}}. The machine is then deleted together with all files on it, including the downloaded project and the modules already compiled. A new session starts from scratch, so the check is best done in one go.</p><p>Resources (memory, cores, running time) are not guaranteed and depend on the plan {{c:colabfaq}}. Colab's premium benefits are now part of Google AI plans {{c:colabai}}. These runs used a CPU machine with High-RAM (51 GB RAM, 8 cores) and an A100 GPU machine with High-RAM (83 GB RAM, 12 cores). The project recommends at least 24 GB of RAM {{c:sernau}}, and a free plan will probably not give you that much. While the build runs, keep the notebook open in the browser and the computer awake.</p>"))
add(P("Настоящата проверка е изпълнена на 29 ноември 2026 г. в Colab с платен план, на два вида машини. Подробностите за всяко изпълнение са в раздел 7.",
      "This check was run on 29 November 2026 in Colab on a paid plan, on two kinds of machine. Details of each run are in section 7."))
add(table(([], []), [
    (["План за Claude", "Claude Max (около 100 долара месечно)"],
     ["Claude plan", "Claude Max (about 100 dollars a month)"]),
    (["План за Colab", "Google AI Pro (около 20 долара месечно), който включва premium възможностите на Colab {{c:colabai}}"],
     ["Colab plan", "Google AI Pro (about 20 dollars a month), which includes Colab's premium benefits {{c:colabai}}"]),
    (["Машина 1", "Процесор (CPU) с High-RAM: 51 GB RAM, 8 ядра; около 0,26 изчислителни единици на час"],
     ["Machine 1", "CPU with High-RAM: 51 GB RAM, 8 cores; about 0.26 compute units per hour"]),
    (["Машина 2", "A100 GPU с High-RAM: 83 GB RAM, 12 ядра, 253 GB диск; около 8 изчислителни единици на час. Самият ускорител не се използва от Lean, полезни са паметта и ядрата"],
     ["Machine 2", "A100 GPU with High-RAM: 83 GB RAM, 12 cores, 253 GB disk; about 8 compute units per hour. Lean does not use the accelerator itself; the memory and cores are what help"]),
    (["Софтуер", "Lean 4.35.0, Mathlib на ревизия <code>56a00585…</code>; кеш от 9 031 файла"],
     ["Software", "Lean 4.35.0, Mathlib at revision <code>56a00585…</code>; a cache of 9,031 files"]),
]))
add(P("Наблюденията от изпълненията показват, че заявената памет не представлява ограничение и на двете машини. Разликата е в броя на ядрата, времето за изпълнение и цената.",
      "The observations from the runs show that the stated memory is not a limit on either machine. The difference is in the number of cores, the running time and the cost."))
add(table((["", "CPU с High-RAM", "A100 GPU с High-RAM"], ["", "CPU with High-RAM", "A100 GPU with High-RAM"]), [
    (["RAM", "51 GB, достатъчно", "83 GB, повече от нужното"], ["RAM", "51 GB, enough", "83 GB, more than needed"]),
    (["Ядра", "8", "12"], ["Cores", "8", "12"]),
    (["Компилиране (клетка 6)", "около 130 мин", "около 82 мин"], ["Build (cell 6)", "about 130 min", "about 82 min"]),
    (["Най-висока наблюдавана памет", "около 14 GB (клетки 9–14)", "около 13 GB (Comparator)"], ["Highest memory observed", "about 14 GB (cells 9–14)", "about 13 GB (Comparator)"]),
    (["Изчислителни единици на час", "около 0,26", "около 8"], ["Compute units per hour", "about 0.26", "about 8"]),
]))
add(P("Авторите на хранилището grh-lean препоръчват около 64 GB RAM за <code>lake comparator --paranoid</code> {{c:sernau}}, но при настоящото изпълнение Comparator не надхвърли около 13 GB. За компактната версия тази препоръка изглежда силно предпазлива. Машината с процесор и High-RAM е достатъчна за всички проверки; A100 с High-RAM е по-бърза заради 12-те ядра, но изразходва около 30 пъти повече изчислителни единици на час, без да ползва всичките си възможности.",
      "The authors of the grh-lean repository recommend about 64 GB of RAM for <code>lake comparator --paranoid</code> {{c:sernau}}, but in this run Comparator did not exceed about 13 GB. For the compact edition this recommendation looks very cautious. The CPU machine with High-RAM is enough for all checks; the A100 with High-RAM is faster thanks to its 12 cores but uses about 30 times more compute units per hour without using all of its capabilities."))
add(P("За сравнение, Sutherland отчита около 33 минути за компилирането на машина със 128 GB {{c:suth_short}}.",
      "For comparison, Sutherland reports about 33 minutes for the build on a machine with 128 GB {{c:suth_short}}."))
add(P("Ресурсите в Colab не са гарантирани {{c:colabfaq}}, така че при друго изпълнение числата могат да се различават. Проектът препоръчва поне 24 GB RAM {{c:sernau}}.",
      "Resources in Colab are not guaranteed {{c:colabfaq}}, so your numbers may differ. The project recommends at least 24 GB of RAM {{c:sernau}}."))
add(P("Първата тетрадка има осем кодови клетки, а между тях стоят текстови клетки с обяснения. Клетките се пускат по ред, като се изчаква всяка да приключи. Тетрадката не бива да се затваря, докато върви компилирането. За всяка клетка по-долу са дадени предназначение, код и очакван резултат. Примерните изходи са от настоящото изпълнение в Colab.",
      "The first notebook has eight code cells, with text cells of explanation in between. Run them in order and wait for each to finish. Do not close the notebook while the build runs. Each cell below has its purpose, code and expected result. The sample outputs come from this run in Colab."))
add(figure(pipeline_svg("bg"), pipeline_svg("en"),
           "Осемте кодови клетки по ред, с ориентировъчно време. Единствено компилирането (клетка 6) е продължително. Проверката приключва в клетка 8, оцветена в зелено.",
           "The eight code cells in order, with approximate timing. Only the build (cell 6) is long. The check ends in cell 8, shown in green."))
add(h3("Преди първата клетка", "Before the first cell"))
add(ol([
    ("Тетрадката се отваря в Colab с бутона „Отвори в Colab“ от раздел 5.",
     "Open the notebook in Colab with the “Open in Colab” button in section 5."),
    ("От <i>Runtime → Change runtime type</i> се избира хардуерен ускорител <b>Процесор</b> и се включва превключвателят <b>«Много RAM»</b> (High-RAM). Промяната се запазва.",
     "Choose <i>Runtime → Change runtime type</i>: hardware accelerator <b>CPU</b> and the <b>High-RAM</b> switch on. Save."),
    ("Планът Google AI вече включва премиум предимства на Colab {{c:colabai}}, но ресурсите не са гарантирани {{c:colabfaq}}. Затова първата клетка проверява какво реално е предоставено.",
     "Google AI plans now include premium Colab benefits {{c:colabai}}, but resources are not guaranteed {{c:colabfaq}}. That is why the first cell checks what you actually get."),
]))
add(callout("accent", "", "",
    "<p>Процесът на проверка в средата Google Colab не се нуждае от намесата на Claude. Claude обаче може да даде точен съвет веднага за всяко изключение, след като му се предоставят екранни снимки.</p>",
    "<p>The checking process in Google Colab does not require Claude's involvement. Claude can, however, give precise advice right away for any exception once it is given screenshots.</p>"))

add(cell_card(1, ("Проверка на ресурсите", "Check the resources"), 0,
    ("Проверява колко памет, ядра и диск има машината, преди да започне продължителната работа.",
     "Checks how much memory, how many cores and how much disk the machine has before the long work starts."),
    [("<code>/proc/meminfo</code>: файлът на Linux, откъдето се чете общата памет в kB. Стойността се дели на 1024 два пъти, за да се получат GB.",
      "<code>/proc/meminfo</code>: the Linux file that holds total memory in kB. We divide by 1024 twice to get GB."),
     ("<code>os.cpu_count()</code>: броят на ядрата. Повече ядра значи по-бързо компилиране, защото Lake пуска задачи паралелно.",
      "<code>os.cpu_count()</code>: the number of cores. More cores means a faster build, because Lake runs jobs in parallel."),
     ("<code>shutil.disk_usage</code>: свободното място. Нужни са няколко GB за кеша на Mathlib и резултатите.",
      "<code>shutil.disk_usage</code>: free space. A few GB are needed for the Mathlib cache and the results."),
     ("<code>if mem_gb &lt; 24</code>: прагът е от README на проекта, 24 GB при 12 ядра {{c:sernau}}.",
      "<code>if mem_gb &lt; 24</code>: the threshold comes from the project README, 24 GB with 12 cores {{c:sernau}}.")],
    ("Ред с памет, ядра и диск и одобрително съобщение. Стойностите по-долу са от настоящото изпълнение; цел: поне 24 GB RAM.",
     "A line with memory, cores and disk, and an approving message. The values below are from our session; target: at least 24 GB RAM."),
    out_pair("RAM: 51 GB | ядра: 8 | свободен диск: 242 GB\n✓ Паметта стига. Повече ядра значи по-бързо компилиране.",
             "RAM: 51 GB | cores: 8 | free disk: 242 GB\n✓ Enough memory. More cores means a faster build."),
    ("Под секунда.", "Under a second."),
    [("Предупреждение за малко RAM означава, че High-RAM не е включен. Той се включва и клетката се пуска отново; ако средата се рестартира, клетките се повтарят от началото.",
      "If you see the low-RAM warning, High-RAM is not on. Turn it on and run the cell again; if the runtime restarts, repeat the cells from the start.")]))

add(cell_card(2, ("Инсталиране на Lean (elan)", "Install Lean (elan)"), 1,
    ("Инсталира elan, мениджъра на версиите на Lean.", "Installs elan, Lean's version manager."),
    [("<code>curl … | sh -s -- -y --default-toolchain none</code>: сваля и пуска инсталатора. <code>-y</code> значи без въпроси. <code>--default-toolchain none</code> инсталира само elan, без Lean: нужната версия ще се избере по-късно от файла <code>lean-toolchain</code> на проекта.",
      "<code>curl … | sh -s -- -y --default-toolchain none</code>: downloads and runs the installer. <code>-y</code> means no questions. <code>--default-toolchain none</code> installs only elan, not Lean: the needed version will be chosen later from the project's <code>lean-toolchain</code> file."),
     ("<code>os.environ[\"PATH\"] += …</code>: добавя папката на elan към пътя за търсене, за да намират следващите клетки командите <code>lean</code> и <code>lake</code>.",
      "<code>os.environ[\"PATH\"] += …</code>: adds elan's folder to the search path so later cells can find the <code>lean</code> and <code>lake</code> commands.")],
    ("Кратки съобщения без грешка. При настоящото изпълнение се вижда само първият ред.", "Short messages without an error. In our run only the first line shows."),
    out_pair("info: downloading installer", "info: downloading installer"),
    ("Секунди.", "Seconds."),
    [("Грешка от <code>curl</code> значи липса на връзка или временен проблем със сайта. Клетката се пуска отново.",
      "A <code>curl</code> error means no connection or a temporary problem with the site. Run the cell again.")]))

add(cell_card(3, ("Изтегляне на проекта", "Fetch the project"), 2,
    ("Сваля проекта от GitHub на закрепена версия и задейства изтеглянето на точната версия на Lean от elan.",
     "Downloads the project from GitHub at a pinned version and makes elan fetch the exact Lean version."),
    [("<code>COMMIT</code>: точната версия на кода, същата като описаната от Sutherland {{c:suth_short}}. Така се проверява същото, което проверяват и другите.",
      "<code>COMMIT</code>: the exact version of the code, the same one Sutherland describes {{c:suth_short}}. So you check the same thing others check."),
     ("<code>test -d … || git clone</code>: клонира само ако папката липсва, за да не се изтрие вече направеното при повторно пускане на клетката.",
      "<code>test -d … || git clone</code>: clones only if the folder is missing, so running the cell twice does not wipe earlier work."),
     ("<code>git checkout -q {COMMIT}</code>: превключва на закрепената версия и печата кода ѝ.",
      "<code>git checkout -q {COMMIT}</code>: switches to the pinned version and prints its hash."),
     ("<code>%cd …/grh-compact</code>: влиза в папката на компактната версия. Всички следващи клетки работят там.",
      "<code>%cd …/grh-compact</code>: enters the compact edition's folder. All later cells work there."),
     ("<code>cat lean-toolchain</code> и <code>lean --version</code>: показват нужната версия и задействат изтеглянето ѝ от elan, около 567 MiB.",
      "<code>cat lean-toolchain</code> and <code>lean --version</code>: show the needed version and make elan download it, about 567 MiB.")],
    ("Хешът на версията, пътят, версията от файла и накрая пълното описание на Lean 4.35.0.",
     "The commit hash, the path, the version from the file and finally the full description of Lean 4.35.0."),
    out_pair("commit: 72fead102f663d5c7a407964a13dc0cf9d977207\n/content/grh-lean/grh-compact\nleanprover/lean4:v4.35.0\ninfo: downloading https://releases.lean-lang.org/lean4/v4.35.0/lean-4.35.0-linux.tar.zst\n566.9 MiB / 566.9 MiB (100 %)\ninfo: installing /root/.elan/toolchains/leanprover--lean4---v4.35.0\nLean (version 4.35.0, x86_64-unknown-linux-gnu, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release)",
             "commit: 72fead102f663d5c7a407964a13dc0cf9d977207\n/content/grh-lean/grh-compact\nleanprover/lean4:v4.35.0\ninfo: downloading https://releases.lean-lang.org/lean4/v4.35.0/lean-4.35.0-linux.tar.zst\n566.9 MiB / 566.9 MiB (100 %)\ninfo: installing /root/.elan/toolchains/leanprover--lean4---v4.35.0\nLean (version 4.35.0, x86_64-unknown-linux-gnu, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release)"),
    ("Секунди; при настоящото изпълнение Lean се изтегли за секунди.", "Seconds; in our run Lean downloaded in seconds."),
    [("Ако <code>git clone</code> не стане, се проверява връзката и клетката се пуска отново.", "If <code>git clone</code> fails, check the connection and run it again."),
     ("Ако <code>lean --version</code> покаже друга версия от 4.35.0, работната папка е грешна. Трябва да се провери редът с <code>%cd</code>.",
      "If <code>lean --version</code> shows a version other than 4.35.0, you are in the wrong folder. Check the <code>%cd</code> line.")]))

stmt_extra = ('<h4>' + sp("Файлът, който се показва", "The file that is shown") + "</h4>" + code_block(STATEMENTS)
              + table((["Определение", "Съдържание"], ["Definition", "Content"]), [
                  (["<code>RiemannZetaZerosOnLine</code>", "Всяка нула s на ζ, която не е тривиална (−2, −4, …) и не е 1, има Re s = 1/2. Това е хипотезата на Риман."],
                   ["<code>RiemannZetaZerosOnLine</code>", "Every zero s of ζ that is not trivial (−2, −4, …) and not 1 has Re s = 1/2. This is the Riemann Hypothesis."]),
                  (["<code>DirichletLNonvanishingRightOfHalf</code>", "За всеки модул N ≥ 1 и всеки характер χ: L(χ, s) ≠ 0 при Re s &gt; 1/2, освен за главния характер при s = 1 (полюс)."],
                   ["<code>DirichletLNonvanishingRightOfHalf</code>", "For every modulus N ≥ 1 and every character χ: L(χ, s) ≠ 0 when Re s &gt; 1/2, except the principal character at s = 1 (a pole)."]),
                  (["<code>DirichletLZerosOnLine</code>", "Всяка нула на L(χ, s) със 0 &lt; Re s &lt; 1 лежи на Re s = 1/2."],
                   ["<code>DirichletLZerosOnLine</code>", "Every zero of L(χ, s) with 0 &lt; Re s &lt; 1 lies on Re s = 1/2."]),
                  (["<code>PrimitiveDirichletLZerosOnLine</code>", "Същото, само за примитивни характери."],
                   ["<code>PrimitiveDirichletLZerosOnLine</code>", "The same, for primitive characters only."]),
              ]))
add(cell_card(4, ("Формулировка на твърдението", "The formal statement"), 3,
    ("Показва файла от 16 реда, който определя какво се доказва. Това е единствената част, която човек може реално да прочете и оцени.",
     "Shows the 16-line file that defines what is proved. This is the one part a human can actually read and judge."),
    [("<code>import Mathlib</code> е единственият внос: ζ, L-функциите и комплексните числа са от Mathlib {{c:mathlib}}, {{c:loeffler}}, а не са определени наново.",
      "<code>import Mathlib</code> is the only import: ζ, L-functions and the complex numbers come from Mathlib {{c:mathlib}}, {{c:loeffler}}, not redefined."),
     ("В <code>src/Main.lean</code> теоремата <code>riemannHypothesis</code> е от тип <code>RiemannHypothesis</code> на самия Mathlib, а редът <code>riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis</code> се компилира. Значи първото определение е същото твърдение.",
      "In <code>src/Main.lean</code> the theorem <code>riemannHypothesis</code> has Mathlib's own type <code>RiemannHypothesis</code>, and the line <code>riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis</code> compiles. So the first definition is the same statement."),
     ("Теоремите 2–4 не казват нищо за нулите с Re s ≤ 0: обобщената хипотеза се отнася за критичната зона.",
      "Theorems 2–4 say nothing about zeros with Re s ≤ 0: the generalized hypothesis concerns the critical strip.")],
    ("Показва се точно този текст, 16 реда, без нови определения на ζ или L. Това е първият от четирите критерия: формулировката е вярна. Проверява я човек, не Lean {{c:xena}}, {{c:leanfro}}.",
     "You see exactly this text, 16 lines, with no new definitions of ζ or L. This is the first of the four criteria: the statement is right. A human checks it, not Lean {{c:xena}}, {{c:leanfro}}."),
    out_pair("(същото като файла по-горе)", "(the same as the file above)"),
    ("Мигновено.", "Instant."),
    [("Ако файлът е по-дълъг или съдържа <code>axiom</code>, нов <code>def riemannZeta</code> или <code>sorry</code>, това не е тази версия. Трябва да се провери командата <code>git checkout</code> в клетка 3.",
      "If the file is longer or contains <code>axiom</code>, a new <code>def riemannZeta</code> or <code>sorry</code>, it is not this version. Check the <code>git checkout</code> command in cell 3.")],
    extra=stmt_extra))

add(cell_card(5, ("Изтегляне на готовия Mathlib", "Download the prebuilt Mathlib"), 4,
    ("Сваля предварително компилирания Mathlib, за да не се компилира отново.",
     "Downloads the precompiled Mathlib so that it is not built again."),
    [("<code>lake exe cache get</code>: Lake чете <code>lake-manifest.json</code>, клонира зависимостите (Mathlib, aesop, batteries, Qq и др.) на фиксирани ревизии и сваля готовите им файлове.",
      "<code>lake exe cache get</code>: Lake reads <code>lake-manifest.json</code>, clones the dependencies (Mathlib, aesop, batteries, Qq and others) at fixed revisions and downloads their ready-made files."),
     ("Ревизията на Mathlib е <code>56a00585…</code>, точно тази, с която е писано доказателството.",
      "The Mathlib revision is <code>56a00585…</code>, exactly the one the proof was written against."),
     ("Без кеша компилирането на Mathlib добавя около 85 минути {{c:sernau}}.",
      "Without the cache, building Mathlib adds about 85 minutes {{c:sernau}}.")],
    ("Редове за всяка зависимост и накрая броя на изтеглените файлове: 9 031.",
     "Lines for each dependency and finally the number of downloaded files: 9,031."),
    out_pair("info: mathlib: fetching revision '56a005855ea17e0b0958f73ec801ae140b0a1679' from https://github.com/leanprover-community/mathlib4\ninfo: mathlib: checking out revision '56a005855ea17e0b0958f73ec801ae140b0a1679'\n… (същото за plausible, LeanSearchClient, importGraph, proofwidgets, aesop, Qq, batteries, Cli)\nAttempting to download 9031 file(s) from leanprover-community/mathlib4 cache at https://cache.mathlib.org/mathlib4-master\nDownloaded: 9031 file(s) [attempted 9031/9031 = 100%]\nDecompressed 9031 file(s)",
             "info: mathlib: fetching revision '56a005855ea17e0b0958f73ec801ae140b0a1679' from https://github.com/leanprover-community/mathlib4\ninfo: mathlib: checking out revision '56a005855ea17e0b0958f73ec801ae140b0a1679'\n… (same for plausible, LeanSearchClient, importGraph, proofwidgets, aesop, Qq, batteries, Cli)\nAttempting to download 9031 file(s) from leanprover-community/mathlib4 cache at https://cache.mathlib.org/mathlib4-master\nDownloaded: 9031 file(s) [attempted 9031/9031 = 100%]\nDecompressed 9031 file(s)"),
    ("Минути.", "Minutes; we did not time it precisely."),
    [("Клетката не бива да се прекъсва: недовършено изтегляне може да остави повредени архиви. При грешка за архив се пуска <code>!lake exe cache get!</code> (с удивителен знак в края), който сваля файловете отново.",
      "Do not interrupt the cell: a half-finished download can leave corrupted archives. For an archive error run <code>!lake exe cache get!</code> (with an exclamation mark at the end), which downloads the files again.")]))

add(cell_card(6, ("Компилиране (продължителната стъпка)", "Build (the long step)"), 5,
    ("Стартира компилирането във фонов режим и предотвратява двойно стартиране.",
     "Starts the build in the background and guards against starting it twice."),
    [("<code>pgrep -f '[l]ake build'</code>: търси работещ <code>lake build</code>. Скобите около <code>l</code> не позволяват на командата да намери самата себе си.",
      "<code>pgrep -f '[l]ake build'</code>: looks for a running <code>lake build</code>. The brackets around <code>l</code> stop the command from finding itself."),
     ("<code>if running: print(…)</code>: ако вече върви, не стартира втори. При настоящото изпълнение първият опит завърши с грешка „no such file or directory“, вероятно поради конкуренция между процеси, но причината не е установена.",
      "<code>if running: print(…)</code>: if it already runs, it does not start a second one. In our run the first attempt failed with “no such file or directory”, probably a race between processes, but the cause was not established."),
     ("<code>nohup sh -c 'lake build &gt; build.log; lake build &gt; build2.log' &amp;</code>: пуска в отделен процес, независим от клетката. Първото преминаване пише в <code>build.log</code>. Второто почти не отнема време, ако първото е успяло, а ако първото е завършило с грешка по преходна причина, продължава от мястото на спиране. Lake не започва отначало.",
      "<code>nohup sh -c 'lake build &gt; build.log; lake build &gt; build2.log' &amp;</code>: runs in a separate process, independent of the cell. The first pass writes to <code>build.log</code>. The second is almost free if the first succeeded, and if the first failed for a transient reason it resumes where it stopped. Lake does not start over."),
     ("<code>os.remove</code> на логовете: изтрива записите от предишен опит.", "<code>os.remove</code> on the logs: clears traces of an earlier attempt.")],
    ("Клетката приключва веднага със съобщение, а компилирането продължава на заден план.",
     "The cell finishes at once with a message while the build keeps running in the background."),
    out_pair("✓ Стартирано във фонов режим. Следи напредъка със следващата клетка и не затваряй тетрадката.",
             "✓ Started in the background. Monitor progress with the next cell and do not close the notebook."),
    ("Sutherland отчита около 33 минути на машина със 128 GB {{c:suth_short}}. При настоящото изпълнение компилирането отне около 82 минути с A100 GPU и High-RAM (12 ядра, 83 GB) и около 150 минути за цялата тетрадка на машина с процесор (8 ядра, 51 GB).",
     "Sutherland reports about 33 minutes on a machine with 128 GB {{c:suth_short}}. In our run the build took about 82 minutes with an A100 GPU and High-RAM (12 cores, 83 GB), and about 150 minutes for the whole notebook on a CPU machine (8 cores, 51 GB)."),
    [("Ако клетката съобщи, че компилирането вече върви, не се пуска втори път.", "If the cell says it is already running, do not start it a second time."),
     ("Ако връзката с Colab прекъсне и процесът изчезне, клетката се пуска отново. Lake продължава от направеното.",
      "If the Colab connection drops and the process disappears, run the cell again. Lake continues from what was done.")]))

add(callout("", "При прекъсване на интернет връзката или продължителна липса на активност", "If the internet connection drops or there is a long period of inactivity",
    "<p>Компилирането не се извършва на компютъра на потребителя, а на виртуалната машина на Google; браузърът само показва какво се случва там. След компилирането на всеки модул Lake записва междинния резултат във файлове в папката <code>.lake/build</code> на проекта (<code>.olean</code>, <code>.ilean</code> и <code>.trace</code>). Благодарение на тях при повторно пускане вече готовите модули се прескачат и работата продължава от мястото на спиране. Тези файлове обаче се намират на диска на виртуалната машина и съществуват само докато тя съществува.</p>"
    "<p><b>Кратко прекъсване на връзката.</b> Компилирането продължава, защото клетка 6 го стартира като отделен фонов процес, независим от браузъра. След възстановяване на връзката Colab обикновено се свързва отново със същата машина. Изходът на клетка 7 може временно да не се обновява; тогава тя се спира с бутона ■ и се пуска отново. Клетка 6 не се пуска повторно.</p>"
    "<p><b>Продължително прекъсване или липса на активност.</b> Colab може да прекрати сесията и да изтрие виртуалната машина заедно с всички файлове, включително вече компилираните модули. Точните срокове не се обявяват и зависят от плана {{c:colabfaq}}. Признак за това е нова, празна сесия, в която клетка 7 не открива лог. Тогава проверката се започва отначало от клетка 1. За да се избегне това, разделът с тетрадката се държи отворен, а компютърът не бива да заспива до края на компилирането.</p>",
    "<p>The build does not run on the user's computer but on Google's virtual machine; the browser only shows what happens there. After compiling each module, Lake writes the intermediate result to files in the project's <code>.lake/build</code> folder (<code>.olean</code>, <code>.ilean</code> and <code>.trace</code>). Thanks to them, a new run skips the modules that are already done and continues where it stopped. These files, however, live on the virtual machine's disk and exist only as long as the machine does.</p>"
    "<p><b>A short loss of connection.</b> The build continues, because cell 6 starts it as a separate background process, independent of the browser. When the connection returns, Colab usually reconnects to the same machine. The output of cell 7 may stop updating for a while; then stop it with the ■ button and run it again. Do not run cell 6 again.</p>"
    "<p><b>A long interruption or inactivity.</b> Colab may end the session and delete the virtual machine together with all files, including the modules already compiled. The exact limits are not published and depend on the plan {{c:colabfaq}}. The sign is a new, empty session in which cell 7 finds no log. In that case the check starts again from cell 1. To avoid this, keep the notebook tab open and do not let the computer sleep until the build is finished.</p>"))
state_rows = [
    (["Върви", "<code>Напредък: 9710/9843 задачи (98.6%) | изминали: 75 мин | лог: build2.log</code><br><code>Процес: работи</code>", "Изчаква се; клетката се опреснява сама на всеки 5 минути."],
     ["Running", "<code>Progress: 9710/9843 jobs (98.6%) | elapsed: 75 min | log: build2.log</code><br><code>Process: running</code>", "Wait; the cell refreshes itself every 5 minutes."]),
    (["Успех", "<code>Напредък: 9842/9843 задачи (100.0%)</code><br><code>Процес: не работи</code><br><code>✓ Компилирането приключи успешно.</code>", "Продължава се с клетка 8. Броячът може да спре на 9842/9843: така беше при настоящото изпълнение, а решаващо е съобщението за успех."],
     ["Success", "<code>Progress: 9842/9843 jobs (100.0%)</code><br><code>Process: not running</code><br><code>✓ The build finished successfully.</code>", "Continue with cell 8. The counter may stop at 9842/9843: it did in our run, and the success message is what counts."]),
    (["Неуспех", "<code>✖ [9070/9843] Building Lib.General.Algebra.TangentNakayama</code><br><code>error: no such file or directory (error code: 2)</code><br><code>error: build failed</code>", "Клетка 6 се пуска още веднъж. При настоящото изпълнение модулът се компилира самостоятелно и второто преминаване завърши."],
     ["Failure", "<code>✖ [9070/9843] Building Lib.General.Algebra.TangentNakayama</code><br><code>error: no such file or directory (error code: 2)</code><br><code>error: build failed</code>", "Run cell 6 once more. In our run the module built on its own and the second pass finished."]),
    (["Неясно", "Няма процес и няма съобщение за успех.", "Средата вероятно е прекъсната. Ако папката на проекта още съществува, клетка 6 се пуска отново; при нова, празна сесия се започва от клетка 1."],
     ["Unclear", "No process and no success message.", "The runtime was probably interrupted. If the project folder still exists, run cell 6 again; in a new, empty session start from cell 1."]),
]
state_extra = h4("Четирите състояния, които клетката показва", "The four states the cell shows") + table(
    (["Състояние", "Изход", "Действие"], ["State", "Output", "Action"]), state_rows)
add(cell_card(7, ("Следене на текущото състояние (опреснява се на всеки 5 минути)", "Monitor the current state (refreshes every 5 minutes)"), 6,
    ("Показва текущото състояние на компилирането: колко от 9 843 задачи са готови, колко минути са изминали, дали процесът работи и дали компилирането е завършило успешно или с грешка. Опреснява се сама на всеки 5 минути и спира сама в края.",
     "Shows the current state of the build: how many of the 9,843 jobs are done, how many minutes have passed, whether the process is running, and whether the build succeeded or failed. It refreshes itself every 5 minutes and stops by itself at the end."),
    [("<code>pgrep</code>: дали процесът работи.", "<code>pgrep</code>: whether the process is alive."),
     ("Чете най-новия от <code>build.log</code> и <code>build2.log</code>.", "Reads the newer of <code>build.log</code> and <code>build2.log</code>."),
     ("<code>re.findall(r\"\\[(\\d+)/(\\d+)\\]\")</code>: извлича брояча на задачите <code>[N/9843]</code>. 9 843 е общият им брой.",
      "<code>re.findall(r\"\\[(\\d+)/(\\d+)\\]\")</code>: extracts the job counter <code>[N/9843]</code>. 9,843 is the total number of jobs."),
     ("Изминалото време се смята от момента, в който клетка 6 е стартирала компилирането.", "The elapsed time is counted from the moment cell 6 started the build."),
     ("<code>clear_output</code> и <code>time.sleep(300)</code>: изходът се заменя на всеки 5 минути. Докато клетката върви, другите клетки чакат; това не пречи, защото клетка 8 и без това изчаква края.",
      "<code>clear_output</code> and <code>time.sleep(300)</code>: the output is replaced every 5 minutes. While the cell runs, other cells wait; that is fine, because cell 8 waits for the end anyway."),
     ("<code>Build completed successfully</code> е съобщението за успех на Lake. <code>✖</code> или <code>error: build failed</code> означава неуспех.",
      "<code>Build completed successfully</code> is Lake's success message. <code>✖</code> or <code>error: build failed</code> means failure.")],
    ("Изходът показва едно от четири състояния: компилирането върви, завършило е успешно, завършило е с грешка или процесът е спрял без съобщение за успех. Броячът е по-надеждна мярка за напредък от броя на <code>.olean</code> файловете: при повторно преминаване Lake преизползва готови модули, без да създава нови файлове. Часът в изхода е по UTC, защото така е настроен часовникът на машината в Colab.",
     "The output shows one of four states: the build is running, it has succeeded, it has failed, or the process has stopped without a success message. The counter is a more reliable measure of progress than the number of <code>.olean</code> files: on a second pass Lake reuses finished modules without creating new files. The time in the output is UTC, the clock of the Colab machine."),
    tw("p", "Докато компилирането върви, изходът се заменя на всеки 5 минути, например:", "While the build runs, the output is replaced every 5 minutes, for example:", "small")
    + out_pair("Напредък: 9710/9843 задачи (98.6%) | изминали: 75 мин | лог: build2.log\nПроцес: работи\nОбновено: 21:14:05 UTC (следваща проверка след 5 минути; спиране: бутонът ■ до клетката)",
               "Progress: 9710/9843 jobs (98.6%) | elapsed: 75 min | log: build2.log\nProcess: running\nUpdated: 21:14:05 UTC (next check in 5 minutes; to stop: the ■ button next to the cell)")
    + tw("p", "След успешен край клетката спира и остава:", "After a successful finish the cell stops and shows:", "small")
    + out_pair("Напредък: 9842/9843 задачи (100.0%) | изминали: 82 мин | лог: build2.log\nПроцес: не работи\n✓ Компилирането приключи успешно. Продължи със следващата клетка.",
               "Progress: 9842/9843 jobs (100.0%) | elapsed: 82 min | log: build2.log\nProcess: not running\n✓ The build finished successfully. Continue with the next cell."),
    ("Колкото трае компилирането: около 82 минути с A100 и High-RAM, около 130 минути на машина с процесор и High-RAM.", "As long as the build lasts: about 82 minutes with A100 and High-RAM, about 130 minutes on a CPU machine with High-RAM."),
    [("Ако броячът не расте дълго, а процес има, се изчаква още: някои модули изискват повече време. Ако процес няма и няма успех, вж. таблицата.",
      "If the counter does not grow for a long time while a process exists, wait more: some modules are heavy. If there is no process and no success, see the table."),
     ("Ако клетката бъде спряна с ■, компилирането продължава. За ново следене клетката се пуска отново.", "If the cell is stopped with ■, the build continues. To monitor again, run the cell again.")],
    extra=state_extra))

add(cell_card(8, ("Окончателната проверка на аксиомите", "The final axiom check"), 7,
    ("Пита Lean от какво зависят петте теореми и проверява отговора автоматично.",
     "Asks Lean what the five theorems depend on and checks the answer automatically."),
    [("<code>lake env lean scripts/PrintAxioms.lean</code>: пуска скрипт от пет реда, който импортира <code>Main</code> и за всяка теорема изпълнява <code>#print axioms</code>.",
      "<code>lake env lean scripts/PrintAxioms.lean</code>: runs a five-line script that imports <code>Main</code> and runs <code>#print axioms</code> for each theorem."),
     ("<code>ALLOWED</code>: допустимите аксиоми, трите стандартни.", "<code>ALLOWED</code>: the permitted axioms, the three standard ones."),
     ("<code>ok</code>: очакват се точно 5 реда и всички аксиоми да са от допустимото множество. При <code>sorryAx</code> или друго име проверката не минава.",
      "<code>ok</code>: we expect exactly 5 lines with every axiom in the permitted set. <code>sorryAx</code> or any other name makes it fail.")],
    ("Пет реда, по един за всяка теорема, и накрая решение на клетката. Първият ред е хипотезата на Риман.",
     "Five lines, one per theorem, and finally the cell's verdict. The first line is the Riemann Hypothesis."),
    out_pair(AX + "\n✓ ПРОВЕРКАТА МИНА: и петте теореми (включително riemannHypothesis) зависят само от propext, Classical.choice, Quot.sound.",
             AX + "\n✓ CHECK PASSED: all five theorems (including riemannHypothesis) depend only on propext, Classical.choice, Quot.sound."),
    ("Около 7 секунди при настоящото изпълнение.", "About 7 seconds in our run."),
    [("Грешка за липсващ модул значи, че компилирането не е завършило. Проверява се отново клетка 7.",
      "An error about a missing module means the build did not finish. Go back to cell 7."),
     ("Съобщението «Нещо не е както се очаква» значи, че броят на теоремите не е 5 или се е появила друга аксиома. Вж. следващия раздел.",
      "The message “Something is not as expected” means the number of theorems is not 5 or another axiom showed up. See the next section.")]))
add("</section>")

# ------------------------------------------------------------------ 4. success
add("<section>")
add(h2("success", "4. Съдържание на успешния край", "4. Content of a successful finish"))
add(P("Успехът има три слоя. Едва трите заедно означават това, което човек обикновено има предвид, когато казва «доказателството е проверено». Всеки слой е различен вид сигнал и всеки има граница.",
      "Success has three layers. Only the three together mean what people usually have in mind when they say “the proof is checked”. Each layer is a different kind of signal and each has a limit."))

layers = [
 ("1", "Слой 1: „Build completed successfully (9843 jobs)“", "Layer 1: “Build completed successfully (9843 jobs)”",
  "Това съобщение извежда Lake в края на клетка 7. Той е изпълнил всичките 9 843 задачи: компилирал е или е преизползвал готовия резултат за всеки модул на проекта и на зависимостите му, включително Mathlib. За всеки модул Lean е проверил всяко определение и всяка теорема, а ядрото е приело резултата. Няма нито една грешка.",
  "This is what Lake prints at the end of cell 7. It has run all 9,843 jobs: it compiled or reused the finished result for every module of the project and of its dependencies, Mathlib included. For each module Lean checked every definition and theorem, and the kernel accepted the result. There is not a single error.",
  "",
  "", ),
 ("2", "Слой 2: списъкът с аксиоми", "Layer 2: the axiom list",
  "Клетка 8 пита за всяка от петте теореми от какво зависи тя, директно или чрез други теореми. Очакват се само <code>propext</code>, <code>Classical.choice</code> и <code>Quot.sound</code>, стандартните аксиоми на Lean {{c:suth_short}}. Пет реда значи пет теореми. В настоящото изпълнение и петте реда са точно такива.",
  "Cell 8 asks, for each of the five theorems, what it depends on, directly or through other theorems. We expect only <code>propext</code>, <code>Classical.choice</code> and <code>Quot.sound</code>, Lean's standard axioms {{c:suth_short}}. Five lines mean five theorems. In this run all five lines are exactly that.",
  "",
  ""),
 ("3", "Слой 3: доказаното твърдение", "Layer 3: the proved statement",
  "Списъкът с аксиоми е смислен само ако петте твърдения казват това, което мислим. Те са във <code>src/Statements.lean</code>, 16 реда (клетка 4). Първата от петте теореми, <code>riemannHypothesis</code>, доказва твърдението <code>RiemannHypothesis</code> точно във вида, в който то е формулирано в Mathlib, т.е. самата хипотеза на Риман. Тази формулировка е изготвена и проверена от общността {{c:leanfro}}.",
  "The axiom list is meaningful only if the five statements say what we think. They are in <code>src/Statements.lean</code>, 16 lines (cell 4). The first of the five theorems, <code>riemannHypothesis</code>, proves the statement <code>RiemannHypothesis</code> exactly as it is formulated in Mathlib, that is, the Riemann Hypothesis itself. That formulation was written and reviewed by the community {{c:leanfro}}.",
  "",
  ""),
]
for n, tb, te, wb, we, nb, ne in layers:
    add('<article class="layer"><header class="layer-head"><span class="badge">%s</span><h3>%s</h3></header>' % (n, sp(tb, te))
        + P(wb, we)
        + ((h4("Граници", "Limits") + P(nb, ne)) if nb else "") + "</article>")

add(P("Lean FRO и Mathlib Initiative формулират четири критерия за доверие {{c:leanfro}}. Почти същите четири въпроса са разгледани и в блога на проекта Xena, воден от Кевин Бъзард (Imperial College London) {{c:xena}}. Таблицата показва кое покрива настоящата тетрадка.",
      "Lean FRO and the Mathlib Initiative state four criteria for trust {{c:leanfro}}. Almost the same four questions are also discussed on the Xena Project blog, run by Kevin Buzzard (Imperial College London) {{c:xena}}. The table shows what our notebook covers."))
add(table((["Критерий", "Клетка", "Направено в настоящата проверка"],
           ["Criterion", "Cell", "Done in this check"]), [
    (["1. Формулировката съответства на хипотезата", "4", "Прочетена от човек; не е експертна оценка"],
     ["1. The statement matches the hypothesis", "4", "Read by a human; not an expert review"]),
    (["2. Кодът се компилира", "6, 7", "Да: 9 843 задачи"],
     ["2. The code compiles", "6, 7", "Yes: 9,843 jobs"]),
    (["3. Доказва точно тази теорема, без заобикаляне", "8", "Аксиомите да. В пълната проверка (раздел 6): <code>lake comparator --paranoid</code> ✓"],
     ["3. It proves exactly this theorem, with no tricks", "8", "Axioms yes. In the full check (section 6): <code>lake comparator --paranoid</code> ✓"]),
    (["4. Резултатът не зависи от евентуална грешка в ядрото на Lean (проверява се с други, независимо написани ядра)", "—", "В основната тетрадка: само стандартното ядро. В пълната проверка (раздел 6): приет и от <code>con-ron</code>, <code>con-leche</code>, <code>lean4lean</code> и <code>leanchecker</code>"],
     ["4. The result does not depend on a possible bug in the Lean kernel (checked with other, independently written kernels)", "—", "In the main notebook: only the standard kernel. In the full check (section 6): also accepted by <code>con-ron</code>, <code>con-leche</code>, <code>lean4lean</code> and <code>leanchecker</code>"]),
]))


add(callout("ok addon", "Формулировка на резултата от проверката", "Statement of the result of the check",
    "<p>«Компактната версия на формалното доказателство е компилирана успешно с Lean 4.35.0 в Google Colab. Петте крайни теореми, включително <code>riemannHypothesis</code> във формулировката на Mathlib, зависят единствено от стандартните аксиоми <code>propext</code>, <code>Classical.choice</code> и <code>Quot.sound</code>.»</p><p>След пълната проверка (раздел 6) може да се добави: «Доказателството е прието и от независимите проверители nanoda, lean4lean, con-leche и con-ron и от <code>lake comparator --paranoid</code>, а експортът съвпада байт по байт с публикувания от Sutherland.»</p><p>И в двата случая: «Проверката не обхваща оценка на математическия аргумент и рецензия на доказателството.»</p>",
    "<p>“The compact edition of the formal proof was compiled successfully with Lean 4.35.0 in Google Colab. The five final theorems, including <code>riemannHypothesis</code> in Mathlib's formulation, depend only on the standard axioms <code>propext</code>, <code>Classical.choice</code> and <code>Quot.sound</code>.”</p><p>After the full check (section 6) one may add: “The proof was also accepted by the independent checkers nanoda, lean4lean, con-leche and con-ron and by <code>lake comparator --paranoid</code>, and the export matches the one published by Sutherland byte for byte.”</p><p>In both cases: “The check does not cover an assessment of the mathematical argument or a review of the proof.”</p>"))
add("</section>")

# ------------------------------------------------------------------ 6. download
add("<section>")
add(h2("download", "5. Цялата тетрадка на основната проверка", "5. The complete notebook of the basic check"))
add(P("Тетрадката е налична в два варианта: на български и на английски. Кодът в тях е идентичен, различават се само обясненията и съобщенията. Тя се отваря директно в Colab, без изтегляне и качване на файлове.",
      "The notebook is available in two versions: Bulgarian and English. The code in them is identical; only the explanations and messages differ. It opens directly in Colab, without downloading or uploading any files."))
add('<div class="dl3">'
  '<div class="dl-card" lang="bg"><h3>Български</h3>'
  '<p><a class="btn" href="https://colab.research.google.com/drive/1QOX1za0QxF3okTuLLkMQmtwhRtv9kMx1" target="_blank" rel="noopener">Отвори в Colab</a></p>'
  + P("GRH_Lean_check_BG.ipynb", "GRH_Lean_check_BG.ipynb") + '</div>'
  '<div class="dl-card" lang="en"><h3>English</h3>'
  '<p><a class="btn" href="https://colab.research.google.com/drive/1VphHpvT7s6stc6p4NDqBDrnvvm60_0L2" target="_blank" rel="noopener">Open in Colab</a></p>'
  + P("GRH_Lean_check_EN.ipynb", "GRH_Lean_check_EN.ipynb") + '</div>'
  '</div>')
add(ol([
    ("Тетрадката се отваря в нов раздел на браузъра, в Colab, с Google акаунта на читателя. Ако няма вход в акаунт, Colab го иска.",
     "The notebook opens in a new browser tab, in Colab, with the reader's own Google account. If not signed in, Colab asks for it."),
    ("Преди първата клетка се задава типът на машината, както е описано в раздел 3: <i>Runtime → Change runtime type</i> → Процесор и включен High-RAM.",
     "Before the first cell, set the machine type as described in section 3: <i>Runtime → Change runtime type</i> → CPU with High-RAM on."),
    ("При първото пускане на клетка Colab показва предупреждение, че тетрадката не е създадена от Google. Натиска се „Run anyway“ (или „Изпълни въпреки това“).",
     "When the first cell is run, Colab warns that the notebook was not authored by Google. Press “Run anyway”."),
    ("Тетрадката се изпълнява в собствената сесия на читателя. Оригиналният файл остава непроменен; ако е нужно да се запазят промени, се избира <i>File → Save a copy in Drive</i>.",
     "The notebook runs in the reader's own session. The original file stays unchanged; to keep changes, choose <i>File → Save a copy in Drive</i>."),
]))
add(h3("Резервно копие на доказателството", "Backup copy of the proof"))
add(P("Тетрадките изтеглят доказателството от публичното хранилище <code>github.com/lsernau/grh-lean</code> на закрепената версия (commit) <code>72fead102f663d5c7a407964a13dc0cf9d977207</code> {{c:sernau}}. Ако в хранилището се появят промени, тетрадката пак взема същата версия, защото хешът на commit-а е отпечатък на цялото съдържание. Ако хранилището изчезне, клетка 3 спира с грешка, вместо да провери нещо друго.",
      "The notebooks download the proof from the public repository <code>github.com/lsernau/grh-lean</code> at the pinned version (commit) <code>72fead102f663d5c7a407964a13dc0cf9d977207</code> {{c:sernau}}. If changes appear in the repository, the notebook still takes the same version, because the commit hash is a fingerprint of the whole content. If the repository disappears, cell 3 stops with an error instead of checking something else."))
add(P("Като резервно копие е запазен архив на хранилището в Google Drive. Съдържанието му е сравнено файл по файл с commit <code>72fead1…</code> и съвпада напълно; към 30 ноември 2026 г. това е и единственият commit в хранилището.",
      "As a backup, an archive of the repository has been kept in Google Drive. Its content was compared file by file with commit <code>72fead1…</code> and matches completely; as of 30 November 2026 this is also the only commit in the repository."))
add(table((["", ""], ["", ""]), [
    (["Архив", '<a href="https://drive.google.com/file/d/14y6g16t7GZb7dwryBEC0c0XYxVs8kcP7/view" target="_blank" rel="noopener">grh-lean-main.zip</a>'],
     ["Archive", '<a href="https://drive.google.com/file/d/14y6g16t7GZb7dwryBEC0c0XYxVs8kcP7/view" target="_blank" rel="noopener">grh-lean-main.zip</a>']),
    (["Размер", "12 427 464 байта"], ["Size", "12,427,464 bytes"]),
    (["SHA-256", "<code>e6743c8068c1bfaf426f459a5b1e5468e09f23da82c5792421b014b1f0513ea3</code>"],
     ["SHA-256", "<code>e6743c8068c1bfaf426f459a5b1e5468e09f23da82c5792421b014b1f0513ea3</code>"]),
]).replace("<thead><tr><th></th><th></th></tr></thead>", ""))
add(P("Отпечатъкът на изтегления архив се проверява в Windows с <code>certutil -hashfile grh-lean-main.zip SHA256</code>, а в Linux, macOS или Colab с <code>sha256sum grh-lean-main.zip</code>. Ако резултатът съвпада с горния, файлът е непроменен.",
      "The fingerprint of the downloaded archive is checked on Windows with <code>certutil -hashfile grh-lean-main.zip SHA256</code>, and on Linux, macOS or Colab with <code>sha256sum grh-lean-main.zip</code>. If the result matches the one above, the file is unchanged."))
add("</section>")

# ------------------------------------------------------------------ 7. references (placeholder, filled after numbering)
add('<section><h2 id="references">%%REFTITLE%%</h2>%%REFS%%</section>')

# ------------------------------------------------------------------ appendix
FULL_BG = "1851PwrfsMfF94GdtzN9e95ndp0N2ex2Z"; FULL_EN = "1S74Bsezh3ezHx6b1ORmHOweBoK8uDYR-"
APP = []
APP.append("<section>")
APP.append(h2("fullcheck", "6. Пълна проверка", "6. Full check"))
APP.append(P("Тетрадката „Пълна проверка“ съдържа основната проверка (клетки 1–8, същите като в раздел 3) и след нея допълнителни проверки (клетки 9–17). Те повтарят всички машинни проверки на компактната версия, публикувани от Andrew Sutherland {{c:suth_short}}, с неговите команди. Всичко е в една тетрадка, защото всяка тетрадка в Colab работи на собствена виртуална машина, а допълнителните проверки използват вече компилирания проект.",
             "The “Full check” notebook contains the main check (cells 1–8, the same as in section 3) followed by extra checks (cells 9–17). They repeat all the machine checks of the compact edition published by Andrew Sutherland {{c:suth_short}}, using his commands. Everything is in one notebook because each Colab notebook runs on its own virtual machine, and the extra checks use the project already built."))
APP.append(table((["Клетка", "Предназначение"], ["Cell", "Purpose"]), [
    (["9", "Проверява дали проектът е компилиран и дали в инструментариума на Lean са налични нужните програми."],
     ["9", "Checks that the project is built and that the needed programs are present in the Lean toolchain."]),
    (["10", "Ядрото на Lean (<code>leanchecker</code>) проверява отново всеки от 794-те модула на доказателството."],
     ["10", "Lean's kernel (<code>leanchecker</code>) checks each of the proof's 794 modules again."]),
    (["11", "Експортира доказателството на петте теореми в общ текстов формат (около 5,2 GB) и сравнява размера и отпечатъка SHA-256 с публикуваните от Sutherland. Съвпадението означава байт по байт същия резултат."],
     ["11", "Exports the proof of the five theorems in a common text format (about 5.2 GB) and compares its size and SHA-256 fingerprint with those published by Sutherland. A match means byte-for-byte the same result."]),
    (["12–13", "Пуска във фонов режим и следи четири независими проверителя върху експорта: <code>con-ron</code>, <code>con-leche</code>, <code>lean4lean</code> и <code>leanchecker --from-export</code>."],
     ["12–13", "Starts in the background and monitors four independent checkers on the export: <code>con-ron</code>, <code>con-leche</code>, <code>lean4lean</code> and <code>leanchecker --from-export</code>."]),
    (["14", "Обобщение с ✓ или ✗ за всяка проверка."], ["14", "A summary with ✓ or ✗ for each check."]),
    (["15–17", "По избор: <code>lake comparator --paranoid</code> сравнява машинно доказаните теореми с формулировките и проверява доказателството в параноичен режим и с nanoda. Изпълнена успешно на 29 ноември 2026 г. (раздел 7)."],
     ["15–17", "Optional: <code>lake comparator --paranoid</code> compares the proved theorems with the statements by machine and checks the proof in paranoid mode and with nanoda. Run successfully on 29 November 2026 (section 7)."]),
]))
APP.append(P("За тази тетрадка се препоръчва <b>A100 GPU с High-RAM</b>, която в Colab дава <b>12 ядра</b> и около 83 GB RAM: при настоящото изпълнение Comparator е изпълнен именно на такава машина, а клетки 9–14 на процесор с High-RAM (8 ядра). Клетки 1–8 изискват същото като основната тетрадка (поне 24 GB RAM, около 150 минути). Допълнителните проверки изискват около 15 GB RAM в пиковия момент и при настоящото изпълнение отнеха около 2 ч 20 мин на 8 ядра. Клетки 15–17 пускат по избор <code>lake comparator --paranoid</code>, за който авторите на хранилището grh-lean препоръчват около 64 GB RAM {{c:sernau}}; при настоящото изпълнение той не надхвърли около 13 GB и отне около 4 часа на 12 ядра.",
             "The <b>A100 GPU with High-RAM</b>, which in Colab gives <b>12 cores</b> and about 83 GB of RAM, is recommended for this notebook: in this run Comparator ran on exactly such a machine, and cells 9–14 on CPU with High-RAM (8 cores). Cells 1–8 need the same as the main notebook (at least 24 GB of RAM, about 150 minutes). The extra checks need about 15 GB of RAM at peak and took about 2 h 20 min on 8 cores in this run. Cells 15–17 optionally run <code>lake comparator --paranoid</code>, for which the authors of the grh-lean repository recommend about 64 GB of RAM {{c:sernau}}; in this run it did not exceed about 13 GB and took about 4 hours on 12 cores."))
APP.append(callout("accent", "", "",
    "<p>При настоящото изпълнение се оказа, че <code>lake comparator --paranoid</code> във версия 4.35 пуска сам всички проверители от клетки 12–13: <code>con-ron</code>, <code>con-leche</code>, <code>lean4lean</code> и стандартното ядро на Lean, а освен тях nanoda и параноичното ядро. Затова клетки 12–14 частично се дублират с Comparator. Те са оставени в тетрадката, защото работят върху експорта от клетка 11 и дават резултат за около час, без да се чака целият Comparator. Клетки 10 и 11 не се покриват от Comparator: повторната проверка на 794-те модула и побитовото сравнение на експорта с публикувания от Sutherland са налични само в тях.</p>",
    "<p>In this run it turned out that <code>lake comparator --paranoid</code> in version 4.35 runs by itself all the checkers of cells 12–13: <code>con-ron</code>, <code>con-leche</code>, <code>lean4lean</code> and Lean's standard kernel, plus nanoda and the paranoid kernel. Cells 12–14 therefore partly duplicate Comparator. They are kept in the notebook because they work on the export from cell 11 and give a result in about an hour without waiting for the whole of Comparator. Cells 10 and 11 are not covered by Comparator: the replay of the 794 modules and the byte-for-byte comparison of the export with Sutherland's are available only there.</p>"))
APP.append('<div class="dl3">'
  '<div class="dl-card" lang="bg"><h3>Български</h3>'
  '<p><a class="btn" href="https://colab.research.google.com/drive/' + FULL_BG + '" target="_blank" rel="noopener">Отвори в Colab</a></p>'
  '<p>GRH_Lean_full_check_BG.ipynb</p></div>'
  '<div class="dl-card" lang="en"><h3>English</h3>'
  '<p><a class="btn" href="https://colab.research.google.com/drive/' + FULL_EN + '" target="_blank" rel="noopener">Open in Colab</a></p>'
  '<p>GRH_Lean_full_check_EN.ipynb</p></div>'
  '</div>')
APP.append("</section>")
COMP = dict(
    std_bg="✓ приема доказателството", std_en="✓ accepts the proof",
    fin_bg="✓ „Your solution is okay!“", fin_en="✓ “Your solution is okay!”",
    res_bg="Comparator работи около 4 часа (от около 18:48 до около 22:50 UTC). Най-високата наблюдавана памет беше около 13 GB от наличните 83.",
    res_en="Comparator ran for about 4 hours (from about 18:48 to about 22:50 UTC). The highest memory observed was about 13 GB of the 83 available.",
)
# ------------------------------------------------------------------ history
HIST = []
HIST.append("<section>")
HIST.append(h2("history", "7. История на настоящото изпълнение", "7. History of this run"))
HIST.append(P("На 29 ноември 2026 г. проверката е изпълнена три пъти в Colab. По-долу са резултатите в реда, в който са получени.",
              "On 29 November 2026 the check was run three times in Colab. The results are below, in the order in which they were obtained."))
HIST.append(table((["Изпълнение", "Машина", "Изпълнени стъпки и резултат"], ["Run", "Machine", "Steps run and result"]), [
    (["1. Основната тетрадка", "1 (CPU, 51 GB, 8 ядра)", "Клетки 1–8: ✓, около 150 минути"],
     ["1. The main notebook", "1 (CPU, 51 GB, 8 cores)", "Cells 1–8: ✓, about 150 minutes"]),
    (["2. Пълната проверка", "1 (CPU, 51 GB, 8 ядра)", "Клетки 1–8: ✓, под 130 минути. Клетки 9–14 (допълнителни проверки): ✓, около 2 ч 20 мин"],
     ["2. The full check", "1 (CPU, 51 GB, 8 cores)", "Cells 1–8: ✓, under 130 minutes. Cells 9–14 (extra checks): ✓, about 2 h 20 min"]),
    (["3. Пълната проверка с Comparator", "2 (A100, 83 GB, 12 ядра)", "Клетки 1–8: ✓, компилиране за около 82 минути. Клетки 15–17 (<code>lake comparator --paranoid</code>): ✓ „Your solution is okay!“, около 4 часа"],
     ["3. The full check with Comparator", "2 (A100, 83 GB, 12 cores)", "Cells 1–8: ✓, build in about 82 minutes. Cells 15–17 (<code>lake comparator --paranoid</code>): ✓ “Your solution is okay!”, about 4 hours"]),
]))
HIST.append(h3("Допълнителни проверки (изпълнение 2)", "Extra checks (run 2)"))
HIST.append(P("Тетрадката е изпълнена от начало до край в Colab на 29 ноември 2026 г. (51 GB RAM, 8 ядра). Клетки 1–8 отнеха по-малко от 130 минути, а допълнителните проверки около 2 ч 20 мин. Паметта не надхвърли около 14 GB.",
             "The notebook was run from start to finish in Colab on 29 November 2026 (51 GB RAM, 8 cores). Cells 1–8 took under 130 minutes and the extra checks about 2 h 20 min. Memory stayed at about 14 GB."))
HIST.append(table((["Проверка", "Резултат", "Време"], ["Check", "Result", "Time"]), [
    (["Повторна проверка на модулите (<code>leanchecker</code>)", "✓ 794 от 794 модула приети", "36 мин"], ["Module replay (<code>leanchecker</code>)", "✓ 794 of 794 modules accepted", "36 min"]),
    (["Експорт и отпечатък", "✓ 5 173 283 067 байта, SHA-256 <code>e4e38359…</code>, байт по байт като при Sutherland", "около 10 мин"], ["Export and fingerprint", "✓ 5,173,283,067 bytes, SHA-256 <code>e4e38359…</code>, byte for byte as for Sutherland", "about 10 min"]),
    (["<code>con-ron</code>", "✓ приети 204 579 декларации", "5 мин"], ["<code>con-ron</code>", "✓ 204,579 declarations accepted", "5 min"]),
    (["<code>con-leche</code>", "✓ приети 204 579 декларации", "10 мин"], ["<code>con-leche</code>", "✓ 204,579 declarations accepted", "10 min"]),
    (["<code>leanchecker --from-export</code>", "✓ стандартното ядро приема доказателството", "71 мин"], ["<code>leanchecker --from-export</code>", "✓ the standard kernel accepts the proof", "71 min"]),
    (["<code>lean4lean</code>", "✓ приет (код 0)", "75 мин"], ["<code>lean4lean</code>", "✓ accepted (exit code 0)", "75 min"]),
]))
HIST.append(P("Броят декларации (204 579) се различава малко от отчетените от Sutherland 204 583, защото той е пуснал тези проверители върху експорта на Comparator, а тук те са пуснати върху експорта от <code>leanexport</code>. Двата файла са получени от едно и също компилиране {{c:suth_short}}.",
             "The number of declarations (204,579) differs slightly from Sutherland's 204,583 because he ran these checkers on the Comparator export, while here they ran on the <code>leanexport</code> export. Both files come from the same build {{c:suth_short}}."))
HIST.append(h3("Comparator (изпълнение 3)", "Comparator (run 3)"))
HIST.append(P("<code>lake comparator --paranoid</code> е изпълнен на машина 2 (A100 GPU с High-RAM: 83 GB RAM, 12 ядра) с командата на Sutherland. Той изгражда задачата (<code>Challenge.lean</code>) и решението, експортира петте теореми и пуска последователно всички включени проверители.",
              "<code>lake comparator --paranoid</code> was run on machine 2 (A100 GPU with High-RAM: 83 GB RAM, 12 cores) with Sutherland's command. It builds the challenge (<code>Challenge.lean</code>) and the solution, exports the five theorems and runs all included checkers in turn."))
HIST.append(table((["Стъпка", "Резултат"], ["Step", "Result"]), [
    (["Изграждане на задачата и на решението", "✓"], ["Building the challenge and the solution", "✓"]),
    (["Експорт на петте теореми", "✓"], ["Export of the five theorems", "✓"]),
    (["nanoda (два пъти)", "✓ приема доказателството"], ["nanoda (twice)", "✓ accepts the proof"]),
    (["Параноично ядро на Lean", "✓ приема доказателството"], ["Lean's paranoid kernel", "✓ accepts the proof"]),
    (["lean4lean", "✓ 204 580 декларации"], ["lean4lean", "✓ 204,580 declarations"]),
    (["con-leche", "✓ 204 583 декларации"], ["con-leche", "✓ 204,583 declarations"]),
    (["con-ron", "✓ 204 583 декларации"], ["con-ron", "✓ 204,583 declarations"]),
    (["Стандартно ядро на Lean", "%%STD_BG%%"], ["Lean's standard kernel", "%%STD_EN%%"]),
    (["Окончателно решение на Comparator", "%%FIN_BG%%"], ["Comparator's final verdict", "%%FIN_EN%%"]),
]).replace("%%STD_BG%%", COMP["std_bg"]).replace("%%STD_EN%%", COMP["std_en"]).replace("%%FIN_BG%%", COMP["fin_bg"]).replace("%%FIN_EN%%", COMP["fin_en"]))
HIST.append(ul([
    ("<b>Съвпадение със Sutherland.</b> Броят на проверените декларации е точно същият като при него: 204 580 за lean4lean и 204 583 за con-leche и con-ron {{c:suth_short}}.",
     "<b>Match with Sutherland.</b> The number of checked declarations is exactly the same as his: 204,580 for lean4lean and 204,583 for con-leche and con-ron {{c:suth_short}}."),
    ("<b>Ресурси.</b> " + COMP["res_bg"], "<b>Resources.</b> " + COMP["res_en"]),
    ("<b>Изолация.</b> Colab не позволява изолираната среда <code>bwrap</code>, която Comparator използва. Затова е използван заместител без изолация, както са постъпили и авторите на хранилището grh-lean {{c:sernau}}. При Sutherland Comparator е работил в истинска изолирана среда. Самата проверка е същата; липсва само защитата срещу код, който би се опитал да повлияе на проверката отвън.",
     "<b>Isolation.</b> Colab does not allow the isolated environment <code>bwrap</code> that Comparator uses, so a stand-in without isolation was used, as the authors of the grh-lean repository did {{c:sernau}}. For Sutherland, Comparator ran in a real isolated environment. The check itself is the same; only the protection against code trying to influence the check from outside is missing."),
]))
HIST.append(h3("Ролята на Google Colab", "The role of Google Colab"))
HIST.append(P("Цялата проверка е изпълнена в Google Colab, от обикновен браузър, без инсталиране на нищо на собствения компютър. Colab осигури виртуални машини с достатъчно памет и ядра, за да бъдат компилирани 9 843 задачи, да бъдат пуснати четири независими проверителя (nanoda, lean4lean, con-leche и con-ron) и Comparator, който прие доказателството, и да бъде получен експорт, идентичен байт по байт с този на MIT. Машината с процесор и High-RAM изразходва около 0,26 изчислителни единици на час, а машината с A100 около 8, при наличен запас от около 570 единици по използвания план Google AI Pro {{c:colabai}}. Така проверка, която доскоро изискваше специализиран сървър, стана достъпна за всеки с платен абонамент от около 20 долара месечно.",
              "The whole check was run in Google Colab, from an ordinary browser, without installing anything on one's own computer. Colab provided virtual machines with enough memory and cores to build 9,843 jobs, run four independent checkers (nanoda, lean4lean, con-leche and con-ron) and Comparator, which accepted the proof, and obtain an export identical byte for byte to MIT's. The CPU machine with High-RAM used about 0.26 compute units per hour and the A100 machine about 8, against about 570 units available on the Google AI Pro plan used {{c:colabai}}. A check that until recently needed a dedicated server thus became available to anyone with a paid subscription of about 20 dollars a month."))
HIST.append("</section>")

ri = next(k for k, x in enumerate(B) if 'id="references"' in x)
B[ri:ri] = APP + HIST

BODY = "\n".join(B)

FIN = callout("finish", "Тук основната проверка приключва: клетка 8", "The basic check ends here: cell 8",
    "<p><b>Проверката е завършила едва когато клетка 8 изпише петте реда с аксиоми и под тях зеления ред «✓ ПРОВЕРКАТА МИНА».</b> Това е краят. След него няма нищо повече за изчакване или пускане.</p><p>Съобщението «Build completed successfully» в клетка 7 <b>още не е краят</b>: то казва само, че компилирането е завършило. То не изключва <code>sorry</code> и не показва какво е доказано. Затова не бива да се спира дотук. Подробно какво означава крайният резултат е в <a href=\"#success\">раздел 4</a>.</p>",
    "<p><b>The check is finished only when cell 8 prints the five axiom lines and, below them, the green line “✓ CHECK PASSED”.</b> That is the end. Nothing more is left to wait for or run afterwards.</p><p>The message “Build completed successfully” in cell 7 is <b>not yet the end</b>: it says only that the build went through. It does not rule out <code>sorry</code> and does not show what was proved. So do not stop there. What the final result means is explained in detail in <a href=\"#success\">section 4</a>.</p>")
BODY = BODY.replace('<article class="cell" id="cell-8">', FIN + '<article class="cell finish" id="cell-8">')
_i = BODY.index('id="cell-8"'); _j = BODY.index('</article>', _i) + len('</article>')
BODY = BODY[:_j] + '<p class="congrats" role="note">' + sp("С това основната проверка приключи. Поздравления!", "With this, the basic check is complete. Congratulations!") + '</p>' + BODY[_j:]

# ------------------------------------------------------------------ number the citations by first appearance
order = []


def number_for(key):
    if key not in order:
        order.append(key)
    return order.index(key) + 1


def repl(m):
    keys = m.group(1).split(",")
    return ", ".join('<a class="cite" href="#ref-%d">[%d]</a>' % (number_for(k), number_for(k)) for k in keys)


BODY = re.sub(r"\{\{c:([a-z0-9_,]+)\}\}", repl, BODY)
for k in REFS:
    if k not in order:
        raise SystemExit("unused reference: " + k)
items = []
for i, k in enumerate(order, 1):
    text = REFS[k].replace("[@leanfro@]", "[%d]" % (order.index("leanfro") + 1))
    items.append('<li id="ref-%d"><span class="refnum">[%d]</span><span class="reftext">%s</span></li>' % (i, i, text))
REFLIST = '<ol class="refs">' + "".join(items) + "</ol>"
REFTITLE = sp("Литература", "References")
BODY = BODY.replace("%%REFTITLE%%", REFTITLE).replace("%%REFS%%", REFLIST)

# ------------------------------------------------------------------ shell
CSS = open(ROOT + "page.css", encoding="utf8").read()
JS = open(ROOT + "page.js", encoding="utf8").read().replace("%%TITLE_BG%%", json.dumps(TITLE_BG)).replace("%%TITLE_EN%%", json.dumps(TITLE_EN))

NAV = ('<nav class="topbar" aria-label="Navigation"><div class="topbar-in"><div class="toc">'
       '<a href="#status">' + sp("Състояние", "Status") + '</a><a href="#lean">Lean</a><a href="#notebook">' + sp("Тетрадката", "Notebook") + '</a>'
       '<a href="#success">' + sp("Успешен край", "Success") + '</a>'
       '<a href="#download">' + sp("Файл", "File") + '</a><a href="#fullcheck">' + sp("Пълна проверка", "Full check") + '</a><a href="#history">' + sp("История", "History") + '</a><a href="#references">' + sp("Литература", "References") + '</a></div>'
       '<div class="langs" role="group" aria-label="Language"><button type="button" data-setlang="bg" aria-pressed="true">BG</button>'
       '<button type="button" data-setlang="en" aria-pressed="false">EN</button></div></div></nav>')

DOC = ('<!DOCTYPE html>\n<html lang="bg" data-lang="bg">\n<head>\n<meta charset="utf-8">\n'
       '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
       '<title>' + html.escape(TITLE_BG) + '</title>\n'
       '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
       '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&family=Spectral:wght@500;600&display=swap" rel="stylesheet">\n'
       '<style>\n' + CSS + '\n</style>\n</head>\n<body>\n' + NAV + '\n<main>\n' + BODY +
       '\n</main>\n<footer><p class="author">' + sp("<b>Димитър Петков Цветков</b>, НВУ „Васил Левски“, Велико Търново", "<b>Dimitar Petkov Tsvetkov</b>, Vasil Levski National Military University, Veliko Tarnovo") + '</p><p class="credit">' + sp("Страницата е съставена със съдействието на Claude (Anthropic) в духа на AIoT.", "This page was compiled with the assistance of Claude (Anthropic), in the spirit of AIoT.") + '</p></footer>\n<script>\n' + JS + '\n</script>\n</body>\n</html>\n')

open(ROOT + "index.html", "w", encoding="utf8").write(DOC)
print("written index.html", len(DOC), "bytes;", len(order), "references:", order)

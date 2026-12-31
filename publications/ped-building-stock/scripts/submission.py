"""Build the Frontiers upload files from the same QMD used on the project site.

Requires Pandoc, Python with python-docx and Pillow, and Node with sharp.
Use notebook 03 section 7 for print figures.
Run with --review after the Quarto HTML render to pin the review data links.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import subprocess
from pathlib import Path

from PIL import Image
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_preview/submission"
TMP = ROOT / "_preview/build"
PANDOC = os.environ.get("PED_PANDOC", "pandoc")
NODE = os.environ.get("PED_NODE", "node")
REV = "f57f311b99aa67dba8c906074a5bb1cfc01f2781"
ICON = re.compile(r"!\[\]\((results/figures/pathway_\w+\.svg)\)\{[^}]*\.pathway-symbol[^}]*\}")
REPO = "https://github.com/simonschaluppe/peq-higrube/blob/" + REV + "/publications/ped-building-stock/"
FIG = re.compile(r'^!\[(.*)\]\((results/figures/.*?)\)\{#(fig-[\w-]+) fig-alt="(.*?)"\}$', re.M)
TBL = re.compile(r"^: (.*?) \{#(tbl-[\w-]+)\}$", re.M)
EQ = re.compile(r"^\$\$ \{#(eq-[\w-]+)\}$", re.M)
SECTIONS = re.compile(r"^#{2,4} (.*?) \{#(sec-[\w-]+)\}$", re.M)
REFS = "\n\n# References\n\n::: {#refs}\n:::\n"


def parts():
    source = (ROOT / "manuscript.qmd").read_text(encoding="utf-8-sig")
    source = re.sub(r"\{\{< include (\S+) >\}\}",
                    lambda m: (ROOT / m[1]).read_text(encoding="utf-8-sig"), source)
    _, meta, body = source.split("---\n", 2)
    title = re.search(r"^title: '(.*)'", meta, re.M)[1]
    names = re.findall(r"^  - name: (.*)", meta, re.M)
    mail = re.search(r"email: (.+)", meta)[1]
    dept = re.search(r"department: (.*)", meta)[1]
    university = re.search(r"        name: (.*)", meta)[1]
    abstract = meta.split("abstract: |\n")[1].replace("\n  ", "\n").strip()
    body, rest = body.split("# Supplementary methods and tables {#sec-supplement}")
    supplement, declarations = rest.split("# Data availability statement {.unnumbered}")
    declarations = "# Data availability statement\n" + declarations.split("# References")[0]
    main = (f"# {title}\n\n**{names[0]}\\*, {', '.join(names[1:])}**\n\n"
            f"{dept}, {university}, Vienna, Austria\n\n"
            f"\\* Correspondence to {names[0]}, [{mail}](mailto:{mail})\n\n"
            "Original Research\n\n# Abstract\n\n" + abstract + "\n\n" + body.strip()
            + "\n\n" + declarations.replace(" {.unnumbered}", "") + REFS)
    return main, "# Supplementary methods and tables\n\n" + supplement.strip() + REFS


def raster(paths):
    # Rasterise SVG figures for consistent display in Word without external fonts on the reader's PC.
    script = TMP / "figures.cjs"
    script.write_text("""
const fs=require('node:fs'),path=require('node:path');
const sharp=require(process.env.PED_MODULES?path.join(process.env.PED_MODULES,'sharp'):'sharp');
(async()=>{
 for(const item of process.argv.slice(2)){
  const target=path.basename(item,'.svg')+'.png';
  if(fs.existsSync(target)&&fs.statSync(target).mtimeMs>fs.statSync(item).mtimeMs){
    const cached=await sharp(target).metadata();
    if(cached.width>=2300&&cached.width<=3400)continue;
  }
  const dims=await sharp(item).metadata();
  // Some librsvg builds scale point units twice when density changes.
  // Normalise the SVG viewport to pixels before rendering the Word copy.
  const svg=fs.readFileSync(item,'utf8').replace(/<svg[^>]*>/,tag=>tag
    .replace(/ width="[^"]+"/,' width="2450"')
    .replace(/ height="[^"]+"/,' height="'+Math.round(2450*dims.height/dims.width)+'"'));
  const width=target.startsWith('pathway_') ? 96 : 2450;
  await sharp(Buffer.from(svg)).resize({width}).flatten({background:'white'}).png().toFile(target);
 }
})().catch(err=>{console.error(err);process.exit(1)});
""", encoding="utf-8")
    subprocess.run([NODE, script, *[ROOT / p for p in paths if p.endswith(".svg")]],
                   cwd=TMP, check=True)
    for path in paths:
        if path.endswith(".png"):
            shutil.copyfile(ROOT / path, TMP / Path(path).name)


def prepare(main, supp):
    names = {}
    sections = {}
    for block, tag in [(main, ""), (supp, "S")]:
        for idx, match in enumerate(FIG.finditer(block), 1):
            names[match[3]] = f"Figure {tag}{idx}"
        for idx, match in enumerate(TBL.finditer(block), 1):
            names[match[2]] = f"Table {tag}{idx}"
        for idx, match in enumerate(EQ.finditer(block), 1):
            names[match[1]] = f"Equation {tag}{idx}"
        for match in SECTIONS.finditer(block):
            before = block[:match.start()] + match[0]
            last = re.findall(r"^### (S\d+)\b", before, re.M)
            sections[match[2]] = (last[-1] if last and not match[0].startswith("## ")
                                  else match[1].split()[0])
    files = [m[2] for m in FIG.finditer(main + "\n" + supp)]
    assert len(files) == len(re.findall(r"^!\[", main + "\n" + supp, re.M))
    raster(files + sorted(set(ICON.findall(main + supp))))
    def icon(m):
        return "![](" + Path(m[1]).stem + ".png){width=3.5mm}"
    main, supp = ICON.sub(icon, main), ICON.sub(icon, supp)
    captions = []
    supplement_dir = OUT / "04-supplementary-figures"
    supplement_dir.mkdir(exist_ok=True)

    def plate(m):
        number = names[m[3]]
        cap = "**" + number + ".** " + m[1]
        basename = Path(m[2]).with_suffix(".png").name
        with Image.open(TMP / basename) as im:
            label = number.split()[1]
            is_supplement = label.startswith("S")
            directory = supplement_dir if is_supplement else OUT
            prefix = "S" if is_supplement else ""
            plate = directory / f"Figure_{prefix}{int(label.removeprefix('S')):02}.tif"
            im.convert("RGB").save(plate, compression="tiff_lzw", dpi=(im.width*25.4/180,)*2)
            # Keep the supplementary plates embedded in the Word supplement.
            if is_supplement:
                width = min(170, 172 * im.width / im.height)
                return f"![{m[4]}]({basename}){{width={width:.1f}mm}}\n\n" + cap
            captions.append(re.sub(r"(?<!\*)\(([A-D])\)(?!\*)",r"**(\1)**",cap))
            return ""

    # Move captions above each table. Main tables follow the article text.
    def place_tables(body, at_end=False):
        extras = []
        expected = len(TBL.findall(body))
        def place(m):
            item = m[2] + "\n\n" + m[1].strip()
            if at_end:
                extras.append(item)
                return ""
            return item
        body = re.sub(r"^((?:\|[^\n]+\n)+)\n(: [^\n]+\{#tbl-[\w-]+\})$", place, body, flags=re.M)
        if at_end:
            assert len(extras) == expected, (len(extras), expected)
            body += "\n\n# Tables\n\n" + "\n\n".join(extras)
        return body

    def format_part(body):
        body = re.sub(r"\]\(((?:results|inputs)/[^)]+)\)", lambda m: "](" + REPO + m[1] + ")", body)
        body = re.sub(r"\[([^\]]+)\]\(#(sec-[\w-]+)\)",
                      lambda m: m[1] if sections[m[2]] in "ABCDE" or m[1] == "Section " + sections[m[2]]
                      else m[1] + ", Section " + sections[m[2]], body)
        body = SECTIONS.sub(lambda m: m[0].split(" {#")[0], body)
        body = EQ.sub(lambda m: r"\qquad (" + names[m[1]].split()[1] + ")\n$$", body)
        body = TBL.sub(lambda m: "**" + names[m[2]] + ".** " + m[1], body)
        body = re.sub(r"@(tbl|fig|eq)-[\w-]+",lambda m:names[m[0][1:]],body)
        body = body.replace("§§", "Sections ").replace("§", "Section ")
        body = body.replace("✓", "All")
        body = body.replace("A tick allows all levels", "‘All’ allows all levels")
        body = re.sub(r"\n{3,}", "\n\n", body)
        assert not re.search(r"\{#(?:fig|tbl|eq|sec)-|@(fig|tbl|eq)-",body)
        return body

    main = place_tables(FIG.sub(plate, main), True) + "\n# Figure captions\n\n" + "\n\n".join(captions)
    supp = place_tables(FIG.sub(plate, supp))
    return format_part(main), format_part(supp)


def tag(name, **attrs):
    n = OxmlElement("w:" + name)
    for k, v in attrs.items():
        n.set(qn("w:" + k), str(v))
    return n


def style_tables(doc, supplement):
    # Keep column layouts tied to the table even when sections move.
    layouts = {
        "tbl-catalogue-summary": [21, 43, 36],
        "tbl-pathway-inputs": [21, 10, 18, 17, 10, 24],
        "tbl-design-guide": [21, 20, 25, 34],
        "tbl-catalogue-basis": [25, 35, 40],
        "tbl-simulation-matrix": [21, 31, 16, 32],
        "tbl-geometric-archetypes": [10, 16, 13, 9, 10, 11, 11, 10, 10],
        "tbl-user-demand": [28, 10, 13, 13, 13, 23],
        "tbl-service-presets": [29, 21, 30, 20],
        "tbl-v5-v7-parameters": [30, 35, 35],
        "tbl-performance-indicators": [32, 35, 33],
        "tbl-paired-effects": [28, 10, 13, 14, 18, 17],
        "tbl-pe-accounting": [28, 38, 34],
        "tbl-use-mapping": [34, 27, 39],
        "tbl-type-weights": [18, 12, 12, 16, 19, 23],
        "tbl-stock-transitions": [18, 44, 13, 25],
        "tbl-stock-scenarios": [24, 38, 38],
        "tbl-sensitivity-flows": [19, 15, 15, 15, 18, 18],
        "tbl-reference-main": [55, 22, 23],
        "tbl-sensitivity-energy": [16, 11, 12, 11, 11, 13, 12, 14],
        "tbl-annual-classes": [42, 28, 30],
        "tbl-lengths": [15, 11, 14, 14, 16, 14, 16],
        "tbl-classification-order": [20, 20, 19, 21, 20],
        "tbl-yield-test": [18, 20, 19, 18, 25],
        "tbl-stock-pv-targets": [22, 14, 17, 15, 16, 16],
        "tbl-height-limits": [22, 18, 22, 19, 19],
        "tbl-flex-heat-cool": [18, 18, 16, 16, 16, 16],
        "tbl-package-fits": [23, 16, 45, 16],
        "tbl-wind-grid": [13, 14, 15, 15, 14, 15, 14],
        "tbl-pv-uptake-design": [16, 28, 28, 28],
        "tbl-matrix-changes": [41, 12, 15, 16, 16],
        "tbl-pv-variants": [18, 16, 21, 22, 23],
        "tbl-detached": [57, 20, 23],
        "tbl-nw-loads": [20, 15, 15, 16, 16, 18],
        "tbl-stock-scope": [30, 10, 15, 22, 23],
        "tbl-national-energy-references": [18, 17, 17, 14, 18, 16],
        "tbl-matrix-benchmarks": [22, 19, 19, 20, 20],
        "tbl-pathway-deltas": [24, 17, 17, 20, 22],
        "tbl-site-audit": [16, 13, 14, 15, 12, 13, 17],
        "tbl-roof-additions": [16, 13, 14, 19, 19, 19],
        "tbl-site-2026": [13, 14, 14, 14, 14, 16, 15],
    }
    identifiers = [key for _, key in TBL.findall(parts()[int(supplement)])]
    widths = {i: layouts[key] for i, key in enumerate(identifiers, 1)}
    assert len(doc.tables) == len(widths), len(doc.tables)
    for j,t in enumerate(doc.tables,1):
        frac=widths[j]
        if len(t.columns)!=len(frac):
            raise ValueError((j,len(t.columns),len(frac)))
        t.autofit=False
        for col, w in zip(t.columns, frac):
            col.width=Mm(169*w/100)
        tbl=t._tbl.tblPr
        mar=tag("tblCellMar")
        for a,val in (("top",44),("left",60),("bottom",44),("right",60)):
            mar.append(tag(a, type="dxa",w=val))
        tbl.insert_element_before(mar,"w:tblLook")
        borders=tag("tblBorders")
        for a in ("top","bottom","insideH"):
            borders.append(tag(a,val="single",sz=4,color="B9CAD3"))
        tbl.insert_element_before(borders,"w:tblLayout","w:tblCellMar","w:tblLook")
        for k,r in enumerate(t.rows):
            pr=r._tr.get_or_add_trPr()
            pr.insert_element_before(tag("cantSplit"),"w:trHeight","w:tblHeader")
            if k==0 and pr.find(qn("w:tblHeader")) is None:
                pr.append(tag("tblHeader"))
            for idx,c in enumerate(r.cells):
                c.width=Mm(169*frac[idx]/100)
                if k==0 or k%2==0:
                    c._tc.get_or_add_tcPr().append(tag("shd",fill="DCE9EE" if k==0 else "F3F6F8"))
                for p in c.paragraphs:
                    pf=p.paragraph_format
                    pf.space_before=pf.space_after=Pt(0)
                    # Keep short tables intact. Longer tables repeat the header
                    # and can break between complete rows.
                    pf.keep_with_next=k==0 or (len(t.rows)<=9 and k<len(t.rows)-1)
                    pf.line_spacing=1
                    for run in p.runs:
                        run.font.name="Times New Roman"
                        run.font.size=Pt(9 if len(t.columns)>=6 else 10)
                        run.bold=k==0
        nxt=t._tbl.getprevious()
        if nxt is not None and nxt.tag==qn("w:p"):
            from docx.text.paragraph import Paragraph
            p=Paragraph(nxt,doc)
            assert p.text.startswith("Table "), p.text[:75]
            p.paragraph_format.keep_together=True
            p.paragraph_format.keep_with_next=True
            if identifiers[j-1] in {"tbl-flex-heat-cool", "tbl-pv-variants", "tbl-site-audit"}:
                p.paragraph_format.page_break_before=True
            p.paragraph_format.space_before=Pt(7)
            p.paragraph_format.space_after=Pt(5)


def word_indices(doc):
    """Keep indices on one baseline to the right of their base in Word.

    Retain native editable display equations. Use native Word character
    formatting for the simple inline symbols, which otherwise disappear in
    some DOCX previews. Reject unsupported inline structures rather than
    silently discarding part of an equation.
    """
    from docx.text.run import Run

    def math_text(node):
        return "".join(node.itertext())

    def text_run(text, italic=False, shift=None):
        run = Run(OxmlElement("w:r"), doc)
        run.font.name = "Times New Roman"
        run.italic = italic
        if shift == "sub":
            run.font.subscript = True
        elif shift == "sup":
            run.font.superscript = True
        run.text = text
        return run._r

    def inline(node):
        for child in node:
            if child.tag == qn("m:r"):
                val = math_text(child)
                upright = child.find("m:rPr/m:sty", child.nsmap)
                # Preserve spacing around relations and binary operators in text.
                if val in {"=", "≥", "<", "+", "×"} or (
                        val == "−" and child.getprevious() is not None
                        and math_text(child.getprevious()) != "="):
                    val = "\u2009" + val + "\u2009"
                yield text_run(val, val.isalpha() and upright is None)
            elif child.tag == qn("m:acc"):
                if child.find("m:accPr/m:chr", child.nsmap).get(qn("m:val")) != "‾":
                    raise ValueError("Check new accent before Word export")
                yield text_run(math_text(child) + "\u0305", True)
            elif child.tag in (qn("m:sSub"), qn("m:sSup")):
                shift = "sub" if child.tag == qn("m:sSub") else "sup"
                yield from inline(child.find(qn("m:e")))
                part = child.find(qn("m:" + shift))
                if any(c.tag != qn("m:r") for c in part):
                    raise ValueError("Complex inline index requires an equation")
                value = math_text(part)
                # Readers that ignore w:vertAlign would turn 10^9 into 109.
                # Keep signed integer powers legible in plain text as well.
                if shift == "sup" and re.fullmatch(r"[−+]?\d+", value):
                    yield text_run(value.translate(str.maketrans("0123456789−+", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺")))
                    continue
                yield text_run(value, len(value) == 1 and value.isalpha() and
                               part.find(".//m:sty", part.nsmap) is None, shift)
            else:
                raise ValueError(f"Unhandled inline math element {child.tag}")

    body = doc.element.body
    for expr in body.xpath(".//w:p/m:oMath"):
        runs = list(inline(expr))
        for run in runs:
            expr.addprevious(run)
        expr.getparent().remove(expr)

    for loc in body.xpath(".//m:naryPr/m:limLoc"):
        loc.set(qn("m:val"), "subSup")
    for sub in body.xpath(".//m:sSub/m:sub"):
        if len(sub) < 2:
            continue
        if any(c.tag != qn("m:r") for c in sub):
            raise ValueError("Check non-text display index")
        value = math_text(sub)
        sub.clear()
        run = OxmlElement("m:r")
        prop = OxmlElement("m:rPr")
        sty = OxmlElement("m:sty")
        sty.set(qn("m:val"), "p")
        prop.append(sty)
        run.append(prop)
        text = OxmlElement("m:t")
        text.text = value
        run.append(text)
        sub.append(run)
    assert not body.xpath(".//m:sSub/m:sub[count(m:r)>1]")
    assert not body.xpath('.//m:limLoc[@m:val="undOvr"]')


def style(path, supplement, figure_count):
    doc=Document(path)
    sec=doc.sections[0]
    sec.page_width,sec.page_height=Mm(210),Mm(297)
    sec.left_margin=sec.right_margin=Mm(20)
    sec.top_margin,sec.bottom_margin=Mm(20),Mm(21)
    sec.footer_distance=Mm(10)
    if not supplement:
        sec._sectPr.insert_element_before(tag("lnNumType",countBy=1,start=1,restart="continuous",distance=265),
                                         "w:pgNumType","w:cols","w:docGrid")
    foot=sec.footer.paragraphs[0]
    foot.alignment=WD_ALIGN_PARAGRAPH.CENTER
    foot._p.append(tag("fldSimple",instr="PAGE"))
    for st in doc.styles:
        if st.type not in (1,2):
            continue
        st.font.name="Times New Roman"
        st.font.color.rgb=RGBColor.from_string("000000")
        if st.type==1:
            st.font.size=Pt(11 if supplement else 12)
            pf=st.paragraph_format
            pf.space_after=Pt(6)
            pf.space_before=Pt(0)
            pf.line_spacing=1
            if st.name.startswith("Heading") or st.name=="Title":
                st.font.bold=True
                st.font.size=Pt({"Heading 1":15,"Heading 2":13,"Heading 3":12,"Title":18}.get(st.name,12))
                pf.space_before=Pt(9)
                pf.keep_with_next=True
                pf.keep_together=True
        if st.name in ("Verbatim Char","Source Code"):
            st.font.name="Consolas"
            st.font.size=Pt(9)
        if st.name=="Hyperlink":
            st.font.color.rgb=RGBColor.from_string("1C526D")
    doc.paragraphs[0].style=doc.styles["Title"]
    is_refs=False
    for p in doc.paragraphs:
        pf=p.paragraph_format
        pf.widow_control=True
        pf.line_spacing=1
        if p.text=="References":
            is_refs=True
        if p.text in ("Figure captions","Tables"):
            is_refs=False
        if is_refs and p.text!="References":
            pf.space_after=Pt(3)
            pf.left_indent=Mm(5)
            pf.first_line_indent=Mm(-5)
            pf.keep_together=True
            # Include DOI and URL runs nested inside Word hyperlinks.
            from docx.text.run import Run
            for run in p._p.xpath(".//w:r"):
                Run(run, p).font.size=Pt(10.5)
        if p.text in ("References", "Tables", "Figure captions"):
            pf.page_break_before=True
        if supplement and p.text.startswith(("S20 User electricity", "S21 PV allocation", "S25 National comparison")):
            pf.page_break_before=True
        if p._p.xpath(".//w:drawing"):
            pf.keep_with_next=True
            pf.space_after=Pt(0)
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        if re.match(r"^(Figure|Table) S?\d+\. ",p.text):
            pf.keep_together=True
            pf.keep_with_next=p.text.startswith("Table ")
            pf.space_after=Pt(7)
            if not supplement and p.text.startswith("Table 3."):
                pf.page_break_before=True
            for run in p.runs:
                run.font.size=Pt(10 if supplement else 10.5)
        if p._p.xpath(".//m:oMathPara"):
            pf.keep_together=True
            pf.keep_with_next=True
            before=p._p.getprevious()
            if before is not None and before.tag==qn("w:p"):
                from docx.text.paragraph import Paragraph
                Paragraph(before,doc).paragraph_format.keep_with_next=True
    if not supplement:
        # Count narrative paragraphs and citations only, from Introduction through Conclusions.
        active=False
        count=0
        for p in doc.paragraphs:
            if p.text=="1 Introduction":
                active=True
            if p.text=="Data availability statement":
                break
            if active and not p.style.name.startswith("Heading"):
                count+=len("".join(p._p.xpath(".//w:t/text()")).split())
        info=next(p for p in doc.paragraphs if p.text=="Original Research")
        info.text=f"Original Research     {count:,} words     {figure_count} figures     {len(doc.tables)} tables     British English"
        print("Main text words:",count)
    style_tables(doc,supplement)
    word_indices(doc)
    # Word's paper data, including all equations, stay editable.
    source = parts()[int(supplement)]
    expected = len(re.findall(r"^\$\$[ \t]*$.*?^\$\$", source, re.M | re.S))
    actual = len(doc.element.body.xpath(".//m:oMathPara"))
    assert actual == expected and expected > 0, (path.name, actual, expected)
    if supplement:
        assert len(doc.inline_shapes) == figure_count + len(ICON.findall(parts()[1]))
    doc.core_properties.author="Simon Schneider, Raphael Drexel, Thomas Zelger" if not supplement else ""
    doc.core_properties.title=doc.paragraphs[0].text
    doc.core_properties.comments=""
    doc.save(path)


def shared_references(documents):
    """Disambiguate author–year citations once, then keep each paper's own sources."""
    placeholder = "::: {#refs}\n:::"
    pieces = []
    for i, body in enumerate(documents):
        if body.count(placeholder) != 1:
            raise ValueError("Expected one References section per document")
        body = body.replace(placeholder, "::: {#local-references}\n:::")
        pieces.append(f"::::: {{#part-{i}}}\n\n{body}\n\n:::::")
    markdown = "\n\n".join([*pieces, placeholder]) + "\n"
    result = subprocess.run(
        [PANDOC, "-f", "markdown-implicit_figures", "-t", "json", "--citeproc",
         "--csl", ROOT/"inputs/frontiers.csl", "--bibliography", ROOT/"../../references.bib",
         "--metadata", "lang=en-GB", "--fail-if-warnings"],
        input=markdown.encode("utf-8"), stdout=subprocess.PIPE, cwd=TMP, check=True)
    parsed = json.loads(result.stdout)
    first, second, bibliography = parsed["blocks"]
    attrs, entries = bibliography["c"]
    assert attrs[0] == "refs"

    def citation_ids(node):
        if isinstance(node, dict):
            if node.get("t") == "Cite":
                for citation in node["c"][0]:
                    yield "ref-" + citation["citationId"]
            else:
                for value in node.values():
                    yield from citation_ids(value)
        elif isinstance(node, list):
            for value in node:
                yield from citation_ids(value)

    for i, part in enumerate((first, second)):
        wrapper, blocks = part["c"]
        assert wrapper[0] == f"part-{i}"
        used = set(citation_ids(blocks))
        keep = [entry for entry in entries if entry["c"][0][0] in used]
        if not used or {entry["c"][0][0] for entry in keep} != used:
            raise ValueError(f"Incomplete bibliography for part {i}")
        local, = [b for b in blocks if b["t"] == "Div" and b["c"][0][0] == "local-references"]
        local["c"] = [attrs, keep]
        yield dict(parsed, blocks=blocks)


def build():
    TMP.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    sources = parts()
    documents = prepare(*sources)
    for idx,parsed in enumerate(shared_references(documents)):
        name=["Manuscript","Supplement"][idx]
        text=TMP/(name+".md")
        text.write_text(documents[idx],encoding="utf-8")
        path=OUT/(name+".docx")
        subprocess.run([PANDOC, "-f", "json", "-t", "docx", "-o", path],
                       input=json.dumps(parsed).encode("utf-8"),cwd=TMP,check=True)
        style(path, idx, len(FIG.findall(sources[idx])))
        print(path.name,path.stat().st_size)


def manuscript_references(html):
    """Keep the paper's own bibliography visible in the Quarto book."""
    # Book rendering hides chapter bibliographies and redirects citations to
    # the book-wide references page. The paper has its own References section.
    refs = set(re.findall(r'\bid="(ref-[^"]+)"', html))
    cited = set(re.findall(r'href="(?:\.\./\.\./references\.html)?#(ref-[^"]+)"', html))
    if not cited or cited - refs:
        raise ValueError(f"Check manuscript references: {sorted(cited - refs)}")
    html, count = re.subn(
        r'<div\b[^>]*\bid="refs"[^>]*>',
        lambda m: re.sub(r'\s+style="display:\s*none;?"', '', m[0]),
        html,
    )
    if count != 1:
        raise ValueError(f"Expected one manuscript bibliography, found {count}")
    return html.replace('href="../../references.html#ref-', 'href="#ref-')


def pages():
    """Prepare the paper's references and figures after the public Quarto render."""
    page = ROOT.parents[1] / "_publication/publications/ped-building-stock/manuscript.html"
    html = manuscript_references(page.read_text(encoding="utf-8"))
    figures = {m[2] for block in parts() for m in FIG.finditer(block)}
    figures.update(ICON.findall(''.join(parts())))
    # Keep decorative table symbols out of the enlarged figure gallery.
    html = re.sub(r'<a class="lightbox"[^>]*>(<img [^>]*pathway-symbol[^>]*>)</a>', r'\1', html)
    paths = set()

    def version(m):
        attribute, src = m.groups()
        data = (page.parent / src).read_bytes()
        if data != (ROOT / src).read_bytes():
            raise ValueError(f"Stale figure in public render: {src}")
        if attribute == "src":
            paths.add(src)
        key = hashlib.sha256(data).hexdigest()[:12]
        return f'{attribute}="{src}?v={key}"'

    html = re.sub(r'(src|href)="(results/figures/[-\w]+\.(?:png|svg))(?:\?v=[0-9a-f]+)?"',
                  version, html)
    if figures != paths:
        raise ValueError(f"Check public figure paths: {figures ^ paths}")
    # On a narrow viewport GLightbox overlays the full caption on the plot.
    # Keep it in the document and accessible to screen readers while zoomed.
    # Leave room for the annotation toolbar beside the close control.
    style = """<style id="ped-figure-zoom">
body.glightbox-mobile .glightbox-container .gslide-description {
  clip-path: inset(50%);
  width: 1px !important;
  height: 1px !important;
  padding: 0;
  overflow: hidden !important;
  pointer-events: none;
}
body.glightbox-open .glightbox-container .gclose { right: 46px; }
</style>"""
    html = re.sub(r'<style id="ped-figure-zoom">.*?</style>\n?', "", html, flags=re.S)
    assert html.count("</head>") == 1
    html = html.replace("</head>", style + "\n</head>")
    page.write_text(html, encoding="utf-8", newline="\n")
    print(f"Versioned {len(paths)} inline images including pathway symbols")


def review():
    """Package the standalone Quarto review with links to the archived source data."""
    source = ROOT / "_preview/manuscript.html"
    html = source.read_text(encoding="utf-8")
    if len(re.findall(r'<img\b[^>]*\bsrc="data:image/', html)) != sum(len(FIG.findall(s)) + len(ICON.findall(s)) for s in parts()):
        raise ValueError("Check embedded figures in the standalone HTML render")
    html = re.sub(r'href="(?:\./)?((?:results|inputs)/[^"]+)"',
                  lambda m: f'href="{REPO}{m[1]}"', html)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "Review.html").write_text(html, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    if sys.argv[1:] == ["--review"]:
        review()
    elif sys.argv[1:] == ["--pages"]:
        pages()
    else:
        build()

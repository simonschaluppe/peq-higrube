"""Refresh the public submission directory from the two Word exports.

The PDFs are reading copies. Upload the Word documents and individual TIFFs.
"""
import json
import os
import re
import shutil
import subprocess

from docx import Document

import submission as export


def proof(folder, name, article):
    """Render the exported document with Pandoc and Typst for the reading copy."""
    target = folder / (name + ".pdf")
    doc = Document(target.with_suffix(".docx"))
    title = doc.paragraphs[0].text
    text = subprocess.check_output(
        [export.PANDOC, name + ".docx", "-t", "typst", "--wrap=none",
         "--extract-media=" + name + "-media"], cwd=folder).decode("utf8").replace("\r", "")
    text = re.sub(r"^<[^>]+>\n?", "", text, flags=re.M)
    text = re.sub(r"^Original Research (.+?) words 10 figures 3 tables British English",
                  r"Original Research #h(5mm) \1 words #h(5mm) 10 figures #h(5mm) 3 tables #h(5mm) British English",
                  text, flags=re.M)
    # Pandoc exports empty superscripts on sums and spells out multi-letter indices.
    text = re.sub(r"sum_([tic])\^\(\)", r"sum_\1", text).replace("macron(", "overline(")
    for part in ("export", "import", "el", "PE"):
        text = text.replace("\\,"+" ".join(part)+")", '\\,"'+part+'")')
        text = text.replace("("+" ".join(part)+"\\,", '("'+part+'"\\,')
    text = text.replace("#figure(\n  align(center)[#table(", "#block(breakable:false)[#table(")
    text = text.replace("  )]\n  , kind: table\n  )", "  )]")
    text = re.sub(r"(?m)^(#strong\[Table [^\\\n]*?\.\].*)$", r"#block(sticky:true)[\1]", text)
    text = re.sub(r"(?m)^(#strong\[Figure [^\\\n]*?\.\].*)$", r"#block(breakable:false)[\1]", text)
    # Keep a reference and its link on one page, even with a long report title.
    before, tail = text.split("= References\n")
    entries, tables, after = tail.partition("= Tables\n")
    refs = [item.strip() for item in entries.split("\n\n") if item.strip()]
    if len(refs) != sum(p.style.name == "Bibliography" for p in doc.paragraphs):
        raise ValueError(f"Check references in {name}")
    text = before + ("#pagebreak(weak:true)\n= References\n#set text(size:10pt)\n"
                     "#set par(hanging-indent:4mm,leading:0.43em)\n")
    text += "".join("#block(breakable:false,spacing:3pt)[" + item + "]\n" for item in refs)
    text += tables + after
    if name == "Manuscript":
        text = text.replace("= 5 Conclusions\n", "#pagebreak(weak:true)\n= 5 Conclusions\n")
        text = text.replace("= Data availability statement\n", "#pagebreak(weak:true)\n= Data availability statement\n")
        text = text.replace("= Tables\n", "#pagebreak(weak:true)\n#set par(hanging-indent:0pt,leading:0.52em)\n"
                            "= Tables\n#set text(size:10pt)\n#set par(leading:0.4em)\n")
        text = text.replace("#block(sticky:true)[#strong[Table 3.", "#pagebreak(weak:true)\n#block(sticky:true)[#strong[Table 3.")
        text = text.replace("= Figure captions\n", "#pagebreak(weak:true)\n= Figure captions\n#set text(size:10.5pt)\n")
    else:
        text = re.sub(r"(?m)^#box\(image\(([^\n]*)\)\)$", r"#block(sticky:true)[#align(center)[#image(\1)]]", text)
        text = text.replace("#block(breakable:false)[#table(", "#block(breakable:false)[#set text(size:8.45pt)\n"
                            "#set par(leading:0.34em)\n#table(")
        text = re.sub(r"(?m)^= ([A-E] .*)$", r"#pagebreak(weak:true)\n= \1", text)
    if text.count("#table(") != len(doc.tables) or "kind: table" in text:
        raise ValueError(f"Check the table markup in {name}")
    template = (export.ROOT / "inputs/proof.typ").read_text(encoding="utf-8")
    heading = article if name == "Manuscript" else "Supplement — " + article
    template = template.replace("DOCUMENT_TITLE", json.dumps(heading, ensure_ascii=False))
    template = template.replace("PAGE_TITLE", json.dumps(title, ensure_ascii=False))
    target.with_suffix(".typ").write_text(template + text, encoding="utf-8")
    subprocess.run([os.environ.get("PED_TYPST", "typst"), "compile", name + ".typ", name + ".pdf"],
                   cwd=folder, check=True)
    return target


def portal(folder):
    """Only public article text belongs in this copy of the portal fields."""
    doc = Document(folder / "Manuscript.docx")
    paragraphs = ["".join(p._p.xpath(".//w:t/text()")) for p in doc.paragraphs]
    readme = (export.ROOT / "README.md").read_text(encoding="utf8")
    scope = readme.split("### Scope statement for the submission portal\n\n")[1].split("\n\n###")[0]
    scope = "\n".join(line.lstrip("> ") for line in scope.splitlines())
    fields = ["# Frontiers submission fields", "## Title", paragraphs[0], "## Running title",
              "Building Stocks and Energy Targets", "## Scope statement", scope, "## Abstract",
              *paragraphs[paragraphs.index("Abstract")+1:paragraphs.index("1 Introduction")-1],
              "## Keywords", paragraphs[paragraphs.index("1 Introduction")-1].removeprefix("Keywords: ")]
    for heading in ("Author contributions", "Funding", "Conflict of interest", "Acknowledgements"):
        i = paragraphs.index(heading)
        fields += ["## " + heading, paragraphs[i+1]]
        if heading == "Acknowledgements":
            fields.append(paragraphs[i+2])
    data = export.parts()[0].split("# Data availability statement\n")[1].split("# Author contributions")[0]
    fields += ["## Data availability statement", re.sub(r"\[Section S8\]\(#[^)]+\)", "Section S8", data.strip())]
    for key, label in [("schneider2026catalogue", "Dataset"), ("schneider2026pedpreprint", "Preprint")]:
        marker, = doc.element.body.xpath(f'.//w:bookmarkStart[@w:name="ref-{key}"]')
        fields += ["## " + label + " reference", "".join(marker.getnext().xpath(".//w:t/text()"))]
    for i, match in enumerate(export.FIG.finditer(export.parts()[0]), 1):
        caption, = [v for v in paragraphs if v.startswith(f"Figure {i}. ")]
        fields += [f"## Figure {i}", caption.split(". ", 1)[1], "**Alternative text**", match[4]]
    target = folder / "Submission-Fields.md"
    target.write_text("\n\n".join(fields) + "\n", encoding="utf8")
    return target


def refresh(folder):
    """Prepare and validate all files before copying any into submission."""
    article = Document(folder / "Manuscript.docx").paragraphs[0].text
    figures = [folder / f"Figure_{i:02}.tif" for i in range(1, 11)]
    extra = [folder / "04-supplementary-figures" / f"Figure_S{i:02}.tif" for i in range(1, 15)]
    proofs = [proof(folder, name, article) for name in ("Manuscript", "Supplement")]
    files = {"01-manuscript": [folder / "Manuscript.docx"], "02-supplement": [folder / "Supplement.docx"],
             "03-figures": figures, "04-supplementary-figures": extra, "05-proofs": proofs, "06-portal": [portal(folder)]}
    if not all(src.is_file() and src.stat().st_size for group in files.values() for src in group):
        raise ValueError("Incomplete submission export")
    for group, paths in files.items():
        dest = export.ROOT / "submission" / group
        dest.mkdir(exist_ok=True)
        for src in paths:
            if not (dest / src.name).exists() or src.read_bytes() != (dest / src.name).read_bytes():
                shutil.copyfile(src, dest / src.name)


if __name__ == "__main__":
    export.build()
    refresh(export.OUT)

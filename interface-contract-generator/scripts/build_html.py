#!/usr/bin/env python3
"""
Build cover.html + content.html from a source markdown contract, applying a
brand config (colors/fonts/footer). Used as the first step of the PDF pipeline
(see render_pdf.py for the second step).

Usage:
    python3 build_html.py --md contrat.md --brand synelia.json \
        --fonts-dir fonts/ --outdir build/

Source markdown conventions this script expects (see
references/markdown-authoring-guide.md for the full rationale):
  - Optional YAML-lite frontmatter at the top, delimited by --- lines:
        title: ...
        subtitle: ...
        doc_type: Document technique — Contrat d'interface
        version: "1.0"
        date: 17 août 2026
        format: JSON / REST
        auth: Bearer JWT
        classification: Interne
    Only simple "key: value" lines are supported — no nesting, no lists.
  - A manual "## Table des matières" section is IGNORED by this script (a
    table of contents is generated automatically from the real ## headings,
    numbered in document order) — delete it from the source or leave it, it
    will not be rendered as a section.
  - "## <title>" headings are auto-numbered UNLESS the title starts with
    "Annexe" (case-insensitive) — never write the number yourself in the
    heading text. This avoids the numbering-desync bugs that come from
    keeping a manual TOC and manual heading numbers in sync by hand.
  - "### <title>" and "#### <title>" are sub-section headings.
  - Fenced code blocks (```lang ... ```) render on a dark brand-primary-dark
    background with light syntax coloring for JSON/XML/bash-ish content.
  - GFM tables render with a brand-primary header row and zebra striping.
  - A blockquote (lines starting with "> ") becomes a callout. If its first
    line contains one of: Exception, À confirmer, Attention, Warning — it
    renders in the warning (orange) style; otherwise the info (blue) style.
  - Bullet lists ("- ") must be preceded by a BLANK line, or python-markdown
    (and this parser) will fold them into the preceding paragraph as plain
    text instead of a real list. This is the single most common formatting
    bug encountered authoring these documents — double-check it.
"""
import argparse
import base64
import json
import pathlib
import re
import sys

import markdown


def parse_frontmatter(text):
    """Very small YAML-lite parser: only flat key: value pairs."""
    meta = {}
    lines = text.split("\n")
    if lines[0].strip() != "---":
        return meta, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return meta, text
    for l in lines[1:end]:
        if ":" not in l:
            continue
        k, v = l.split(":", 1)
        meta[k.strip()] = v.strip().strip('"')
    rest = "\n".join(lines[end + 1:])
    return meta, rest


def strip_toc_section(md_text):
    """Remove a manual '## Table des matières' section (heading + its list)
    if present — the script generates its own numbered TOC instead."""
    lines = md_text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        if lines[i].strip().lower() == "## table des matières":
            i += 1
            # skip until the next "## " heading or end of file
            while i < len(lines) and not lines[i].startswith("## "):
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def auto_number_headings(md_text, enabled=True):
    """Prefix every '## Title' with an incrementing number, unless the title
    already starts with 'Annexe' or numbering is disabled in the brand config.
    Returns (numbered_text, toc_entries)."""
    lines = md_text.split("\n")
    out = []
    toc = []
    n = 0
    for l in lines:
        if l.startswith("## "):
            title = l[3:].strip()
            if not enabled or title.lower().startswith("annexe"):
                out.append(l)
                toc.append(title)
            else:
                n += 1
                numbered = f"{n}. {title}"
                out.append("## " + numbered)
                toc.append(numbered)
        else:
            out.append(l)
    return "\n".join(out), toc


def logo_data_uri(brand, brand_path):
    """Inline the brand logo (PNG/JPEG/SVG) as a base64 data URI.

    Resolution order: path as given (relative to CWD or absolute), then
    relative to the brand JSON's own directory. Returns "" if absent so the
    wordmark is used as a graceful fallback.
    """
    logo = brand.get("logo", {})
    rel = logo.get("path")
    if not rel:
        return ""
    p = pathlib.Path(rel)
    if not p.exists():
        p = pathlib.Path(brand_path).resolve().parent / rel
    mime = {
        ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".svg": "image/svg+xml",
    }.get(p.suffix.lower())
    if not mime or not p.exists():
        print(f"WARNING: logo not found or unsupported format: {rel} — using wordmark.", file=sys.stderr)
        return ""
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def font_b64(fonts_dir, filename):
    with open(pathlib.Path(fonts_dir) / filename, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def build_font_faces(brand, fonts_dir):
    # Filenames follow the @fontsource convention:
    #   <slug>-latin-<weight>-normal.woff2
    faces = []
    for role, spec in brand["fonts"].items():
        slug = spec["family"].lower().replace(" ", "-")
        for w in spec["weights"]:
            fname = f"{slug}-latin-{w}-normal.woff2"
            try:
                b64 = font_b64(fonts_dir, fname)
            except FileNotFoundError:
                print(f"WARNING: font file not found: {fname} — skipping. "
                      f"Run fetch_fonts.sh if this brand config needs it.", file=sys.stderr)
                continue
            faces.append(f"""
@font-face {{
  font-family: '{spec["family"]}';
  font-weight: {w};
  src: url(data:font/woff2;base64,{b64}) format('woff2');
}}""")
    return "\n".join(faces)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True)
    ap.add_argument("--brand", required=True)
    ap.add_argument("--fonts-dir", required=True)
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args()

    outdir = pathlib.Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    brand = json.loads(pathlib.Path(args.brand).read_text(encoding="utf-8"))
    C = brand["colors"]
    F = brand["fonts"]

    # Optional tokens with backwards-compatible defaults for older brand files
    defaults = {
        "border": C.get("textMuted", "9A90A8"),
        "info": "00AEEF", "infoBg": "E8F7FD",
        "success": "00C48C", "successBg": "E6FAF4",
        "error": "E63946", "errorBg": "FDECEA",
        "coverSub": "e4dcf1", "coverLabel": "c9b8e0",
        "codeStringColor": C.get("codeStringColor", "8fe3c0"),
        "codeTagColor": C.get("codeTagColor", "f2a6c6"),
        "codeNumberColor": C.get("codeNumberColor", "9fc1f5"),
        "codePunctColor": C.get("codePunctColor", "cabfe0"),
        "codeTextColor": C.get("codeTextColor", "e9e3f5"),
    }
    for key, val in defaults.items():
        C.setdefault(key, val)

    logo_uri = logo_data_uri(brand, args.brand)
    cover = brand.get("cover", {})
    cover_style = cover.get("style", "full")

    raw = pathlib.Path(args.md).read_text(encoding="utf-8")
    meta, body = parse_frontmatter(raw)

    # Drop a leading "# Title" line if present (cover page carries the title)
    body_lines = body.split("\n")
    if body_lines and body_lines[0].startswith("# "):
        body_lines = body_lines[1:]
    body = "\n".join(body_lines)

    body = strip_toc_section(body)
    body, toc_entries = auto_number_headings(body, enabled=brand.get("numberSections", True))

    extensions = ["tables", "fenced_code", "codehilite", "attr_list", "sane_lists"]
    extension_configs = {"codehilite": {"guess_lang": False, "css_class": "codehilite"}}
    html_body = markdown.markdown(body, extensions=extensions, extension_configs=extension_configs)

    # Build a numbered, linked TOC block manually (matches auto_number_headings order)
    def slugify(text):
        return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", text.lower()).strip())

    toc_html_items = "\n".join(
        f'<li><a href="#{slugify(t)}">{t}</a></li>' for t in toc_entries
    )
    toc_html = f'<div class="toc"><ul>{toc_html_items}</ul></div>'

    font_faces = build_font_faces(brand, args.fonts_dir)
    (outdir / "fonts.css").write_text(font_faces, encoding="utf-8")

    def hex_color(value):
        """Accept both 'RRGGBB' and '#RRGGBB' / CSS color tokens."""
        return value if value.startswith("#") or value.startswith("rgb") else f"#{value}"

    css_vars = f"""
:root {{
  --color-primary: {hex_color(C['primary'])};
  --color-primary-dark: {hex_color(C['primaryDark'])};
  --color-primary-mid: {hex_color(C.get('primaryMid', C['primaryDark']))};
  --color-accent: {hex_color(C['accent'])};
  --color-bg-alt: {hex_color(C['bgAlt'])};
  --color-border: {hex_color(C['border'])};
  --color-text: {hex_color(C['text'])};
  --color-text-muted: {hex_color(C['textMuted'])};
  --color-text-sub: {hex_color(C['textSub'])};
  --color-info: {hex_color(C['info'])};
  --color-info-bg: {hex_color(C['infoBg'])};
  --color-success: {hex_color(C['success'])};
  --color-success-bg: {hex_color(C['successBg'])};
  --color-warning: {hex_color(C['warning'])};
  --color-warning-bg: {hex_color(C['warningBg'])};
  --color-error: {hex_color(C['error'])};
  --color-error-bg: {hex_color(C['errorBg'])};
  --color-white: {hex_color(C.get('white', 'FFFFFF'))};
  --color-black: {hex_color(C.get('black', '000000'))};
  --color-logo-plate: {hex_color(C.get('logoPlate', C.get('black', '000000')))};
  --color-cover-sub: {hex_color(C['coverSub'])};
  --color-cover-label: {hex_color(C['coverLabel'])};
  --color-code-string: {hex_color(C['codeStringColor'])};
  --color-code-tag: {hex_color(C['codeTagColor'])};
  --color-code-number: {hex_color(C['codeNumberColor'])};
  --color-code-punct: {hex_color(C['codePunctColor'])};
  --color-code-text: {hex_color(C['codeTextColor'])};
  --font-display: '{F['display']['family']}', sans-serif;
  --font-body: '{F['body']['family']}', sans-serif;
  --font-mono: '{F['mono']['family']}', monospace;
}}"""

    css = font_faces + css_vars + """
* { box-sizing: border-box; }
body { font-family: var(--font-body); font-size: 10.5pt; line-height: 1.6; color: var(--color-text); margin: 0; }
.content { padding-top: 4mm; }
h2 {
  font-family: var(--font-display); font-weight: 600; font-size: 20pt; color: var(--color-primary);
  border-bottom: 2px solid var(--color-primary); padding-bottom: 8px; margin-top: 0; margin-bottom: 12pt;
  page-break-before: always; page-break-after: avoid;
}
.content > h2:first-of-type { page-break-before: avoid; }
h3 {
  font-family: var(--font-display); font-weight: 500; font-size: 13.5pt; color: #ffffff;
  margin-top: 18pt; margin-bottom: 8pt; padding: 7px 12px; background: var(--color-primary);
  page-break-after: avoid;
}
h4 { font-family: var(--font-display); font-weight: 500; font-size: 11pt; color: var(--color-text-sub); margin-top: 14px; margin-bottom: 6px; }
p { margin: 8pt 0; }
a { color: var(--color-primary); text-decoration: none; }
strong { color: var(--color-primary-dark); font-weight: 600; }
hr { border: none; border-top: 1px solid var(--color-border); margin: 22px 0; }
.content table { border-collapse: collapse; width: 100%; margin: 10px 0 16px 0; font-size: 9.3pt; page-break-inside: avoid; border: 1px solid var(--color-border); }
.content th { background: var(--color-primary); color: var(--color-white, #ffffff); text-align: left; padding: 8px 12px; font-family: var(--font-display); font-weight: 600; font-size: 9pt; }
.content td { padding: 8px 12px; border-bottom: 1px solid var(--color-border); vertical-align: top; }
.content tr:nth-child(even) td { background: var(--color-bg-alt); }
.content tr:nth-child(odd) td { background: var(--color-white, #FFFFFF); }
pre {
  background: var(--color-primary-dark); color: var(--color-code-text); padding: 12px 14px; border-radius: 4px; overflow-x: auto;
  font-size: 8.4pt; line-height: 1.45; margin: 10px 0 14px 0; page-break-inside: avoid; border-left: 4px solid var(--color-accent);
}
pre code { background: none; color: inherit; padding: 0; font-family: var(--font-mono); white-space: pre-wrap; word-break: break-word; }
code { background: var(--color-bg-alt); color: var(--color-primary-dark); padding: 1px 5px; border-radius: 3px; font-family: var(--font-mono); font-size: 9.2pt; }
.codehilite .s2, .codehilite .s1 { color: var(--color-code-string); }
.codehilite .mi, .codehilite .mf { color: var(--color-code-number); }
.codehilite .nt { color: var(--color-code-tag); }
.codehilite .p { color: var(--color-code-punct); }
ul, ol { margin: 8px 0; padding-left: 22px; }
li { margin: 3px 0; }
li::marker { color: var(--color-primary); }
.toc { background: var(--color-bg-alt); border: 1px solid var(--color-border); border-left: 4px solid var(--color-primary); border-radius: 4px; padding: 14px 20px; margin: 10px 0 20px 0; page-break-inside: avoid; }
.toc ul { list-style: none; padding-left: 8px; }
.toc a { color: var(--color-primary); font-family: var(--font-body); font-weight: 600; font-size: 10pt; }
.toc li { margin: 5px 0; }
blockquote { background: var(--color-info-bg); border-left: 4px solid var(--color-info); margin: 12px 0; padding: 8px 16px; color: var(--color-text-sub); font-size: 9.8pt; page-break-inside: avoid; }
blockquote p { margin: 4px 0; }
blockquote:has(strong:first-child) { background: var(--color-warning-bg); border-left-color: var(--color-warning); }
.footer-note { margin-top: 40px; padding-top: 10px; border-top: 1px solid var(--color-border); font-size: 8pt; color: var(--color-text-muted); text-align: center; font-family: var(--font-body); }
"""

    confidentiality = "Document confidentiel, usage interne et partenaires autorisés uniquement." if cover_style == "full" else brand["footer"]["right"]
    content_html = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8"><title>{meta.get('title', 'Document')}</title>
<style>{css}</style></head>
<body>
<div class="content">
<h2 style="page-break-before: avoid;">Table des matières</h2>
{toc_html}
{html_body}
</div>
<div class="footer-note"><p>{brand['footer']['left']} — {confidentiality}</p></div>
</body></html>"""
    (outdir / "content.html").write_text(content_html, encoding="utf-8")

    logo_w = brand.get("logo", {}).get("widthMm", 22)
    logo_h = brand.get("logo", {}).get("heightMm", 22)
    logo_img = (f'<img class="cover-logo" src="{logo_uri}" alt="{brand["brandName"]}" '
                f'style="width:{logo_w}mm;height:{logo_h}mm;">') if logo_uri else ""
    if logo_img and cover.get("logoPlate"):
        logo_html = f'<div class="logo-plate">{logo_img}</div>'
    else:
        logo_html = logo_img
    alias = brand.get("alias", "")
    meta_rows = "\n".join(
        f"<tr><td>{k}</td><td>{v}</td></tr>"
        for k, v in [
            ("Version", meta.get("version", "1.0")),
            ("Date", meta.get("date", "")),
            ("Format", meta.get("format", "")),
            ("Authentification", meta.get("auth", "")),
            ("Classification", meta.get("classification", "Interne")),
        ]
    )
    wordmark_html = (f'{logo_html}<div class="identity-text"><div class="wordmark">{brand["wordmark"]}'
                     f'<span>{brand.get("wordmarkAccentChar", ".")}</span></div>'
                     f'{f"<div class=alias>{alias}</div>" if alias else ""}</div>')

    if cover_style == "band":
        band_h = cover.get("bandHeightMm", 68)
        top_stripe = cover.get("topStripeMm", 0)
        signature = cover.get("signature", brand["footer"]["left"])
        cover_html = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8"><title>Cover</title>
<style>
{font_faces}
{css_vars}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin:0; padding:0; height: 297mm; width: 210mm; }}
body {{
  font-family: var(--font-body);
  background: var(--color-white); color: var(--color-text);
  height: 297mm; display: flex; flex-direction: column; position: relative;
}}
.cover-stripe {{ position: absolute; top: 0; left: 0; right: 0; height: {top_stripe}mm; background: var(--color-accent); }}
.cover-band {{
  height: {band_h}mm; width: 100%;
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
  padding: {top_stripe + 16}mm 26mm 14mm 26mm; display: flex; flex-direction: column; justify-content: space-between;
}}
.brand-lockup {{ display: flex; align-items: center; gap: 6mm; }}
.logo-plate {{ background: var(--color-logo-plate); padding: 2.5mm 4mm; border-radius: 1.5mm; flex-shrink: 0; display: flex; align-items: center; }}
.cover-logo {{ object-fit: contain; display: block; }}
.wordmark {{ font-family: var(--font-display); font-weight: 700; font-size: 14pt; letter-spacing: 2px; color: var(--color-white); }}
.wordmark span {{ color: var(--color-accent); }}
.alias {{ margin-top: 2mm; font-family: var(--font-body); font-size: 8pt; letter-spacing: 2px; text-transform: uppercase; color: var(--color-cover-label); font-weight: 600; }}
.cover-tag {{ font-family: var(--font-body); font-size: 9pt; letter-spacing: 2.5px; color: var(--color-cover-label); font-weight: 600; text-transform: uppercase; }}
.cover-body {{ flex: 1; padding: 24mm 26mm 20mm 26mm; display: flex; flex-direction: column; }}
.cover-rule {{ width: 24mm; height: 2.5px; background: var(--color-accent); margin-bottom: 12mm; }}
.cover-title {{ font-family: var(--font-display); font-size: 30pt; font-weight: 700; margin: 0 0 8px 0; color: var(--color-primary); line-height: 1.18; letter-spacing: -0.3px; }}
.cover-sub {{ font-family: var(--font-body); font-size: 12pt; color: var(--color-text-sub); margin-bottom: 22mm; max-width: 145mm; line-height: 1.5; }}
.cover-meta table {{ border-collapse: collapse; width: 125mm; margin:0; }}
.cover-meta td {{ padding: 6px 0; font-size: 10.5pt; border-bottom: 1px solid var(--color-border); background: transparent; font-family: var(--font-body); }}
.cover-meta td:first-child {{ color: var(--color-text-muted); padding-right: 28px; text-transform: uppercase; letter-spacing: 1px; font-size: 8.5pt; width: 44mm; }}
.cover-meta td:last-child {{ color: var(--color-text); font-weight: 600; }}
.cover-signature {{ position: absolute; bottom: 14mm; left: 26mm; right: 26mm; display: flex; justify-content: space-between; font-size: 8.5pt; color: var(--color-text-muted); border-top: 1px solid var(--color-border); padding-top: 6px; }}
.cover-accent-bar {{ position: absolute; bottom: 0; left: 0; right: 0; height: 6px; background: var(--color-accent); }}
</style></head>
<body>
  <div class="cover-stripe"></div>
  <div class="cover-band">
    <div class="brand-lockup">{wordmark_html}</div>
    <div class="cover-tag">{meta.get('doc_type', "Document technique")}</div>
  </div>
  <div class="cover-body">
    <div class="cover-rule"></div>
    <h1 class="cover-title">{meta.get('title', 'Titre du document')}</h1>
    <div class="cover-sub">{meta.get('subtitle', '')}</div>
    <div class="cover-meta"><table>{meta_rows}</table></div>
  </div>
  <div class="cover-signature"><span>{signature}</span><span>{brand['footer']['right']}</span></div>
  <div class="cover-accent-bar"></div>
</body></html>"""
    else:
        cover_html = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8"><title>Cover</title>
<style>
{font_faces}
{css_vars}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin:0; padding:0; height: 297mm; width: 210mm; }}
body {{
  font-family: var(--font-body);
  background: linear-gradient(155deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
  color: white; height: 297mm; display: flex; flex-direction: column; justify-content: center;
  padding-left: 26mm; padding-right: 20mm; position: relative;
}}
.wordmark {{ position: absolute; top: 22mm; left: 26mm; display: flex; align-items: center; gap: 4mm; font-family: var(--font-display); font-weight: 700; font-size: 15pt; letter-spacing: 3px; color: var(--color-white); }}
.wordmark span {{ color: var(--color-accent); }}
.cover-logo {{ object-fit: contain; }}
.cover-tag {{ font-family: var(--font-body); font-size: 10pt; letter-spacing: 2.5px; color: var(--color-accent); font-weight: 600; margin-bottom: 14px; text-transform: uppercase; }}
.cover-title {{ font-family: var(--font-display); font-size: 32pt; font-weight: 700; margin: 0 0 8px 0; color: var(--color-white); letter-spacing: -0.3px; }}
.cover-sub {{ font-family: var(--font-body); font-size: 12.5pt; color: var(--color-cover-sub); margin-bottom: 40px; max-width: 130mm; }}
.cover-meta table {{ border-collapse: collapse; width:auto; margin:0; }}
.cover-meta td {{ padding: 6px 0; font-size: 10.5pt; border-bottom: 1px solid rgba(255,255,255,0.2); background:transparent; font-family: var(--font-body); }}
.cover-meta td:first-child {{ color: var(--color-cover-label); padding-right: 28px; text-transform: uppercase; letter-spacing: 1px; font-size: 8.5pt; }}
.cover-meta td:last-child {{ color: var(--color-white); font-weight: 600; }}
.cover-accent-bar {{ position: absolute; bottom: 0; left: 0; right: 0; height: 6px; background: var(--color-accent); }}
</style></head>
<body>
  <div class="wordmark">{logo_html}{brand['wordmark']}<span>{brand.get('wordmarkAccentChar', '.')}</span></div>
  <div class="cover-tag">{meta.get('doc_type', "Document technique")}</div>
  <h1 class="cover-title">{meta.get('title', 'Titre du document')}</h1>
  <div class="cover-sub">{meta.get('subtitle', '')}</div>
  <div class="cover-meta"><table>{meta_rows}</table></div>
  <div class="cover-accent-bar"></div>
</body></html>"""
    (outdir / "cover.html").write_text(cover_html, encoding="utf-8")

    (outdir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"OK: wrote {outdir/'cover.html'} and {outdir/'content.html'} ({len(toc_entries)} sections)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Render cover.html + content.html (produced by build_html.py) into a single
merged PDF, with a brand header/footer on content pages and a full-bleed
cover with zero margins.

Why two separate renders merged afterward, rather than one HTML document:
Chromium (via Playwright) applies one uniform margin to an entire PDF
generation call. A cover that bleeds to the page edge needs 0 margin; the
content pages need real margins for the running header/footer. Two renders
+ a pypdf merge is the reliable way to get both in one file.

Usage:
    python3 render_pdf.py --outdir build/ --brand leamsi.json \
        --meta build/meta.json --out Contrat.pdf
"""
import argparse
import base64
import html
import json
import pathlib

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter


def brand_logo_uri(brand, brand_path, key="path"):
    """Same resolution as build_html.logo_data_uri: CWD, then brand dir."""
    logo = brand.get("logo", {})
    rel = logo.get(key)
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
        return ""
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def hex_color(value):
    return value if value.startswith("#") or value.startswith("rgb") else f"#{value}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True, help="dir containing cover.html + content.html")
    ap.add_argument("--brand", required=True)
    ap.add_argument("--meta", required=True, help="meta.json written by build_html.py")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    outdir = pathlib.Path(args.outdir)
    brand = json.loads(pathlib.Path(args.brand).read_text(encoding="utf-8"))
    meta = json.loads(pathlib.Path(args.meta).read_text(encoding="utf-8"))
    C = brand["colors"]
    F = brand["fonts"]
    primary = hex_color(C["primary"])
    accent = hex_color(C.get("accent", C["primary"]))
    text_sub = hex_color(C["textSub"])
    text_muted = hex_color(C["textMuted"])

    cover_uri = (outdir / "cover.html").resolve().as_uri()
    content_uri = (outdir / "content.html").resolve().as_uri()

    doc_title = html.escape(meta.get("title", "Document"))
    version = html.escape(str(meta.get("version", "1.0")))
    date = html.escape(str(meta.get("date", "")))
    wordmark = html.escape(brand["wordmark"])
    accent_char = html.escape(brand.get("wordmarkAccentChar", "."))
    footer_left = html.escape(brand["footer"]["left"])
    footer_right = html.escape(brand["footer"]["right"])

    fonts_css = (outdir / "fonts.css").read_text(encoding="utf-8") if (outdir / "fonts.css").exists() else ""
    font_display = html.escape(F["display"]["family"])
    font_body = html.escape(F["body"]["family"])

    logo_cfg = brand.get("logo", {})
    logo_uri = brand_logo_uri(brand, args.brand, "headerPath" if logo_cfg.get("headerPath") else "path")
    header_cfg = brand.get("header", {})
    show_logo = logo_uri and header_cfg.get("showLogo", False)
    logo_h = float(logo_cfg.get("headerHeightMm", 8))
    logo_w_css = f"width:{logo_cfg['headerWidthMm']}mm;" if logo_cfg.get("headerWidthMm") else "width:auto;"
    logo_img = (f'<img src="{logo_uri}" alt="" style="height:{logo_h}mm;{logo_w_css}'
                f'object-fit:contain;display:block;">') if show_logo else ""
    if logo_img and header_cfg.get("logoPlate"):
        plate_bg = hex_color(C.get("logoPlate", C.get("black", "000000")))
        logo_html = (f'<span style="display:inline-flex;align-items:center;background:{plate_bg};'
                     f'padding:1mm 2mm;border-radius:1mm;margin-right:3mm;vertical-align:middle;">'
                     f'{logo_img}</span>')
    else:
        logo_html = (f'<img src="{logo_uri}" alt="" style="height:{logo_h}mm;{logo_w_css}'
                     f'object-fit:contain;margin-right:3mm;vertical-align:middle;">') if show_logo else ""

    header_template = f"""
<style>{fonts_css}</style>
<div style="font-size:8px; width:100%; padding:0 18mm; display:flex; justify-content:space-between; align-items:center; font-family:'{font_body}', sans-serif; border-bottom:2px solid {accent}; padding-bottom:4px; margin: 0 18mm;">
  <span style="font-family:'{font_display}', sans-serif; font-weight:700; letter-spacing:1px; color:{primary};">
    {logo_html}{wordmark}<span style="color:{accent};">{accent_char}</span>
  </span>
  <span style="color:{text_sub}; font-weight:600;">{doc_title}</span>
  <span style="color:{text_muted};">v{version} &middot; {date}</span>
</div>"""

    footer_template = f"""
<style>{fonts_css}</style>
<div style="font-size:8px; color:{text_muted}; width:100%; padding:0 18mm; display:flex; justify-content:space-between; font-family:'{font_body}', sans-serif; border-top:1px solid {accent}; padding-top:4px; margin: 0 18mm;">
  <span>{footer_left}</span>
  <span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span>
  <span>{footer_right}</span>
</div>"""

    with sync_playwright() as p:
        browser = p.chromium.launch()

        page = browser.new_page()
        page.goto(cover_uri)
        page.pdf(
            path=str(outdir / "_cover.pdf"), format="A4", print_background=True,
            margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"},
        )
        page.close()

        page = browser.new_page()
        page.goto(content_uri)
        page.pdf(
            path=str(outdir / "_content.pdf"), format="A4", print_background=True,
            margin={"top": "24mm", "bottom": "20mm", "left": "18mm", "right": "18mm"},
            display_header_footer=True, header_template=header_template, footer_template=footer_template,
        )
        page.close()
        browser.close()

    writer = PdfWriter()
    for f in ["_cover.pdf", "_content.pdf"]:
        reader = PdfReader(str(outdir / f))
        for pg in reader.pages:
            writer.add_page(pg)
    writer.add_metadata({
        "/Title": meta.get("title", "Document"),
        "/Author": brand.get("brandName", ""),
        "/Subject": meta.get("subtitle", ""),
    })

    with open(args.out, "wb") as f:
        writer.write(f)

    print(f"OK: wrote {args.out} ({len(writer.pages)} pages)")
    print("REMINDER: render a few pages to images and visually inspect before delivering — "
          "see SKILL.md 'Verify before delivering'.")


if __name__ == "__main__":
    main()

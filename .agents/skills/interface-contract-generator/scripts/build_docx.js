#!/usr/bin/env node
/**
 * Build a branded native .docx from a source markdown contract.
 *
 * Usage:
 *   node build_docx.js --md contrat.md --brand leamsi.json --fonts-dir fonts/ --out Contrat.docx
 *
 * Shares the same source-markdown conventions as build_html.py (see
 * references/markdown-authoring-guide.md): optional YAML-lite frontmatter,
 * a manual "## Table des matières" section is ignored/regenerated, and "##"
 * headings are auto-numbered in document order unless they start with
 * "Annexe". Keep both scripts' numbering logic in sync if you ever change
 * one — see references/markdown-authoring-guide.md.
 */
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, PageBreak, InternalHyperlink, Bookmark,
  VerticalAlign, Header, Footer, PageNumber, TabStopType, ImageRun, AlignmentType,
} = require("docx");

function arg(name, def) {
  const i = process.argv.indexOf(`--${name}`);
  return i !== -1 ? process.argv[i + 1] : def;
}

const mdPath = arg("md");
const brandPath = arg("brand");
const fontsDir = arg("fonts-dir");
const outPath = arg("out", "output.docx");
if (!mdPath || !brandPath || !fontsDir) {
  console.error("Usage: node build_docx.js --md <file.md> --brand <brand.json> --fonts-dir <dir> --out <file.docx>");
  process.exit(1);
}

const brand = JSON.parse(fs.readFileSync(brandPath, "utf-8"));
const C = brand.colors;
const COLOR = {
  primary: C.primary, primaryDark: C.primaryDark, primaryMid: C.primaryMid || C.primaryDark,
  accent: C.accent, bgAlt: C.bgAlt, border: C.border || C.textMuted,
  text: C.text, textMuted: C.textMuted, textSub: C.textSub,
  info: C.info || "00AEEF", infoBg: C.infoBg || "E8F7FD",
  success: C.success || "00C48C", successBg: C.successBg || "E6FAF4",
  warning: C.warning, warningBg: C.warningBg, error: C.error || "E63946", errorBg: C.errorBg || "FDECEA",
  white: C.white || "FFFFFF",
  black: C.black || "000000",
  logoPlate: C.logoPlate || C.black || "000000",
  coverSub: C.coverSub || "E4DCF1", coverLabel: C.coverLabel || "C9B8E0",
  codeStringColor: C.codeStringColor || "8FE3C0",
  codeTagColor: C.codeTagColor || "F2A6C6",
  codeNumberColor: C.codeNumberColor || "9FC1F5",
  codeTextColor: C.codeTextColor || "E9E3F5",
};
const FONT = { display: brand.fonts.display.family, body: brand.fonts.body.family, mono: brand.fonts.mono.family };

// Resolve logo relative to CWD first, then relative to the brand JSON directory.
function resolveLogo(key = "path") {
  const rel = brand.logo && brand.logo[key];
  if (!rel) return null;
  let p = path.resolve(rel);
  if (!fs.existsSync(p)) p = path.resolve(path.dirname(brandPath), rel);
  if (!fs.existsSync(p)) {
    console.warn(`WARNING: logo not found: ${rel} — using wordmark.`);
    return null;
  }
  const ext = path.extname(p).toLowerCase();
  const type = ext === ".png" ? "png" : (ext === ".jpg" || ext === ".jpeg") ? "jpg" : null;
  if (!type) return null; // SVG is inlined in HTML/PDF; Word uses the wordmark fallback
  return { data: fs.readFileSync(p), type };
}
const LOGO = resolveLogo("path");
const HEADER_LOGO = resolveLogo("headerPath") || LOGO;
const mmToPx = (mm) => Math.round((mm * 96) / 25.4); // 96 dpi, matches ImageRun transformation units
const mmToDxa = (mm) => Math.round(mm * 56.6929);
function logoRun(widthMm, heightMm, logo = LOGO) {
  if (!logo) return null;
  return new ImageRun({ data: logo.data, type: logo.type, transformation: { width: mmToPx(widthMm), height: mmToPx(heightMm) } });
}
function plateBox(run, widthMm, heightMm, padMm = 1.5) {
  if (!run) return null;
  const pad = mmToDxa(padMm);
  const w = mmToDxa(widthMm) + 2 * pad;
  const h = mmToDxa(heightMm) + 2 * pad;
  const none = { style: BorderStyle.NONE, size: 0, color: COLOR.logoPlate };
  const borders = { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none };
  return new Table({
    width: { size: w, type: WidthType.DXA },
    columnWidths: [w],
    borders,
    rows: [new TableRow({ height: { value: h, rule: "atLeast" }, children: [new TableCell({
      width: { size: w, type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: COLOR.logoPlate },
      verticalAlign: VerticalAlign.CENTER,
      margins: { top: pad, bottom: pad, left: pad, right: pad },
      children: [new Paragraph({ spacing: { before: 0, after: 0 }, children: [run] })],
    })] })],
  });
}

// ---------------------------------------------------------------------------
// Frontmatter + source pre-processing (mirrors build_html.py)
// ---------------------------------------------------------------------------
function parseFrontmatter(text) {
  const lines = text.split("\n");
  if (lines[0].trim() !== "---") return [{}, text];
  let end = -1;
  for (let i = 1; i < lines.length; i++) {
    if (lines[i].trim() === "---") { end = i; break; }
  }
  if (end === -1) return [{}, text];
  const meta = {};
  for (const l of lines.slice(1, end)) {
    const idx = l.indexOf(":");
    if (idx === -1) continue;
    meta[l.slice(0, idx).trim()] = l.slice(idx + 1).trim().replace(/^"|"$/g, "");
  }
  return [meta, lines.slice(end + 1).join("\n")];
}

function stripTocSection(md) {
  const lines = md.split("\n");
  const out = [];
  let i = 0;
  while (i < lines.length) {
    if (lines[i].trim().toLowerCase() === "## table des matières") {
      i++;
      while (i < lines.length && !lines[i].startsWith("## ")) i++;
      continue;
    }
    out.push(lines[i]);
    i++;
  }
  return out.join("\n");
}

function autoNumberHeadings(md, enabled = true) {
  const lines = md.split("\n");
  const out = [];
  let n = 0;
  for (const l of lines) {
    if (l.startsWith("## ")) {
      const title = l.slice(3).trim();
      if (!enabled || /^annexe/i.test(title)) {
        out.push(l);
      } else {
        n++;
        out.push(`## ${n}. ${title}`);
      }
    } else {
      out.push(l);
    }
  }
  return out.join("\n");
}

function slugify(text) {
  return text.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/\s+/g, "-");
}

// ---------------------------------------------------------------------------
// Minimal markdown -> docx block parser (see build_html.py docstring for the
// exact conventions this relies on: blank line before lists, ```lang fences,
// GFM tables, "> " blockquotes as callouts).
// ---------------------------------------------------------------------------
function parseInline(text, opts = {}) {
  const baseFont = opts.font || FONT.body;
  const baseSize = opts.size || 21;
  const baseColor = opts.color || COLOR.text;
  const baseBold = !!opts.bold;
  const codeColor = opts.codeColor || COLOR.accent;
  const codeBg = opts.codeBg || COLOR.bgAlt;
  const runs = [];
  let rest = text;
  const re = /(\*\*(.+?)\*\*|`([^`]+)`)/;
  while (rest.length) {
    const m = rest.match(re);
    if (!m) { runs.push(new TextRun({ text: rest, font: baseFont, size: baseSize, color: baseColor, bold: baseBold })); break; }
    if (m.index > 0) runs.push(new TextRun({ text: rest.slice(0, m.index), font: baseFont, size: baseSize, color: baseColor, bold: baseBold }));
    if (m[2] !== undefined) {
      runs.push(new TextRun({ text: m[2], bold: true, font: baseFont, size: baseSize, color: opts.strongColor || COLOR.primaryDark }));
    } else {
      runs.push(new TextRun({ text: m[3], font: FONT.mono, size: Math.max(baseSize - 2, 16), color: codeColor, shading: { type: ShadingType.CLEAR, fill: codeBg } }));
    }
    rest = rest.slice(m.index + m[0].length);
  }
  return runs;
}

function codeLineRuns(text) {
  const runs = [];
  const re = /("(?:[^"\\]|\\.)*")|(<\/?[a-zA-Z0-9_-]+>)|(\b\d+\b)/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) runs.push(new TextRun({ text: text.slice(last, m.index), font: FONT.mono, size: 17, color: COLOR.codeTextColor }));
    if (m[1]) runs.push(new TextRun({ text: m[1], font: FONT.mono, size: 17, color: COLOR.codeStringColor }));
    else if (m[2]) runs.push(new TextRun({ text: m[2], font: FONT.mono, size: 17, color: COLOR.codeTagColor }));
    else if (m[3]) runs.push(new TextRun({ text: m[3], font: FONT.mono, size: 17, color: COLOR.codeNumberColor }));
    last = re.lastIndex;
  }
  if (last < text.length) runs.push(new TextRun({ text: text.slice(last), font: FONT.mono, size: 17, color: COLOR.codeTextColor }));
  if (runs.length === 0) runs.push(new TextRun({ text: " ", font: FONT.mono, size: 17 }));
  return runs;
}

function parseMarkdown(md) {
  const lines = md.split("\n");
  const blocks = [];
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (line.trim() === "") { i++; continue; }
    if (line.trim() === "---") { i++; continue; }
    if (line.startsWith("#### ")) { blocks.push({ type: "h4", text: line.slice(5).trim() }); i++; continue; }
    if (line.startsWith("### ")) { blocks.push({ type: "h3", text: line.slice(4).trim() }); i++; continue; }
    if (line.startsWith("## ")) { blocks.push({ type: "h2", text: line.slice(3).trim() }); i++; continue; }
    if (line.startsWith("# ")) { i++; continue; }
    if (line.startsWith("```")) {
      const codeLines = []; i++;
      while (i < lines.length && !lines[i].startsWith("```")) { codeLines.push(lines[i]); i++; }
      i++;
      blocks.push({ type: "code", lines: codeLines });
      continue;
    }
    if (line.startsWith("> ")) {
      const qLines = [];
      while (i < lines.length && lines[i].startsWith(">")) { qLines.push(lines[i].replace(/^>\s?/, "")); i++; }
      blocks.push({ type: "quote", lines: qLines });
      continue;
    }
    if (/^\|.*\|$/.test(line.trim())) {
      const tableLines = [];
      while (i < lines.length && /^\|.*\|$/.test(lines[i].trim())) { tableLines.push(lines[i]); i++; }
      const rows = tableLines.filter((l) => !/^\|[\s:|-]+\|$/.test(l.trim()));
      const parsed = rows.map((r) => r.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim()));
      blocks.push({ type: "table", rows: parsed });
      continue;
    }
    if (line.startsWith("- ")) {
      const items = [];
      while (i < lines.length && lines[i].startsWith("- ")) { items.push(lines[i].slice(2).trim()); i++; }
      blocks.push({ type: "list", items });
      continue;
    }
    const pLines = [line]; i++;
    while (i < lines.length && lines[i].trim() !== "" && !/^(#{1,4}\s|```|>\s|\|.*\||-\s|---$)/.test(lines[i])) { pLines.push(lines[i]); i++; }
    blocks.push({ type: "p", text: pLines.join(" ") });
  }
  return blocks;
}

let sectionCount = 0;
const tocEntries = [];

function renderBlocks(blocks) {
  const out = [];
  for (const b of blocks) {
    if (b.type === "h2") {
      if (b.text.trim().toLowerCase() === "table des matières") continue;
      sectionCount++;
      const bookmarkId = "sec-" + slugify(b.text);
      tocEntries.push({ bookmarkId, title: b.text });
      if (sectionCount > 1) out.push(new Paragraph({ children: [new PageBreak()] }));
      out.push(new Paragraph({
        spacing: { before: 0, after: 240 },
        border: { bottom: { color: COLOR.primary, space: 4, style: BorderStyle.SINGLE, size: 16 } },
        heading: HeadingLevel.HEADING_1,
        children: [new Bookmark({ id: bookmarkId, children: parseInline(b.text, { font: FONT.display, size: 34, color: COLOR.primary, bold: true, codeColor: COLOR.accent, codeBg: "FFFFFF" }) })],
      }));
    } else if (b.type === "h3") {
      out.push(new Paragraph({
        shading: { type: ShadingType.CLEAR, fill: COLOR.primary },
        spacing: { before: 280, after: 160 }, indent: { left: 100 }, heading: HeadingLevel.HEADING_2,
        children: [new TextRun({ text: "  ", font: FONT.display, size: 25, color: COLOR.white }), ...parseInline(b.text, { font: FONT.display, size: 25, color: COLOR.white, codeColor: COLOR.codeTagColor, codeBg: COLOR.primaryDark })],
      }));
    } else if (b.type === "h4") {
      out.push(new Paragraph({ spacing: { before: 200, after: 100 }, heading: HeadingLevel.HEADING_3, children: parseInline(b.text, { font: FONT.display, size: 22, color: COLOR.textSub }) }));
    } else if (b.type === "p") {
      out.push(new Paragraph({ spacing: { after: 160 }, children: parseInline(b.text) }));
    } else if (b.type === "code") {
      const codeParas = b.lines.length
        ? b.lines.map((l) => new Paragraph({ shading: { type: ShadingType.CLEAR, fill: COLOR.primaryDark }, spacing: { after: 0 }, children: codeLineRuns(l.length ? l : " ") }))
        : [new Paragraph({ shading: { type: ShadingType.CLEAR, fill: COLOR.primaryDark }, children: [new TextRun(" ")] })];
      out.push(new Paragraph({ shading: { type: ShadingType.CLEAR, fill: COLOR.primaryDark }, spacing: { after: 0 }, children: [new TextRun(" ")] }));
      out.push(...codeParas);
      out.push(new Paragraph({ shading: { type: ShadingType.CLEAR, fill: COLOR.primaryDark }, spacing: { after: 160 }, children: [new TextRun(" ")] }));
    } else if (b.type === "quote") {
      const isWarning = /^\s*(⚠|\*\*(Exception|À confirmer|Attention|Warning))/i.test(b.lines[0] || "");
      const bg = isWarning ? COLOR.warningBg : COLOR.infoBg;
      const borderColor = isWarning ? COLOR.warning : COLOR.info;
      out.push(...b.lines.map((l, idx) => new Paragraph({
        shading: { type: ShadingType.CLEAR, fill: bg },
        border: { left: { color: borderColor, space: 8, style: BorderStyle.SINGLE, size: 24 } },
        spacing: { after: idx === b.lines.length - 1 ? 160 : 40 }, indent: { left: 100 },
        children: parseInline(l),
      })));
    } else if (b.type === "list") {
      out.push(...b.items.map((it) => new Paragraph({ bullet: { level: 0 }, spacing: { after: 60 }, children: parseInline(it) })));
    } else if (b.type === "table") {
      const [header, ...rows] = b.rows;
      const colCount = header.length;
      const colWidth = Math.floor(9026 / colCount);
      const mkCell = (text, opts = {}) => new TableCell({
        width: { size: colWidth, type: WidthType.DXA },
        shading: opts.shading ? { type: ShadingType.CLEAR, fill: opts.shading } : undefined,
        verticalAlign: VerticalAlign.CENTER,
        margins: { top: 80, bottom: 80, left: 120, right: 120 },
        children: [new Paragraph({ children: parseInline(text) })],
      });
      const headerRow = new TableRow({
        tableHeader: true,
        children: header.map((h) => new TableCell({
          width: { size: colWidth, type: WidthType.DXA },
          shading: { type: ShadingType.CLEAR, fill: COLOR.primary },
          verticalAlign: VerticalAlign.CENTER,
          margins: { top: 80, bottom: 80, left: 120, right: 120 },
          children: [new Paragraph({ children: [new TextRun({ text: h, font: FONT.display, bold: true, size: 19, color: COLOR.white })] })],
        })),
      });
      const bodyRows = rows.map((r, idx) => new TableRow({ children: r.map((c) => mkCell(c, { shading: idx % 2 === 1 ? COLOR.bgAlt : COLOR.white })) }));
      out.push(new Table({ width: { size: 9026, type: WidthType.DXA }, columnWidths: Array(colCount).fill(colWidth), rows: [headerRow, ...bodyRows] }));
      out.push(new Paragraph({ spacing: { after: 160 }, children: [] }));
    }
  }
  return out;
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
const raw = fs.readFileSync(mdPath, "utf-8");
const [meta, bodyRaw] = parseFrontmatter(raw);
let body = bodyRaw;
const bodyLines = body.split("\n");
if (bodyLines[0] && bodyLines[0].startsWith("# ")) body = bodyLines.slice(1).join("\n");
body = stripTocSection(body);
body = autoNumberHeadings(body, brand.numberSections !== false);

const blocks = parseMarkdown(body);
const bodyChildren = renderBlocks(blocks);

const cover = brand.cover || {};
const coverStyle = cover.style || "full";
const alias = brand.alias || "";
const signature = cover.signature || brand.footer.left;
const headerCfg = brand.header || {};
const logoCfg = brand.logo || {};
const headerLogoRun = headerCfg.showLogo ? logoRun(logoCfg.headerWidthMm || 10, logoCfg.headerHeightMm || 10, HEADER_LOGO) : null;
const headerLogoEl = headerLogoRun
  ? (headerCfg.logoPlate
      ? plateBox(headerLogoRun, logoCfg.headerWidthMm || 10, logoCfg.headerHeightMm || 10, 1)
      : new Paragraph({ spacing: { before: 0, after: 0 }, children: [headerLogoRun] }))
  : null;

function headerFooter() {
  const noBorder = { style: BorderStyle.NONE, size: 0, color: COLOR.white };
  return {
    headers: { default: new Header({ children: [
      new Table({
        width: { size: 9706, type: WidthType.DXA },
        columnWidths: [5006, 2900, 1800],
        borders: {
          top: noBorder, left: noBorder, right: noBorder, insideHorizontal: noBorder, insideVertical: noBorder,
          bottom: { style: BorderStyle.SINGLE, size: 16, color: COLOR.accent, space: 4 },
        },
        rows: [new TableRow({ children: [
          new TableCell({
            width: { size: 5006, type: WidthType.DXA },
            margins: { top: 0, bottom: 60, left: 0, right: 120 },
            children: [
              ...(headerLogoEl ? [headerLogoEl] : []),
              new Paragraph({ spacing: { before: 0, after: 0 }, children: [
                new TextRun({ text: brand.wordmark, font: FONT.display, bold: true, size: 14, color: COLOR.primary }),
                new TextRun({ text: brand.wordmarkAccentChar || ".", font: FONT.display, bold: true, size: 14, color: COLOR.accent }),
              ] }),
            ],
          }),
          new TableCell({
            width: { size: 2900, type: WidthType.DXA },
            verticalAlign: VerticalAlign.CENTER,
            margins: { top: 0, bottom: 60, left: 60, right: 60 },
            children: [new Paragraph({ spacing: { before: 0, after: 0 }, children: [
              new TextRun({ text: meta.title || "", font: FONT.body, bold: true, size: 14, color: COLOR.textSub }),
            ] })],
          }),
          new TableCell({
            width: { size: 1800, type: WidthType.DXA },
            verticalAlign: VerticalAlign.CENTER,
            margins: { top: 0, bottom: 60, left: 60, right: 0 },
            children: [new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { before: 0, after: 0 }, children: [
              new TextRun({ text: `v${meta.version || "1.0"} · ${meta.date || ""}`, font: FONT.body, size: 14, color: COLOR.textMuted }),
            ] })],
          }),
        ] })],
      }),
    ] }) },
    footers: { default: new Footer({ children: [
      new Paragraph({
        border: { top: { color: COLOR.accent, space: 4, style: BorderStyle.SINGLE, size: 8 } },
        tabStops: [{ type: TabStopType.CENTER, position: 4680 }, { type: TabStopType.RIGHT, position: 9360 }],
        children: [
          new TextRun({ text: brand.footer.left, font: FONT.body, size: 14, color: COLOR.textMuted }),
          new TextRun({ text: "\tPage ", font: FONT.body, size: 14, color: COLOR.textMuted }),
          new TextRun({ children: [PageNumber.CURRENT], font: FONT.body, size: 14, color: COLOR.textMuted }),
          new TextRun({ text: " / ", font: FONT.body, size: 14, color: COLOR.textMuted }),
          new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT.body, size: 14, color: COLOR.textMuted }),
          new TextRun({ text: `\t${brand.footer.right}`, font: FONT.body, size: 14, color: COLOR.textMuted }),
        ],
      }),
    ] }) },
  };
}

const metaPairs = [
  ["Version", meta.version || "1.0"], ["Date", meta.date || ""],
  ["Format", meta.format || ""], ["Authentification", meta.auth || ""],
  ["Classification", meta.classification || "Interne"],
];
const NO_BORDERS = {
  top: { style: BorderStyle.NONE, size: 0, color: COLOR.white }, bottom: { style: BorderStyle.NONE, size: 0, color: COLOR.white },
  left: { style: BorderStyle.NONE, size: 0, color: COLOR.white }, right: { style: BorderStyle.NONE, size: 0, color: COLOR.white },
  insideHorizontal: { style: BorderStyle.NONE, size: 0, color: COLOR.white }, insideVertical: { style: BorderStyle.NONE, size: 0, color: COLOR.white },
};
const coverLogoRun = logoRun(logoCfg.widthMm || 40, logoCfg.heightMm || 10);
const coverLogoEl = coverLogoRun
  ? (cover.logoPlate
      ? plateBox(coverLogoRun, logoCfg.widthMm || 40, logoCfg.heightMm || 10, 1.5)
      : new Paragraph({ spacing: { after: 60 }, children: [coverLogoRun] }))
  : null;

function bandCoverRows() {
  const bandTwips = Math.round((cover.bandHeightMm || 68) * 56.6929);
  const stripeTwips = Math.round((cover.topStripeMm || 0) * 56.6929);
  const barTwips = 110;
  const bodyTwips = 16838 - bandTwips - barTwips;
  const rows = [];
  if (stripeTwips > 0) {
    rows.push(new TableRow({
      height: { value: stripeTwips, rule: "exact" },
      children: [new TableCell({
        width: { size: 11906, type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: COLOR.accent },
        children: [new Paragraph({ children: [] })],
      })],
    }));
  }
  rows.push(
    new TableRow({
      height: { value: bandTwips - stripeTwips, rule: "exact" },
      children: [new TableCell({
        width: { size: 11906, type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: COLOR.primary },
        verticalAlign: VerticalAlign.TOP,
        margins: { top: 600, bottom: 400, left: 1400, right: 1000 },
        children: [
          ...(coverLogoEl ? [coverLogoEl] : []),
          new Paragraph({ spacing: { before: 60, after: 60 }, children: [
            new TextRun({ text: brand.wordmark, font: FONT.display, bold: true, size: 24, color: COLOR.white }),
            new TextRun({ text: brand.wordmarkAccentChar || ".", font: FONT.display, bold: true, size: 24, color: COLOR.accent }),
          ] }),
          ...(alias ? [new Paragraph({ spacing: { after: 700 }, children: [
            new TextRun({ text: alias.toUpperCase(), font: FONT.body, bold: true, size: 15, color: COLOR.coverLabel }),
          ] })] : [new Paragraph({ spacing: { after: 1100 }, children: [] })]),
          new Paragraph({ children: [new TextRun({ text: (meta.doc_type || "DOCUMENT TECHNIQUE").toUpperCase(), font: FONT.body, bold: true, size: 18, color: COLOR.coverLabel })] }),
        ],
      })],
    }),
    new TableRow({
      height: { value: bodyTwips, rule: "exact" },
      children: [new TableCell({
        width: { size: 11906, type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: COLOR.white },
        verticalAlign: VerticalAlign.TOP,
        margins: { top: 1300, bottom: 500, left: 1400, right: 1400 },
        children: [
          new Paragraph({ spacing: { after: 500 }, border: { bottom: { color: COLOR.accent, space: 6, style: BorderStyle.SINGLE, size: 24 } }, children: [] }),
          new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: meta.title || "Titre du document", font: FONT.display, bold: true, size: 58, color: COLOR.primary })] }),
          new Paragraph({ spacing: { after: 900 }, children: [new TextRun({ text: meta.subtitle || "", font: FONT.body, size: 24, color: COLOR.textSub })] }),
          ...metaPairs.map(([k, v]) => new Paragraph({
            spacing: { after: 100 },
            border: { bottom: { color: COLOR.border, space: 4, style: BorderStyle.SINGLE, size: 4 } },
            tabStops: [{ type: TabStopType.LEFT, position: 2600 }],
            children: [
              new TextRun({ text: k.toUpperCase() + "\t", font: FONT.body, size: 17, color: COLOR.textMuted }),
              new TextRun({ text: v, font: FONT.body, bold: true, size: 20, color: COLOR.text }),
            ],
          })),
          new Paragraph({ spacing: { before: 900 }, border: { top: { color: COLOR.border, space: 4, style: BorderStyle.SINGLE, size: 4 } }, children: [
            new TextRun({ text: `${signature}   ·   ${brand.footer.right}`, font: FONT.body, size: 16, color: COLOR.textMuted }),
          ] }),
        ],
      })],
    }),
    new TableRow({
      height: { value: barTwips, rule: "exact" },
      children: [new TableCell({
        width: { size: 11906, type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: COLOR.accent },
        children: [new Paragraph({ children: [] })],
      })],
    })
  );
  return rows;
}

function fullCoverRows() {
  return [new TableRow({
    height: { value: 16838, rule: "exact" },
    children: [new TableCell({
      width: { size: 11906, type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: COLOR.primary },
      verticalAlign: VerticalAlign.CENTER,
      margins: { top: 0, bottom: 0, left: 900, right: 900 },
      children: [
        new Paragraph({ spacing: { after: 3200 }, children: [
          new TextRun({ text: brand.wordmark, font: FONT.display, bold: true, size: 30, color: COLOR.white }),
          new TextRun({ text: brand.wordmarkAccentChar || ".", font: FONT.display, bold: true, size: 30, color: COLOR.accent }),
        ] }),
        new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: (meta.doc_type || "DOCUMENT TECHNIQUE").toUpperCase(), font: FONT.body, bold: true, size: 18, color: COLOR.accent })] }),
        new Paragraph({ spacing: { after: 160 }, children: [new TextRun({ text: meta.title || "Titre du document", font: FONT.display, bold: true, size: 56, color: COLOR.white })] }),
        new Paragraph({ spacing: { after: 500 }, children: [new TextRun({ text: meta.subtitle || "", font: FONT.body, size: 24, color: COLOR.coverSub })] }),
        ...metaPairs.map(([k, v]) => new Paragraph({
          spacing: { after: 100 },
          border: { bottom: { color: COLOR.primaryMid, space: 4, style: BorderStyle.SINGLE, size: 4 } },
          tabStops: [{ type: TabStopType.LEFT, position: 2600 }],
          children: [
            new TextRun({ text: k.toUpperCase() + "\t", font: FONT.body, size: 17, color: COLOR.coverLabel }),
            new TextRun({ text: v, font: FONT.body, bold: true, size: 20, color: COLOR.white }),
          ],
        })),
      ],
    })],
  })];
}

const coverTable = new Table({
  width: { size: 11906, type: WidthType.DXA },
  columnWidths: [11906],
  borders: NO_BORDERS,
  rows: coverStyle === "band" ? bandCoverRows() : fullCoverRows(),
});

const doc = new Document({
  styles: { default: { document: { run: { font: FONT.body, size: 21, color: COLOR.text } } } },
  sections: [
    {
      properties: { page: { margin: { top: 0, bottom: 0, left: 0, right: 0 } } },
      children: [coverTable],
    },
    {
      properties: { page: { margin: { top: 1400, bottom: 1200, left: 1100, right: 1100 } } },
      ...headerFooter(),
      children: [
        new Paragraph({
          spacing: { after: 240 },
          border: { bottom: { color: COLOR.primary, space: 4, style: BorderStyle.SINGLE, size: 16 } },
          children: [new TextRun({ text: "Table des matières", font: FONT.display, bold: true, size: 34, color: COLOR.primary })],
        }),
        ...tocEntries.map((entry) => new Paragraph({
          spacing: { after: 140 },
          children: [new InternalHyperlink({ anchor: entry.bookmarkId, children: [new TextRun({ text: entry.title, font: FONT.body, bold: true, size: 22, color: COLOR.primary, underline: {} })] })],
        })),
      ],
    },
    {
      properties: { page: { margin: { top: 1400, bottom: 1200, left: 1100, right: 1100 } } },
      ...headerFooter(),
      children: bodyChildren,
    },
  ],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(outPath, buf);
  console.log(`OK: wrote ${outPath} (${buf.length} bytes)`);
  console.log("REMINDER: convert to PDF and visually inspect before delivering — see SKILL.md 'Verify before delivering'.");
});

#!/usr/bin/env node
// Build <topic>_Full.docx and <topic>_KW.docx from notes.json.
// Usage: node build_notes.js <notes.json> <outdir>
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ExternalHyperlink, ImageRun, HeadingLevel,
  AlignmentType, LevelFormat, Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType,
} = require("docx");

const INK = "191919";
const GREY = "6B6B6B";
const LINK = "0563C1";
const FONT = "Calibri";
const MONO = "Consolas";
const MATH = "Cambria Math";
const PAGES = { A4: [11906, 16838], LETTER: [12240, 15840] };
let PAGE_W = PAGES.A4[0];
let PAGE_H = PAGES.A4[1];
const MARGIN_LR = 1238;
const MARGIN_TB = 1094;
let CONTENT_W = PAGE_W - 2 * MARGIN_LR;
const DXA_PER_IN = 1440;
// Cue marks (==...==) show as yellow only in KW, unless notes.json sets style.full_highlights
let SHOW_HL = true;

// ---------- inline markup ----------
// **bold**  ==highlight==  `mono`  [text](url)
function parseInline(text, base = {}) {
  const out = [];
  let bold = false, hl = false, mono = false, buf = "";
  const mk = (t, extra = {}) => {
    const o = { text: t, font: mono ? MONO : (base.font || FONT), color: extra.color || base.color || INK };
    if (base.size) o.size = base.size;
    if (mono && !base.size) o.size = 20;
    if (bold || base.bold) o.bold = true;
    if (base.italics) o.italics = true;
    if (hl && SHOW_HL) o.highlight = "yellow";
    if (extra.underline) o.underline = {};
    return new TextRun(o);
  };
  const flush = () => { if (buf) { out.push(mk(buf)); buf = ""; } };
  for (let i = 0; i < text.length; i++) {
    const two = text.slice(i, i + 2);
    if (two === "**") { flush(); bold = !bold; i++; continue; }
    if (two === "==") { flush(); hl = !hl; i++; continue; }
    if (text[i] === "`") { flush(); mono = !mono; continue; }
    if (text[i] === "[") {
      const m = /^\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/.exec(text.slice(i));
      if (m) {
        flush();
        out.push(new ExternalHyperlink({ link: m[2], children: [mk(m[1], { color: LINK, underline: true })] }));
        i += m[0].length - 1;
        continue;
      }
    }
    buf += text[i];
  }
  flush();
  return out;
}

// ---------- timestamps ----------
function tsToSeconds(ts) {
  if (!ts) return null;
  const parts = String(ts).trim().split(":").map(Number);
  if (parts.some(isNaN)) return null;
  return parts.reduce((acc, v) => acc * 60 + v, 0);
}
function youtubeId(url) {
  if (!url) return null;
  const pats = [/youtu\.be\/([\w-]{11})/, /[?&]v=([\w-]{11})/, /\/embed\/([\w-]{11})/, /\/shorts\/([\w-]{11})/, /\/live\/([\w-]{11})/];
  for (const p of pats) { const m = p.exec(url); if (m) return m[1]; }
  return null;
}
function timestampRun(ts, source, size = 18) {
  const secs = tsToSeconds(ts);
  if (secs === null) return null;
  const id = youtubeId(source && source.url);
  const label = `[${ts}]`;
  if (id) {
    return new ExternalHyperlink({
      link: `https://www.youtube.com/watch?v=${id}&t=${secs}s`,
      children: [new TextRun({ text: label, font: FONT, size, color: LINK, underline: {} })],
    });
  }
  return new TextRun({ text: label, font: FONT, size, color: GREY });
}

// ---------- images ----------
function imageSize(buf) {
  if (buf.slice(0, 8).toString("hex") === "89504e470d0a1a0a") {
    return { type: "png", w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  }
  if (buf.slice(0, 3).toString("ascii") === "GIF") {
    return { type: "gif", w: buf.readUInt16LE(6), h: buf.readUInt16LE(8) };
  }
  if (buf[0] === 0xff && buf[1] === 0xd8) {
    let off = 2;
    while (off < buf.length) {
      if (buf[off] !== 0xff) { off++; continue; }
      const marker = buf[off + 1];
      const len = buf.readUInt16BE(off + 2);
      if ([0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7, 0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf].includes(marker)) {
        return { type: "jpg", h: buf.readUInt16BE(off + 5), w: buf.readUInt16BE(off + 7) };
      }
      off += 2 + len;
    }
  }
  throw new Error("unsupported image type (use PNG, JPEG or GIF)");
}
function imageRun(baseDir, img) {
  const p = path.resolve(baseDir, img.path);
  if (!fs.existsSync(p)) throw new Error(`image not found: ${img.path}`);
  const data = fs.readFileSync(p);
  const sz = imageSize(data);
  const widthIn = Math.min(img.width_in || 3.3, CONTENT_W / DXA_PER_IN);
  const wPx = Math.round(widthIn * 96);
  const hPx = Math.round(wPx * sz.h / sz.w);
  return new ImageRun({
    type: sz.type, data, transformation: { width: wPx, height: hPx },
    altText: { title: img.alt || "", description: img.alt || "", name: path.basename(p) },
  });
}
function captionPara(block, source) {
  const kids = [];
  if (block.caption) kids.push(...parseInline(block.caption, { color: GREY, size: 18 }));
  const tsr = block.timestamp ? timestampRun(block.timestamp, source) : null;
  if (tsr) { if (kids.length) kids.push(new TextRun({ text: " – ", font: FONT, size: 18, color: GREY })); kids.push(tsr); }
  if (block.link) {
    if (kids.length) kids.push(new TextRun({ text: " – ", font: FONT, size: 18, color: GREY }));
    kids.push(new ExternalHyperlink({ link: block.link, children: [new TextRun({ text: "source", font: FONT, size: 18, color: LINK, underline: {} })] }));
  }
  if (!kids.length) return null;
  return new Paragraph({ spacing: { before: 20, after: 120 }, children: kids });
}

// ---------- blocks ----------
function renderBlocks(blocks, ctx) {
  const out = [];
  let numInstance = null;
  for (const b of blocks) {
    if (b.t !== "n") numInstance = null;
    switch (b.t) {
      case "p":
        out.push(new Paragraph({ spacing: { after: 60 }, children: parseInline(b.x) }));
        break;
      case "b":
        out.push(new Paragraph({ numbering: { reference: "bullets", level: b.l || 0 }, spacing: { after: 40 }, children: parseInline(b.x) }));
        break;
      case "n":
        if (numInstance === null || b.restart) numInstance = ++ctx.instance;
        out.push(new Paragraph({ numbering: { reference: "numbers", level: 0, instance: numInstance }, spacing: { after: 40 }, children: parseInline(b.x) }));
        break;
      case "list": {
        const intro = (b.intro || "").trim();
        const introText = b.mnemonic ? (intro ? `${intro} – **${b.mnemonic}**` : `**${b.mnemonic}**`) : intro;
        if (introText) out.push(new Paragraph({ spacing: { after: 40 }, keepNext: true, children: parseInline(introText) }));
        const inst = ++ctx.instance;
        for (const it of b.items || []) {
          const x = typeof it === "string" ? it : it.x;
          const para = b.style === "b"
            ? { numbering: { reference: "bullets", level: 0 } }
            : { numbering: { reference: "numbers", level: 0, instance: inst } };
          out.push(new Paragraph({ ...para, spacing: { after: 40 }, children: parseInline(x) }));
          if (typeof it === "object" && it.sub) {
            for (const s of it.sub) out.push(new Paragraph({ numbering: { reference: "bullets", level: 1 }, spacing: { after: 30 }, children: parseInline(s) }));
          }
        }
        break;
      }
      case "table": {
        const rows = b.rows || [];
        const cols = Math.max(...rows.map((r) => r.length));
        let widths = b.widths ? b.widths.map((w) => Math.round(w * DXA_PER_IN)) : null;
        if (!widths || widths.length !== cols) widths = Array(cols).fill(Math.floor(CONTENT_W / cols));
        const total = widths.reduce((a, c) => a + c, 0);
        const border = { style: BorderStyle.SINGLE, size: 4, color: "BFBFBF" };
        const borders = { top: border, bottom: border, left: border, right: border };
        const header = b.header !== false;
        out.push(new Table({
          width: { size: total, type: WidthType.DXA },
          columnWidths: widths,
          rows: rows.map((r, ri) => new TableRow({
            tableHeader: header && ri === 0,
            cantSplit: true,
            children: Array.from({ length: cols }, (_, ci) => {
              const cell = r[ci] === undefined ? "" : String(r[ci]);
              const lines = cell.split("\n");
              return new TableCell({
                borders,
                width: { size: widths[ci], type: WidthType.DXA },
                shading: header && ri === 0 ? { fill: "F2F2F2", type: ShadingType.CLEAR, color: "auto" } : undefined,
                margins: { top: 50, bottom: 50, left: 90, right: 90 },
                children: lines.map((ln) => new Paragraph({ children: parseInline(header && ri === 0 && ln ? `**${ln}**` : ln) })),
              });
            }),
          })),
        }));
        out.push(new Paragraph({ spacing: { after: 60 }, children: [] }));
        break;
      }
      case "code": {
        const lines = String(b.x || "").split("\n");
        lines.forEach((ln, i) => {
          out.push(new Paragraph({
            shading: { fill: "F4F4F4", type: ShadingType.CLEAR, color: "auto" },
            spacing: { before: i === 0 ? 60 : 0, after: i === lines.length - 1 ? 100 : 0 },
            indent: { left: 180 },
            children: [new TextRun({ text: ln.length ? ln : " ", font: MONO, size: 19, color: INK })],
          }));
        });
        break;
      }
      case "formula":
        out.push(new Paragraph({ spacing: { before: 60, after: 40 }, indent: { left: 360 }, children: parseInline(b.x, { font: MATH }) }));
        for (const l of b.legend || []) out.push(new Paragraph({ numbering: { reference: "bullets", level: 1 }, spacing: { after: 20 }, children: parseInline(l) }));
        break;
      case "img":
        out.push(new Paragraph({ spacing: { before: 60, after: 0 }, keepNext: true, children: [imageRun(ctx.baseDir, b)] }));
        { const c = captionPara(b, ctx.source); if (c) out.push(c); }
        break;
      case "imgs": {
        const kids = [];
        (b.images || []).forEach((im, i) => {
          if (i) kids.push(new TextRun({ text: "  " }));
          kids.push(imageRun(ctx.baseDir, im));
        });
        out.push(new Paragraph({ spacing: { before: 60, after: 0 }, keepNext: true, children: kids }));
        { const c = captionPara(b, ctx.source); if (c) out.push(c); }
        break;
      }
      case "placeholder": {
        const kids = [new TextRun({ text: "[Visual – ", font: FONT, size: 20, color: INK, bold: true })];
        kids.push(...parseInline(b.what || "image", { size: 20 }));
        const tsr = b.timestamp ? timestampRun(b.timestamp, ctx.source, 20) : null;
        if (tsr) { kids.push(new TextRun({ text: " – frame ", font: FONT, size: 20, color: INK })); kids.push(tsr); }
        if (b.search) {
          const q = encodeURIComponent(b.search);
          kids.push(new TextRun({ text: " – search ", font: FONT, size: 20, color: INK }));
          kids.push(new ExternalHyperlink({ link: `https://www.google.com/search?tbm=isch&q=${q}`, children: [new TextRun({ text: b.search, font: FONT, size: 20, color: LINK, underline: {} })] }));
        }
        kids.push(new TextRun({ text: "]", font: FONT, size: 20, color: INK, bold: true }));
        out.push(new Paragraph({ shading: { fill: "FBE5D6", type: ShadingType.CLEAR, color: "auto" }, spacing: { before: 60, after: 100 }, children: kids }));
        break;
      }
      case "note":
        out.push(new Paragraph({ spacing: { after: 60 }, children: parseInline(b.x, { color: GREY, size: 18 }) }));
        break;
      default:
        throw new Error(`unknown block type: ${b.t}`);
    }
  }
  return out;
}

function sourceLine(src) {
  if (!src) return [];
  const parts = [];
  if (src.title) parts.push(`**${src.title}**`);
  for (const k of ["author", "date", "length"]) if (src[k]) parts.push(src[k]);
  const kids = [new TextRun({ text: "Source – ", font: FONT, size: 18, color: GREY })];
  kids.push(...parseInline(parts.join(" – "), { color: GREY, size: 18 }));
  if (src.url) {
    kids.push(new TextRun({ text: " – ", font: FONT, size: 18, color: GREY }));
    kids.push(new ExternalHyperlink({ link: src.url, children: [new TextRun({ text: "link", font: FONT, size: 18, color: LINK, underline: {} })] }));
  }
  return [new Paragraph({ spacing: { after: 200 }, children: kids })];
}

function buildDoc(notes, sections, which, baseDir) {
  SHOW_HL = which === "kw" || !!(notes.style && notes.style.full_highlights);
  const ctx = { instance: 0, baseDir, source: notes.source };
  const children = [...sourceLine(notes.source)];
  for (const s of sections) {
    const blocks = which === "full" ? s.full : s.kw;
    if (!blocks || !blocks.length) continue;
    const head = which === "full" ? s.header : (s.kw_header || s.header);
    const hk = parseInline(head || "");
    const tsr = s.timestamp ? timestampRun(s.timestamp, notes.source) : null;
    if (tsr) { hk.push(new TextRun({ text: "  " })); hk.push(tsr); }
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: hk }));
    children.push(...renderBlocks(blocks, ctx));
  }
  const suffix = which === "full" ? "Full Notes" : "KW";
  return new Document({
    creator: "study-notes-maker",
    title: `${(notes.source && notes.source.title) || notes.topic} – ${suffix}`,
    styles: {
      default: {
        document: { run: { font: FONT, size: 22, color: INK } },
        heading1: { run: { font: FONT, size: 22, bold: true, color: INK },
          paragraph: { spacing: { before: 260, after: 80 }, keepNext: true } },
      },
    },
    numbering: {
      config: [
        { reference: "bullets", levels: [
          { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 500, hanging: 260 } } } },
          { level: 1, format: LevelFormat.BULLET, text: "◦", alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 1000, hanging: 260 } } } },
        ] },
        { reference: "numbers", levels: [
          { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 500, hanging: 340 } } } },
        ] },
      ],
    },
    sections: [{
      properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN_TB, bottom: MARGIN_TB, left: MARGIN_LR, right: MARGIN_LR } } },
      children,
    }],
  });
}

function loadSections(notes, baseDir) {
  const secs = [...(notes.sections || [])];
  for (const f of notes.section_files || []) {
    const data = JSON.parse(fs.readFileSync(path.resolve(baseDir, f), "utf8"));
    secs.push(...(Array.isArray(data) ? data : data.sections || []));
  }
  return secs;
}

async function main() {
  const [notesPath, outDir] = process.argv.slice(2);
  if (!notesPath || !outDir) {
    console.error("usage: node build_notes.js <notes.json> <outdir>");
    process.exit(2);
  }
  const notes = JSON.parse(fs.readFileSync(notesPath, "utf8"));
  const page = PAGES[String(notes.page || "A4").toUpperCase()] || PAGES.A4;
  [PAGE_W, PAGE_H] = page;
  CONTENT_W = PAGE_W - 2 * MARGIN_LR;
  const baseDir = path.dirname(path.resolve(notesPath));
  const sections = loadSections(notes, baseDir);
  const topic = (notes.topic || "Notes").replace(/[^A-Za-z0-9_]+/g, "_");
  fs.mkdirSync(outDir, { recursive: true });
  for (const which of ["full", "kw"]) {
    const doc = buildDoc(notes, sections, which, baseDir);
    const file = path.join(outDir, `${topic}_${which === "full" ? "Full" : "KW"}.docx`);
    fs.writeFileSync(file, await Packer.toBuffer(doc));
    console.log("wrote", file);
  }
}

main().catch((e) => { console.error("ERROR:", e.message); process.exit(1); });

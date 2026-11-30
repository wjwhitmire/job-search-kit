const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, TabStopType, BorderStyle,
  LevelFormat, Table, TableRow, TableCell, WidthType,
} = require('docx');

const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = process.argv[3];

const FONT = 'Calibri';
const NAVY = '1F3864';
const PAGE_W = 12240, MARGIN_X = 820, TEXT_W = PAGE_W - 2 * MARGIN_X;
const BODY = spec.bodySize || 19;

const run = (text, o = {}) => new TextRun({ text, font: FONT, size: o.size || BODY, bold: o.bold, italics: o.italics, color: o.color });

const richRuns = (text) => {
  if (text.startsWith('**')) {
    const end = text.indexOf('**', 2);
    return [run(text.slice(2, end), { bold: true }), run(text.slice(end + 2))];
  }
  return [run(text)];
};

const bullet = (text, ref = 'b', keep = false) => new Paragraph({
  keepNext: keep, keepLines: true,
  numbering: { reference: ref, level: 0 },
  spacing: { before: 0, after: 20, line: 250 },
  children: richRuns(text),
});

const section = (title, pb) => new Paragraph({
  keepNext: true,
  pageBreakBefore: !!pb,
  spacing: { before: pb ? 0 : 140, after: 50 },
  border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: NAVY, space: 1 } },
  children: [run(title, { bold: true, size: 22, color: NAVY })],
});

const twoSide = (left, right, o = {}) => new Paragraph({
  keepNext: true, pageBreakBefore: !!o.pageBreakBefore,
  spacing: { before: o.before || 0, after: 10 },
  tabStops: [{ type: TabStopType.RIGHT, position: TEXT_W }],
  children: [run(left, { bold: o.bold, italics: o.italics }), run('\t' + right, { bold: o.rightBold })],
});

const children = [];
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 20 },
  children: [run(spec.name, { bold: true, size: 40, color: NAVY })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 20 },
  children: [run(spec.contact, { size: 17 })] }));
children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
  children: [run(spec.banner, { bold: true, size: 20, color: NAVY })] }));
if (spec.roleLine) children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40, after: 0 },
  children: [run(spec.roleLine, { size: 18 })] }));

const noBorder = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const noBorders = { top: noBorder, bottom: noBorder, left: noBorder, right: noBorder, insideHorizontal: noBorder, insideVertical: noBorder };

for (const s of spec.sections) {
  children.push(section(s.title, s.pageBreakBefore === true || (s.pageBreakBefore === undefined && s.title === spec.pageBreakBeforeSection)));
  if (s.paragraph) {
    children.push(new Paragraph({ spacing: { after: 0, line: 250 }, children: [run(s.paragraph)] }));
  }
  if (s.columns) {
    const half = Math.floor(TEXT_W / 2);
    const cell = (items) => new TableCell({
      width: { size: half, type: WidthType.DXA }, borders: noBorders,
      margins: { top: 0, bottom: 0, left: 0, right: 80 },
      children: items.map((t) => bullet(t)),
    });
    children.push(new Table({
      width: { size: half * 2, type: WidthType.DXA }, columnWidths: [half, half], borders: noBorders,
      rows: [new TableRow({ children: [cell(s.columns[0]), cell(s.columns[1])] })],
    }));
  }
  if (s.entries) {
    s.entries.forEach((e, i) => {
      children.push(twoSide(e.org, e.location, { bold: true, before: i === 0 ? 20 : 80, pageBreakBefore: e.pageBreakBefore }));
      const small = e.roles.reduce((n, r) => n + r.bullets.length, 0) <= 4;
      e.roles.forEach((r, j) => {
        if (r.sub) {
          children.push(new Paragraph({ keepNext: true, spacing: { before: 60, after: 10 },
            children: [run(r.title, { bold: true, color: NAVY })] }));
        } else {
          children.push(twoSide(r.title, r.dates, { italics: true, before: j === 0 || r.pageBreakBefore === true ? 0 : 50, pageBreakBefore: r.pageBreakBefore === true }));
        }
        r.bullets.forEach((b, k) => children.push(bullet(b, 'b', small && !(j === e.roles.length - 1 && k === r.bullets.length - 1))));
      });
    });
  }
  if (s.bullets) s.bullets.forEach((b) => children.push(bullet(b)));
  if (s.lines) s.lines.forEach((l) => children.push(new Paragraph({ spacing: { after: 20 }, children: richRuns(l) })));
}

const doc = new Document({
  creator: spec.name_plain, lastModifiedBy: spec.name_plain,
  title: spec.docTitle, subject: spec.docSubject, description: '',
  styles: { default: { document: { run: { font: FONT, size: BODY } } } },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•',
    alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 220, hanging: 180 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 15840 },
      margin: { top: 640, bottom: 640, left: MARGIN_X, right: MARGIN_X } } },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => fs.writeFileSync(out, buf));

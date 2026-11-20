#!/usr/bin/env python3
# Turns the LaTeX report into a Word file (lab2_report.docx) that the students can edit by hand: the text of sections/*.tex
# through pandoc, the numbers of the sections, tables and figures from main.aux (so compile main.tex first), the cover page
# of the team's first report, the plots as PNG and the code of the appendix as images. LibreOffice renders the file once,
# to find the page of every heading for the table of contents. Needs pandoc, LibreOffice, pdftotext, Pygments, Pillow and the
# DejaVu and Liberation fonts.
#   python3 make_docx.py <first report.docx> <work folder>
import html
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import BashLexer, CppLexer
from pygments.token import Comment, Keyword

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIRST, WORK = sys.argv[1], sys.argv[2]
OUT = os.path.join(HERE, 'lab2_report.docx')
SECTIONS = ['intro', 'q1', 'q2', 'q3', 'q4', 'conclusions', 'appendix']
TEXT_WIDTH = 11906 - 2 * 1800            # twips: A4 with the margins of the first report (14.65 cm)
FIGURE_WIDTH = '14.6cm'
os.makedirs(WORK, exist_ok=True)

# ---------------------------------------------------------------- numbers of the LaTeX labels
labels = dict(re.findall(r'\\newlabel\{([^}]+)\}\{\{([^}]*)\}', open(os.path.join(HERE, 'main.aux'), encoding='utf-8').read()))
labels = {k: re.sub(r'\\Greeknumeral \{(\d)', lambda m: 'ΑΒΓΔ'[int(m.group(1)) - 1], v) for k, v in labels.items()}  # appendix Α


def braced(s, i):
    """The text inside the braces that open at s[i], and the index after the closing brace."""
    depth, j = 0, i
    while True:
        if s[j] == '{':
            depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1


def unwrap(s, command):
    """\\command{a}{b}{c} -> c (for \\resizebox{\\textwidth}{!}{...})."""
    while command in s:
        i = s.index(command)
        j = i + len(command)
        _, j = braced(s, j)
        _, j = braced(s, j)
        inner, j = braced(s, j)
        s = s[:i] + inner + s[j:]
    return s


def texttt_dashes(s):
    """Inside \\texttt, -- stays two hyphens (as in the typewriter font of the PDF) and does not become an en dash."""
    out, pos = '', 0
    for m in re.finditer(r'\\texttt\{', s):
        if m.start() >= pos:
            inner, end = braced(s, m.end() - 1)
            out += s[pos:m.end()] + inner.replace('--', '-{}-') + '}'
            pos = end
    return out + s[pos:]


# ---------------------------------------------------------------- the code of the appendix as images
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf'
FONTS = {style: ImageFont.truetype(MONO % style, 30) for style in ('', '-Bold')}
WRAP, ROWS, LINE, PAD = 86, 66, 38, 16   # characters per row, rows per image, pixels per row, margin in pixels


def code_images(path, language):
    """PNG images of a source file, as the listings of the PDF: numbered lines, keywords in bold and comments in grey.
    A line longer than WRAP characters breaks at a space and continues on the next row, indented a little more than the line
    (as breaklines does in the PDF). All images have the same width, so the same letter size, and a file is cut into equal parts."""
    text = open(os.path.join(HERE, path), encoding='utf-8').read().expandtabs(4)
    lines, line = [], []                                    # a line is a list of (character, colour, font)
    for kind, value in lex(text, CppLexer() if language == 'C++' else BashLexer()):
        if kind in Comment.Preproc or kind in Keyword:
            colour, font = '#000000', '-Bold'
        elif kind in Comment and kind not in Comment.PreprocFile:
            colour, font = '#808080', ''
        else:
            colour, font = '#000000', ''
        for c in value:
            if c == '\n':
                lines.append(line)
                line = []
            else:
                line.append((c, colour, font))
    rows = []                                               # (line number or None, characters)
    for number, line in enumerate(lines, 1):
        lead = next((k for k, c in enumerate(line) if c[0] != ' '), 0) + 4      # the indent of the rows that continue it
        room, indent = WRAP, []
        while True:
            cut = len(line) if len(line) <= room else next((k for k in range(room, room // 2, -1) if line[k][0] == ' '), room)
            rows.append((None if indent else number, indent + line[:cut]))
            line = line[cut:]
            while line and line[0][0] == ' ':
                line = line[1:]
            if not line:
                break
            room, indent = WRAP - lead, [(' ', '', '')] * lead
    width = FONTS[''].getlength('M')
    size = -(-len(rows) // -(-len(rows) // ROWS))                                   # equal parts of at most ROWS rows
    images = []
    for start in range(0, len(rows), size):
        part = rows[start:start + size]
        image = Image.new('RGB', (int(2 * PAD + (5.5 + WRAP) * width), 2 * PAD + len(part) * LINE), 'white')
        draw = ImageDraw.Draw(image)
        draw.rectangle([PAD + 4.3 * width, PAD // 2, image.width - PAD // 2, image.height - PAD // 2], outline='#b0b0b0', width=2)
        for i, (number, characters) in enumerate(part):
            y = PAD + i * LINE
            if number:
                draw.text((PAD + (3.6 - len(str(number))) * width, y), str(number), font=FONTS[''], fill='#999999')
            for j, (c, colour, font) in enumerate(characters):
                if c != ' ':
                    draw.text((PAD + (5 + j) * width, y), c, font=FONTS[font], fill=colour)
        name = os.path.join(WORK, 'code_%s_%d.png' % (os.path.basename(path).replace('.', '_'), start // size))
        image.save(name)
        images.append(name)
    return images


# ---------------------------------------------------------------- LaTeX that pandoc understands
def convert(s, section_number):
    s = re.sub(r'(?m)^\s*%.*$', '', s)                                    # comment lines
    s = re.sub(r'\\addcontentsline\{[^}]*\}\{[^}]*\}\{[^}]*\}', '', s)
    s = re.sub(r'\\datatable\{([^}]+)\}', lambda m: open(os.path.join(ROOT, 'runs/R07_analysis/tex', m.group(1) + '.tex'),
                                                      encoding='utf-8').read(), s)
    s = unwrap(s, '\\resizebox')
    s = re.sub(r'\\lect\{([^}]+)\}', r'(διαφ.~\1)', s)
    s = texttt_dashes(s.replace('\\code{', '\\texttt{'))
    s = re.sub(r'\\paragraph\{', r'\\textbf{', s)                       # run-in bold, as in the PDF
    for drop in ('\\footnotesize', '\\small', '\\centering', '\\addlinespace', '\\appendix'):
        s = s.replace(drop, '')
    s = re.sub(r'\\setlength\{[^}]*\}\{[^}]*\}', '', s)
    s = re.sub(r'\$([^$]*\\mathtt[^$]*)\$', lambda m: m.group(1).replace('\\mathtt{', '\\texttt{').replace(' - ', ' − '), s)  # names, as text
    s = s.replace('$\\checkmark$', '✓').replace('\\checkmark{}', '✓').replace('$^\\dagger$', '†')
    s = re.sub(r'L\{([0-9.]+cm)\}', r'p{\1}', s)
    s = re.sub(r'\\ref\{([^}]+)\}', lambda m: labels[m.group(1)], s)

    def caption(env, word):                                             # «Πίνακας 2. …» / «Σχήμα 1. …», as in the PDF
        nonlocal s
        out, pos = '', 0
        for m in re.finditer(r'\\begin\{%s\}.*?\\end\{%s\}' % (env, env), s, re.S):
            block = m.group(0)
            label = re.search(r'\\label\{([^}]+)\}', block).group(1)
            i = block.index('\\caption{')
            text, j = braced(block, i + len('\\caption'))
            block = block[:i] + '\\caption{' + f'{word} {labels[label]}. ' + text + '}' + block[j:]
            out += s[pos:m.start()] + block
            pos = m.end()
        s = out + s[pos:]
    caption('table', 'Πίνακας')
    caption('figure', 'Σχήμα')
    s = re.sub(r'\\includegraphics\[[^]]*\]\{([^}.]+)\.pdf\}',
               lambda m: '\\includegraphics[width=%s]{%s}' % (FIGURE_WIDTH, os.path.join(ROOT, 'runs/R07_analysis', m.group(1) + '.png')), s)
    s = re.sub(r'\\label\{[^}]+\}', '', s)
    # headings: «ΖΗΤΟΥΜΕΝΟ 1ο — …» as in the first report, and «1.1 …» as numbered in the PDF
    s = re.sub(r'\\section\{Ζητούμενο (\d) — ([^}]*)\}',
               lambda m: '\\section*{ΖΗΤΟΥΜΕΝΟ %s\\textsuperscript{ο} — %s}' % (m.group(1), m.group(2)), s)
    s = re.sub(r'\\section\{([^}]*)\}', r'\\section*{ΠΑΡΑΡΤΗΜΑ Α — \1}', s)          # the only other numbered section
    count = 0

    def sub(m):
        nonlocal count
        count += 1
        return '\\subsection*{%d.%d %s}' % (section_number, count, m.group(1))
    s = re.sub(r'\\subsection\{((?:[^{}]|\{[^{}]*\})*)\}', sub, s)
    s = re.sub(r'\\lstinputlisting\[language=([^]]+)\]\{([^}]+)\}', lambda m: '\n\n'.join(
        '\\includegraphics[width=%s]{%s}' % (FIGURE_WIDTH, p) for p in code_images(m.group(2), m.group(1))), s)
    return s


body = ''
for number, name in enumerate(SECTIONS):
    body += convert(open(os.path.join(HERE, 'sections', name + '.tex'), encoding='utf-8').read(), number) + '\n\n'
tex = os.path.join(WORK, 'body.tex')
open(tex, 'w', encoding='utf-8').write('\\begin{document}\n' + body + '\n\\end{document}\n')

# ---------------------------------------------------------------- pandoc, with the code in black, keywords bold, comments grey
theme = json.loads(subprocess.run(['pandoc', '--print-highlight-style', 'monochrome'], capture_output=True, check=True).stdout)
for token in ('Comment', 'CommentVar', 'Documentation', 'Annotation', 'Information'):
    theme['text-styles'][token].update({'text-color': '#808080', 'italic': False})
theme['text-styles']['DataType']['underline'] = False
open(os.path.join(WORK, 'code.theme'), 'w').write(json.dumps(theme))
plain = os.path.join(WORK, 'plain.docx')
subprocess.run(['pandoc', tex, '-f', 'latex', '-t', 'docx', '--toc', '-M', 'toc-title=Περιεχόμενα', '-M', 'lang=el-GR',
                '--highlight-style', os.path.join(WORK, 'code.theme'), '-o', plain], check=True, cwd=HERE)
UNPACKED = os.path.join(WORK, 'out')
shutil.rmtree(UNPACKED, ignore_errors=True)
zipfile.ZipFile(plain).extractall(UNPACKED)


def edit(part, change):
    path = os.path.join(UNPACKED, part)
    text = change(open(path, encoding='utf-8').read())
    open(path, 'w', encoding='utf-8').write(text)


# ---------------------------------------------------------------- styles with the look of the first report
ARIAL = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:eastAsia="Arial" w:cs="Arial" />'
BLACK = '<w:color w:val="000000" />'
TABLE_STYLE = (
    '<w:style w:type="table" w:default="1" w:styleId="Table"><w:name w:val="Table" /><w:basedOn w:val="TableNormal" />'
    '<w:qFormat /><w:rPr><w:sz w:val="18" /><w:szCs w:val="18" /></w:rPr><w:tblPr><w:tblInd w:w="0" w:type="dxa" />'
    '<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000" />'
    '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000" /></w:tblBorders>'
    '<w:tblCellMar><w:left w:w="108" w:type="dxa" /><w:right w:w="108" w:type="dxa" /></w:tblCellMar></w:tblPr>'
    '<w:tblStylePr w:type="firstRow"><w:tcPr><w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000" />'
    '</w:tcBorders><w:vAlign w:val="bottom" /></w:tcPr></w:tblStylePr></w:style>')
TOC_STYLES = ''.join(
    '<w:style w:type="paragraph" w:styleId="TOC%d"><w:name w:val="toc %d" /><w:basedOn w:val="Normal" /><w:next w:val="Normal" />'
    '<w:uiPriority w:val="39" /><w:unhideWhenUsed /><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="%d" /></w:tabs>'
    '<w:spacing w:before="%d" w:after="40" /><w:ind w:left="%d" /></w:pPr>%s</w:style>' % (level, level, TEXT_WIDTH, before, indent, rpr)
    for level, before, indent, rpr in ((1, 120, 0, '<w:rPr><w:b /><w:bCs /></w:rPr>'), (2, 0, 360, '')))


def restyle(styles):
    def set_style(style_id, ppr, rpr):
        nonlocal styles
        m = re.search(r'(<w:style [^>]*w:styleId="%s".*?)(</w:style>)' % style_id, styles, re.S)
        block = re.sub(r'<w:rPr>.*?</w:rPr>', '', re.sub(r'<w:pPr>.*?</w:pPr>', '', m.group(1), flags=re.S), flags=re.S)
        styles = styles[:m.start()] + block + (f'<w:pPr>{ppr}</w:pPr>' if ppr else '') + (f'<w:rPr>{rpr}</w:rPr>' if rpr else '') \
            + m.group(2) + styles[m.end():]
    m = re.search(r'<w:docDefaults>.*?</w:docDefaults>', styles, re.S)
    defaults = re.sub(r'<w:rFonts [^>]*/>', ARIAL, m.group(0), count=1)
    defaults = re.sub(r'<w:lang [^>]*/>', '<w:lang w:val="el-GR" w:eastAsia="en-US" w:bidi="ar-SA" />', defaults, count=1)
    styles = styles[:m.start()] + defaults + styles[m.end():]
    styles = styles.replace('/>&gt;', '/>')                                       # a stray character of pandoc's styles
    styles = re.sub(r'(<w:jc [^>]*/>)(\s*)(<w:spacing [^>]*/>)', r'\3\2\1', styles)  # the order that the schema asks for
    set_style('BodyText', '<w:spacing w:before="0" w:after="160" w:line="276" w:lineRule="auto" /><w:jc w:val="both" />', '')
    set_style('Compact', '<w:spacing w:before="20" w:after="20" />', '')
    set_style('Heading1', '<w:keepNext /><w:keepLines /><w:spacing w:before="360" w:after="240" /><w:jc w:val="center" />'
              '<w:outlineLvl w:val="0" />', ARIAL + '<w:b /><w:bCs /><w:u w:val="single" /><w:sz w:val="32" /><w:szCs w:val="32" />' + BLACK)
    set_style('Heading2', '<w:keepNext /><w:keepLines /><w:spacing w:before="240" w:after="120" /><w:outlineLvl w:val="1" />',
              ARIAL + '<w:b /><w:bCs /><w:sz w:val="26" /><w:szCs w:val="26" />' + BLACK)
    set_style('Heading3', '<w:keepNext /><w:keepLines /><w:spacing w:before="200" w:after="100" /><w:outlineLvl w:val="2" />',
              ARIAL + '<w:b /><w:bCs /><w:sz w:val="24" /><w:szCs w:val="24" />' + BLACK)
    set_style('Caption', '<w:spacing w:before="60" w:after="160" /><w:jc w:val="center" />', '<w:i /><w:sz w:val="20" /><w:szCs w:val="20" />')
    set_style('TOCHeading', '<w:keepNext /><w:pageBreakBefore /><w:spacing w:before="0" w:after="240" /><w:jc w:val="center" />',
              ARIAL + '<w:b /><w:bCs /><w:sz w:val="32" /><w:szCs w:val="32" />' + BLACK)
    set_style('SourceCode', '<w:wordWrap w:val="off" /><w:spacing w:before="60" w:after="160" />', '<w:sz w:val="17" /><w:szCs w:val="17" />')
    set_style('VerbatimChar', '', '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" />')       # the size of the paragraph
    styles = re.sub(r'<w:style [^>]*w:styleId="Table".*?</w:style>', TABLE_STYLE, styles, count=1, flags=re.S)
    assert 'w:styleId="TOC1"' not in styles
    return styles.replace('</w:styles>', TOC_STYLES + '</w:styles>')


edit('word/styles.xml', restyle)
edit('word/numbering.xml', lambda s: re.sub(r'<w:nsid w:val="(\w+)"', lambda m: '<w:nsid w:val="%s"' % m.group(1).zfill(8), s))


def settings(s):                                       # pandoc's settings, in the order of the schema
    root = re.search(r'<w:settings [^>]*>', s).group(0)
    keep = ''.join(re.search(pattern, s, re.S).group(0) for pattern in (r'<w:footnotePr>.*?</w:footnotePr>', r'<m:mathPr>.*?</m:mathPr>'))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + root + '<w:zoom w:percent="100" /><w:defaultTabStop w:val="720" />'
            '<w:characterSpacingControl w:val="doNotCompress" />' + keep + '</w:settings>')


edit('word/settings.xml', settings)


# ---------------------------------------------------------------- tables: each column as wide as its text, as LaTeX does
TEXT = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 180)   # Arial's sizes; at 9 pt
CODE = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf', 180)  # a pixel is a twip


def text_width(paragraph):
    """Twips that the text of a table cell needs on one line, measured in bold (a little wider than needed)."""
    width = 0
    for run in re.findall(r'<w:r>.*?</w:r>', paragraph, re.S):
        text = html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', run)))
        width += (CODE if 'VerbatimChar' in run else TEXT).getlength(text)
    return width


def fit(widths, total):
    """Narrows the widest columns until the table fits the text width (their text then wraps, as in a p column)."""
    cap = max(widths)
    while sum(min(w, cap) for w in widths) > total:
        cap -= 20
    return [min(w, cap) for w in widths]


def span(cell):
    m = re.search(r'<w:gridSpan w:val="(\d+)"', cell)
    return int(m.group(1)) if m else 1


def table_widths(table):
    rows = re.findall(r'<w:tr>.*?</w:tr>', table, re.S)
    need = [0] * len(re.findall(r'<w:gridCol ', table))
    for row in rows:
        column = 0
        for cell in re.findall(r'<w:tc>.*?</w:tc>', row, re.S):
            if span(cell) == 1:
                for paragraph in re.findall(r'<w:p>.*?</w:p>', cell, re.S):
                    need[column] = max(need[column], int(text_width(paragraph)) + 216 + 80)   # + the margins of the cell
            column += span(cell)
    widths = fit(need, TEXT_WIDTH)

    def row_widths(r):
        column = 0

        def cell_width(c):
            nonlocal column
            tcw = '<w:tcW w:w="%d" w:type="dxa" />' % sum(widths[column:column + span(c.group(0))])
            column += span(c.group(0))
            return re.sub(r'^<w:tc>(?:<w:tcPr />|<w:tcPr>)?', '<w:tc><w:tcPr>' + tcw + ('' if c.group(0).startswith('<w:tc><w:tcPr>') else '</w:tcPr>'),
                          c.group(0))
        return re.sub(r'<w:tc>.*?</w:tc>', cell_width, r.group(0), flags=re.S)
    table = re.sub(r'<w:tr>.*?</w:tr>', row_widths, table, flags=re.S)
    table = re.sub(r'<w:tblGrid>.*?</w:tblGrid>', '<w:tblGrid>' + ''.join('<w:gridCol w:w="%d" />' % w for w in widths) + '</w:tblGrid>',
                   table, flags=re.S)
    table = re.sub(r'<w:tblW [^>]*/>', '<w:tblW w:w="%d" w:type="dxa" />' % sum(widths), table, count=1)
    return table.replace('<w:tblLook ', '<w:tblLayout w:type="fixed" /><w:tblLook ', 1)


# ---------------------------------------------------------------- the document: cover, contents, body, page numbers
doc = open(os.path.join(UNPACKED, 'word/document.xml'), encoding='utf-8').read()
doc = re.sub(r'(<m:sty [^>]*/>)(<m:scr [^>]*/>)', r'\2\1', doc)                 # pandoc's order -> the order of the schema
doc = re.sub(r'(<m:endChr [^>]*/>)(<m:sepChr [^>]*/>)', r'\2\1', doc)
doc = re.sub(r'(<w:tblLook [^>]*/>)(<w:jc [^>]*/>)', r'\2\1', doc)
doc = re.sub(r'<w:tbl>(?:(?!</w:tbl>).)*?<w:tblStyle w:val="Table" />.*?</w:tbl>', lambda m: table_widths(m.group(0)), doc, flags=re.S)

headings = []                                          # (level, bookmark, runs, text) of every heading, for the contents


def mark(m):
    level, runs = m.group(1), m.group(2)
    n = len(headings) + 1
    text = html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', runs)))
    headings.append((level, f'_Toc{n}', runs, text))
    return (f'<w:p><w:pPr><w:pStyle w:val="Heading{level}" /></w:pPr><w:bookmarkStart w:id="{9000 + n}" w:name="_Toc{n}" />'
            f'{runs}<w:bookmarkEnd w:id="{9000 + n}" /></w:p>')


doc = re.sub(r'<w:p><w:pPr><w:pStyle w:val="Heading([12])" /></w:pPr>(.*?)</w:p>', mark, doc)
doc = doc.replace('<w:pStyle w:val="Heading1" /></w:pPr>', '<w:pStyle w:val="Heading1" /><w:pageBreakBefore /></w:pPr>', 1)
field = doc.index('<w:fldChar w:fldCharType="begin" w:dirty="true" />')            # pandoc's empty table of contents
doc = doc[:doc.rindex('<w:p>', 0, field)] + '@@TOC@@' + doc[doc.index('</w:p>', field) + len('</w:p>'):]

first = zipfile.ZipFile(FIRST)
first_doc = first.read('word/document.xml').decode('utf-8')
cover = first_doc[first_doc.index('<w:body>') + len('<w:body>'):first_doc.rfind('<w:p ', 0, first_doc.index('ΖΗΤΟΥΜΕΝΟ'))]
cover = re.sub(r'<a:extLst>.*?</a:extLst>', '', cover, flags=re.S)        # Office extensions (a14), not needed
cover = re.sub(r'<w14:[^>]*/>', '', cover)
cover = re.sub(r' (?:w14|wp14):\w+="[^"]*"', '', cover)
cover = re.sub(r' w:rsid\w*="[^"]*"', '', cover)
cover = re.sub(r'<w:bookmark(?:Start|End) [^>]*/>', '', cover)
one = cover.rindex('<w:t>1</w:t>', 0, cover.index('ΕΡΓΑΣΤΗΡΙΑΚΗ'))
cover = cover[:one] + '<w:t>2</w:t>' + cover[one + len('<w:t>1</w:t>'):]
cover = cover.replace('LOOP TRANSFORMATIONS &amp; DESIGN SPACE EXPLORATION', 'DYNAMIC DATA TYPE REFINEMENT &amp; DYNAMIC MEMORY MANAGEMENT')
parts = re.findall(r'<w:tbl>.*?</w:tbl>|<w:p[ >].*?</w:p>', cover, re.S)          # the table with the logo and the paragraphs
assert not re.sub(r'<w:tbl>.*?</w:tbl>|<w:p[ >].*?</w:p>', '', cover, flags=re.S).strip()
texts = [''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', p)) for p in parts]
for word, empty in (('MANAGEMENT', 1), ('ΟΜΑΔΑ', 2)):     # the subtitle takes one more line than in the first report,
    i = next(k for k, t in enumerate(texts) if word in t) + 1     # so a few empty lines go, to keep the year on the cover
    assert texts[i:i + empty] == [''] * empty
    del parts[i:i + empty], texts[i:i + empty]
cover = ''.join(parts)
logo_id = re.search(r'r:embed="([^"]+)"', cover).group(1)
logo = re.search(r'Id="%s"[^>]*Target="([^"]+)"' % logo_id, first.read('word/_rels/document.xml.rels').decode('utf-8')).group(1)
cover = cover.replace(f'r:embed="{logo_id}"', 'r:embed="rIdCoverLogo"')
body_start = doc.index('<w:body>') + len('<w:body>')
doc = doc[:body_start] + cover + doc[body_start:]
doc = re.sub(r'<w:sectPr ?/>$|<w:sectPr>.*?</w:sectPr>', '', doc[:doc.index('</w:body>')]) + (   # A4, page number but not on the cover
    '<w:sectPr><w:footerReference w:type="default" r:id="rIdPageNumber" /><w:pgSz w:w="11906" w:h="16838" />'
    '<w:pgMar w:top="1440" w:right="1800" w:bottom="1440" w:left="1800" w:header="708" w:footer="708" w:gutter="0" />'
    '<w:cols w:space="708" /><w:titlePg /><w:docGrid w:linePitch="360" /></w:sectPr>') + doc[doc.index('</w:body>'):]

open(os.path.join(UNPACKED, 'word/media/cover_logo.png'), 'wb').write(first.read('word/' + logo))
open(os.path.join(UNPACKED, 'word/footer1.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:p><w:pPr><w:jc w:val="center" /></w:pPr><w:r><w:fldChar w:fldCharType="begin" /></w:r><w:r><w:instrText xml:space="preserve"> PAGE '
    '</w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate" /></w:r><w:r><w:t>2</w:t></w:r><w:r><w:fldChar w:fldCharType="end" />'
    '</w:r></w:p></w:ftr>')
RELATIONSHIP = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
edit('word/_rels/document.xml.rels', lambda s: s.replace('</Relationships>',
     f'<Relationship Id="rIdCoverLogo" Type="{RELATIONSHIP}image" Target="media/cover_logo.png" />'
     f'<Relationship Id="rIdPageNumber" Type="{RELATIONSHIP}footer" Target="footer1.xml" /></Relationships>'))
edit('[Content_Types].xml', lambda s: (s if 'Extension="png"' in s else s.replace('<Default ', '<Default Extension="png" ContentType="image/png" /><Default ', 1))
     .replace('</Types>', '<Override PartName="/word/footer1.xml" '
              'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml" /></Types>'))


def contents(pages):
    """The table of contents as Word writes it: a TOC field whose result is one hyperlink per heading."""
    out = []
    for k, (level, bookmark, runs, _) in enumerate(headings):
        start = ('<w:r><w:fldChar w:fldCharType="begin" w:dirty="true" /></w:r><w:r><w:instrText xml:space="preserve">'
                 'TOC \\o &quot;1-3&quot; \\h \\z \\u</w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate" /></w:r>') if k == 0 else ''
        end = '<w:r><w:fldChar w:fldCharType="end" /></w:r>' if k == len(headings) - 1 else ''
        out.append(f'<w:p><w:pPr><w:pStyle w:val="TOC{level}" /></w:pPr>{start}<w:hyperlink w:anchor="{bookmark}" w:history="1">'
                   f'{runs}<w:r><w:tab /></w:r><w:r><w:t>{pages[k] if pages else ""}</w:t></w:r></w:hyperlink>{end}</w:p>')
    return ''.join(out)


def package(pages):
    open(os.path.join(UNPACKED, 'word/document.xml'), 'w', encoding='utf-8').write(doc.replace('@@TOC@@', contents(pages)))
    if os.path.exists(OUT):
        os.remove(OUT)
    files = [os.path.relpath(os.path.join(folder, f), UNPACKED) for folder, _, names in os.walk(UNPACKED) for f in names]
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(files, key=lambda f: f != '[Content_Types].xml'):
            z.write(os.path.join(UNPACKED, f), f)


def heading_pages():
    """The page of every heading in a LibreOffice rendering of the file (the contents fit in one page either way)."""
    subprocess.run(['soffice', '--headless', '-env:UserInstallation=file://' + os.path.join(WORK, 'lo'), '--convert-to', 'pdf',
                    '--outdir', WORK, OUT], check=True, capture_output=True)
    pdf = os.path.join(WORK, os.path.basename(OUT).replace('.docx', '.pdf'))
    pages = [re.sub(r'\s', '', p) for p in subprocess.run(['pdftotext', pdf, '-'], capture_output=True, text=True, check=True).stdout.split('\f')]
    page = next(k for k, p in enumerate(pages) if 'Περιεχόμενα' in p) + 1    # the text starts after the contents
    numbers = []
    for _, _, _, text in headings:
        key = re.sub(r'\s', '', text)[:30]
        while key not in pages[page]:
            page += 1
        numbers.append(page + 1)
    return numbers


package(None)
package(heading_pages())
print('written', OUT)

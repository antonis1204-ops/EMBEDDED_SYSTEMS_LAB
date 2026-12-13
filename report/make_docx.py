#!/usr/bin/env python3
# Turns the LaTeX report into a Word file (lab5_report.docx) that the students can edit by hand: the text of sections/*.tex
# through pandoc, the numbers of the tables and figures in the order they appear (no main.aux needed) and the cover page of
# the team's report of the 4th exercise, with the number and the title of this one. LibreOffice renders the file once, to
# find the page of every heading for the table of contents. Needs pandoc, LibreOffice, pdftotext, Pillow and the Liberation
# fonts, and figures/pareto.png from pareto.py. A copy of the make_docx.py of the 4th report
# (material/samples/lab4_report/), with these changes.
#   python3 make_docx.py <work folder>
import html
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(HERE, '..', 'material', 'samples', 'lab4_report', 'lab4_report.docx')   # its cover has the Z6 fixes
WORK = sys.argv[1]
OUT = os.path.join(HERE, 'lab5_report.docx')
SECTIONS = ['intro', 'q1', 'q2', 'q3', 'q4', 'deliverables']
NUMBER, TITLE = '5', 'HIGH LEVEL SYNTHESIS RS'
LETTERS = 'ΑΒΓΔ'                         # the parts of question 1, as in the handout
TEXT_WIDTH = 11906 - 2 * 1800            # twips: A4 with the margins of the first report (14.65 cm)
os.makedirs(WORK, exist_ok=True)

# ---------------------------------------------------------------- numbers of the tables and figures, in order
labels = {}
for env in ('table', 'figure'):
    n = 0
    for name in SECTIONS:
        for block in re.findall(r'\\begin\{%s\}.*?\\end\{%s\}' % (env, env), open(os.path.join(HERE, 'sections', name + '.tex'),
                                                                             encoding='utf-8').read(), re.S):
            n += 1
            labels[re.search(r'\\label\{([^}]+)\}', block).group(1)] = str(n)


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


# ---------------------------------------------------------------- LaTeX that pandoc understands
def convert(s, section_number):
    s = re.sub(r'(?m)^\s*%.*$', '', s)                                    # comment lines
    s = re.sub(r'\\addcontentsline\{[^}]*\}\{[^}]*\}\{[^}]*\}', '', s)
    s = unwrap(s, '\\resizebox')
    s = texttt_dashes(s.replace('\\code{', '\\texttt{'))
    s = re.sub(r'\\paragraph\{', r'\\textbf{', s)                       # run-in bold, as in the PDF
    for drop in ('\\footnotesize', '\\small', '\\centering', '\\addlinespace', '\\allowbreak'):
        s = s.replace(drop, '')
    s = re.sub(r'\\shortstack\{([^}]*)\}', lambda m: m.group(1).replace('\\\\', ' '), s)      # a header in two lines, in one
    s = s.replace('\\quad ', '~~~~')                                       # the indent of the inner loops (pandoc drops \quad)
    s = s.replace('figures/pareto.pdf', 'figures/pareto.png')              # Word does not show a PDF
    s = re.sub(r'\\setlength\{[^}]*\}\{[^}]*\}', '', s)
    s = re.sub(r'\\needspace\{[^}]*\}', '', s)                         # a page break of the PDF only
    s = re.sub(r'[ \t]*\\newpage[^\n]*\n', '', s)                     # page breaks of the PDF only
    s = s.replace('\\FloatBarrier', '')                                   # where the floats of the PDF go
    s = re.sub(r'\$([^$]*\\mathtt[^$]*)\$', lambda m: m.group(1).replace('\\mathtt{', '\\texttt{').replace(' - ', ' − '), s)  # names, as text
    def math_as_text(m):                                                # $2^9 = 512 < 800$ as text with superscripts: the
        t = m.group(1).replace('\\times', '×').replace('{,}', ',')      # equations of Word (OMML) do not show in LibreOffice
        return re.sub(r'\^\{([^}]*)\}|\^(\w)', lambda e: '\\textsuperscript{%s}' % (e.group(1) or e.group(2)).replace('-', '−'), t)
    s = re.sub(r'\$([^$]*)\$', math_as_text, s)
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
    s = re.sub(r'\\label\{[^}]+\}', '', s)
    # headings: «Ερώτημα 1 — …» without the number of LaTeX, and «1Α …» as numbered in the PDF
    s = re.sub(r'\\section\{(Ερώτημα \d — [^}]*)\}', r'\\section*{\1}', s)
    count = 0

    def sub(m):
        nonlocal count
        count += 1
        return '\\subsection*{%d%s %s}' % (section_number, LETTERS[count - 1], m.group(1))
    s = re.sub(r'\\subsection\{((?:[^{}]|\{[^{}]*\})*)\}', sub, s)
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
    set_style('CaptionedFigure', '<w:keepNext /><w:jc w:val="center" />', '')          # the figures in the middle of the page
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


def figure_width(m):                                   # a figure as wide as the text (\textwidth), not wider
    drawing = m.group(0)
    cx, cy = map(int, re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', drawing).groups())
    width = TEXT_WIDTH * 635                             # EMU
    if cx <= width:
        return drawing
    return drawing.replace(f'cx="{cx}" cy="{cy}"', f'cx="{width}" cy="{round(cy * width / cx)}"')


doc = re.sub(r'<w:drawing>.*?</w:drawing>', figure_width, doc, flags=re.S)

def centred(table):
    """A table in the middle of the page, as with \\centering in LaTeX (pandoc puts it on the left)."""
    return re.sub(r'(<w:tblPr>(?:(?!</w:tblPr>).)*?)<w:jc w:val="\w+" />', r'\1<w:jc w:val="center" />', table, count=1, flags=re.S)


def keep_together(table):
    """A table stays on one page, as a float of LaTeX: its rows do not split and each row keeps with the next."""
    rows = re.findall(r'<w:tr>.*?</w:tr>', table, re.S)
    for k, row in enumerate(rows):
        new = row.replace('<w:trPr>', '<w:trPr><w:cantSplit />', 1) if '<w:trPr>' in row else \
            row.replace('<w:tr>', '<w:tr><w:trPr><w:cantSplit /></w:trPr>', 1)
        if k < len(rows) - 1:
            new = re.sub(r'(<w:pPr><w:pStyle [^>]*/>)', r'\1<w:keepNext />', new)
        table = table.replace(row, new, 1)
    return table


doc = re.sub(r'<w:tbl>(?:(?!</w:tbl>).)*?<w:tblStyle w:val="Table" />.*?</w:tbl>', lambda m: keep_together(centred(table_widths(m.group(0)))), doc,
             flags=re.S)
doc = re.sub(r'</w:tbl><w:p><w:pPr>(<w:pStyle w:val="(?:BodyText|CaptionedFigure)" />)</w:pPr>',   # a space after a table,
             r'</w:tbl><w:p><w:pPr>\1<w:spacing w:before="240" /></w:pPr>', doc)                  # as in the PDF


def no_break(m):                                       # code keeps its flags whole: a hyphen in code does not end a line
    run = m.group(0)
    if 'VerbatimChar' not in run:
        return run
    return re.sub(r'(<w:t(?: [^>]*)?>)([^<]*)</w:t>', lambda t: '<w:t xml:space="preserve">' + t.group(2).replace(
        '-', '</w:t><w:noBreakHyphen /><w:t xml:space="preserve">') + '</w:t>', run)


doc = re.sub(r'<w:r>(?:(?!</w:r>).)*?</w:r>', no_break, doc, flags=re.S)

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
contents_title = first_doc.index('Περιεχόμενα')          # Word keeps the contents in a block (w:sdt), which stays out
end = max(first_doc.rfind('<w:p>', 0, contents_title), first_doc.rfind('<w:p ', 0, contents_title))
end = min(end, first_doc.rfind('<w:sdt>', 0, contents_title)) if '<w:sdt>' in first_doc[:contents_title] else end
cover = first_doc[first_doc.index('<w:body>') + len('<w:body>'):end]
cover = re.sub(r'<a:extLst>.*?</a:extLst>', '', cover, flags=re.S)        # Office extensions (a14), not needed
cover = re.sub(r'<w14:[^>]*/>', '', cover)
cover = re.sub(r' (?:w14|wp14):\w+="[^"]*"', '', cover)
cover = re.sub(r' w:rsid\w*="[^"]*"', '', cover)
cover = re.sub(r'<w:bookmark(?:Start|End) [^>]*/>', '', cover)
one = cover.rindex('<w:t>4</w:t>', 0, cover.index('ΕΡΓΑΣΤΗΡΙΑΚΗ'))
cover = cover[:one] + '<w:t>%s</w:t>' % NUMBER + cover[one + len('<w:t>4</w:t>'):]
assert cover.count('<w:t>CROSS COMPILING</w:t>') == 1
cover = cover.replace('<w:t>CROSS COMPILING</w:t>', '<w:t>%s</w:t>' % TITLE)
logo_id = re.search(r'r:embed="([^"]+)"', cover).group(1)
logo = re.search(r'Id="%s"[^>]*Target="([^"]+)"' % logo_id, first.read('word/_rels/document.xml.rels').decode('utf-8')).group(1)
cover = cover.replace(f'r:embed="{logo_id}"', 'r:embed="rIdCoverLogo"')
body_start = doc.index('<w:body>') + len('<w:body>')
doc = doc[:body_start] + cover + doc[body_start:]
doc = re.sub(r'<w:sectPr ?/>$|<w:sectPr>.*?</w:sectPr>', '', doc[:doc.index('</w:body>')]) + (   # A4, page number but not on the cover
    '<w:sectPr><w:footerReference w:type="default" r:id="rIdPageNumber" /><w:pgSz w:w="11906" w:h="16838" />'
    '<w:pgMar w:top="1440" w:right="1800" w:bottom="1440" w:left="1800" w:header="708" w:footer="708" w:gutter="0" />'
    '<w:cols w:space="708" /><w:titlePg /><w:docGrid w:linePitch="360" /></w:sectPr>') + doc[doc.index('</w:body>'):]

os.makedirs(os.path.join(UNPACKED, 'word/media'), exist_ok=True)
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

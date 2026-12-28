"""Builds docs/BrioTrain-design-description.docx from the Markdown documentation.

The Markdown files are the originals and the Word file is a copy, so the text only
has to be maintained in one place. Run it from any folder:

    python docs/tools/build_docx.py

Needs Python with python-docx (pip install python-docx) and Microsoft Edge, which
turns the SVG diagrams into pictures. If Microsoft Word is installed it is used to
fill in the page numbers in the table of contents.

Only the Markdown used in this project is supported: headings, paragraphs, tables,
lists, pictures, links, **bold** and `code`.
"""
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Emu, Pt, RGBColor

DOCS = Path(__file__).resolve().parents[1]
ROOT = DOCS.parent
OUTPUT = DOCS / "BrioTrain-design-description.docx"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# A4 page in portrait. Diagrams get landscape pages so their text is readable.
PAGE_SHORT, PAGE_LONG, MARGIN = Cm(21), Cm(29.7), Cm(2)

# Fill colors for cells that name a cable color, and whether the text on top must
# be white to stay readable.
CABLE_COLORS = {
    "Red": ("D32F2F", True), "Black": ("222222", True), "Orange": ("FFA040", False),
    "Yellow": ("FFE066", False), "Green": ("2E8B41", True), "Blue": ("1E66D0", True),
    "Brown": ("8D5524", True), "Violet": ("8E44AD", True),
}

# Links between project files do not work inside a Word file. Links to documents
# that are included as appendices are replaced by a reference to the appendix.
APPENDICES = {"user-guide.md": "Appendix A", "electronics/README.md": "Appendix B"}


def add_xml(parent, tag, **attributes):
    """Adds a Word XML element, for features python-docx has no function for."""
    element = OxmlElement(tag)
    for name, value in attributes.items():
        element.set(qn("w:" + name), str(value))
    parent.append(element)
    return element


def add_field(paragraph, code, placeholder=""):
    """Adds a Word field, such as a page number or a table of contents."""
    for kind in ("begin", "code", "separate", "text", "end"):
        run = paragraph.add_run(placeholder if kind == "text" else "")
        if kind == "code":
            add_xml(run._r, "w:instrText").text = code
        elif kind != "text":
            add_xml(run._r, "w:fldChar", fldCharType=kind)


def add_link(paragraph, text, url):
    """Adds a clickable web link."""
    relation = paragraph.part.relate_to(
        url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True)
    run = paragraph.add_run(text)
    run.font.color.rgb = RGBColor(0x1F, 0x5F, 0xA8)
    run.font.underline = True
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), relation)
    paragraph._p.append(link)
    link.append(run._r)


def add_text(paragraph, text):
    """Adds text, converting **bold**, `code` and [links](target)."""
    # The Markdown files use plain letters for units; Word gets the real symbols.
    text = text.replace(" uF", " µF").replace("kilohm", "kΩ").replace(" ohm", " Ω")
    for part in re.split(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))", text):
        link = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", part)
        if link and link[2].startswith("http"):
            add_link(paragraph, link[1], link[2])
        elif link:
            paragraph.add_run(link[1])
            for target, name in APPENDICES.items():
                if target in link[2] and name not in link[1]:
                    paragraph.add_run(f" ({name})")
        elif part.startswith("**"):
            # Convert what is inside, such as `code`, and then make all of it bold.
            first = len(paragraph.runs)
            add_text(paragraph, part[2:-2])
            for run in paragraph.runs[first:]:
                run.bold = True
        elif part.startswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        elif part:
            paragraph.add_run(part)


def set_up_styles(document):
    """Sets fonts, sizes and spacing once, for the whole document."""
    styles = document.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)
    styles["Normal"].paragraph_format.space_after = Pt(8)
    sizes = {"Title": (28, 0, 4), "Heading 1": (18, 18, 8), "Heading 2": (14, 14, 6),
             "Heading 3": (12, 10, 4)}
    for name, (size, before, after) in sizes.items():
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0x8C, 0x1F, 0x1A)
        # The template also sets theme fonts, which would win over the name above.
        fonts = style.element.rPr.rFonts
        for key in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn("w:" + key), None)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True


def new_section(document, landscape):
    """Starts a new page in the given orientation, unless already on one."""
    section = document.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
    section.page_width = PAGE_LONG if landscape else PAGE_SHORT
    section.page_height = PAGE_SHORT if landscape else PAGE_LONG
    return section


def render_svg(svg, folder):
    """Turns an SVG into a high-resolution PNG. Returns its path and size."""
    root = ET.parse(svg).getroot()
    width, height = int(root.get("width")), int(root.get("height"))
    png = Path(folder) / (svg.stem + ".png")
    subprocess.run(
        [EDGE, "--headless", "--disable-gpu", "--hide-scrollbars",
         f"--user-data-dir={folder}/{svg.stem}", "--force-device-scale-factor=2.5",
         f"--window-size={width},{height}", f"--screenshot={png}", svg.as_uri()],
        check=True, capture_output=True, timeout=60)
    return png, width, height


def png_size(png):
    """Reads width and height, which are always in the same place in a PNG file."""
    header = png.read_bytes()[:24]
    return int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big")


def add_picture(document, source, caption, number, folder):
    """Adds an SVG or PNG as large as the landscape page allows, with a caption."""
    if source.suffix == ".png":
        png, (width, height) = source, png_size(source)
    else:
        png, width, height = render_svg(source, folder)
    # Leave room for the heading above and the caption below.
    scale = min((PAGE_LONG - 2 * MARGIN) / width, Cm(14) / height)
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_after = Pt(4)
    picture = paragraph.add_run().add_picture(str(png), width=Emu(int(width * scale)))
    # Description for screen readers.
    picture._inline.docPr.set("descr", caption)
    text = document.add_paragraph(f"Figure {number}. {caption}")
    text.alignment = WD_ALIGN_PARAGRAPH.CENTER
    text.runs[0].italic = True


def add_table(document, lines):
    """Adds a table with column widths that follow the amount of text."""
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    del rows[1]  # the |---|---| line
    has_header = any(rows[0])
    if not has_header:
        del rows[0]
    columns = len(rows[0])

    # Every column gets room for its longest word, and the rest of the width is
    # shared in proportion to the longest text.
    plain = [[re.sub(r"[*`]|\]\([^)]+\)|\[", "", cell) for cell in row] for row in rows]
    longest_word = [max(len(word) for row in plain for word in (row[c].split() or [""]))
                    for c in range(columns)]
    longest_text = [min(60, max(len(row[c]) for row in plain)) for c in range(columns)]
    minimum = [Cm(0.22) * n + Cm(0.45) for n in longest_word]
    spare = max(0, PAGE_SHORT - 2 * MARGIN - sum(minimum))
    extra = [max(0, t - w) for t, w in zip(longest_text, longest_word)]
    widths = [int(m + spare * e / max(1, sum(extra))) for m, e in zip(minimum, extra)]

    table = document.add_table(rows=len(rows), cols=columns)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    for r, row in enumerate(rows):
        properties = table.rows[r]._tr.get_or_add_trPr()
        add_xml(properties, "w:cantSplit")  # never split a row over two pages
        if has_header and r == 0:
            add_xml(properties, "w:tblHeader")  # repeat on every page
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.width = Emu(widths[c])
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(2)
            paragraph.paragraph_format.space_before = Pt(2)
            # Keep short tables in one piece, and the header with the first row.
            if r < len(rows) - 1 and (len(rows) <= 10 or r == 0):
                paragraph.paragraph_format.keep_with_next = True
            add_text(paragraph, value)
            for run in paragraph.runs:
                run.font.size = Pt(10)
            fill = None
            if has_header and r == 0 or not has_header and c == 0:
                fill = "F0E2D0"
                for run in paragraph.runs:
                    run.bold = True
            elif has_header and rows[0][c] == "Color" and value in CABLE_COLORS:
                fill, white = CABLE_COLORS[value]
                if white:
                    paragraph.runs[0].font.color.rgb = RGBColor(255, 255, 255)
            if fill:
                add_xml(cell._tc.get_or_add_tcPr(), "w:shd", val="clear", color="auto", fill=fill)
    for c, width in enumerate(widths):
        table.columns[c].width = Emu(width)
    # A table touches whatever follows it, so add a little space.
    document.add_paragraph().paragraph_format.space_after = Pt(2)


def restart_numbering(document, paragraph):
    """Makes a numbered list start at 1 instead of continuing the previous one."""
    numbering = document.part.numbering_part.numbering_definitions._numbering
    style_number = document.styles["List Number"].element.pPr.numPr.numId.val
    abstract = numbering.num_having_numId(style_number).abstractNumId.val
    number = numbering.add_num(abstract)
    number.add_lvlOverride(ilvl=0).add_startOverride(1)
    return number.numId


class Converter:
    """Adds Markdown files to one Word document."""

    def __init__(self, document, folder):
        self.document, self.folder = document, folder
        self.figure = 0
        self.landscape = False

    def orientation(self, landscape):
        """Changes page orientation if needed."""
        if landscape != self.landscape:
            new_section(self.document, landscape)
            self.landscape = landscape
            return True
        return False

    def add(self, path, skip=(), shift=1, pictures=True):
        """Adds one file. Its title and the headings in skip are left out.

        shift is how many levels headings move up: with 1, "##" becomes Heading 1.
        pictures=False leaves out pictures, for files that repeat an earlier one.
        """
        # Split into blocks at blank lines; pictures and headings stand alone.
        blocks = re.split(r"\n\s*\n", path.read_text(encoding="utf8").strip())
        blocks = [b for b in blocks if not b.startswith("# ")]
        if not pictures:
            blocks = [b for b in blocks if not b.startswith("![")]
        skipping = False
        for i, block in enumerate(blocks):
            following = blocks[i + 1] if i + 1 < len(blocks) else ""
            heading = re.fullmatch(r"(#+) (.+)", block)
            if heading:
                skipping = heading[2] in skip
            if skipping:
                continue
            if heading:
                # A heading directly above a picture moves to the picture's page.
                self.orientation(following.startswith("!["))
                self.document.add_heading(heading[2], len(heading[1]) - shift)
                continue
            picture = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", block)
            if picture:
                self.orientation(True)
                self.figure += 1
                add_picture(self.document, (path.parent / picture[2]).resolve(), picture[1],
                            self.figure, self.folder)
                continue
            self.orientation(False)
            if block.startswith("|"):
                add_table(self.document, block.split("\n"))
            elif re.match(r"(- |\d+\. )", block):
                self.add_list(block)
            else:
                paragraph = self.document.add_paragraph()
                add_text(paragraph, " ".join(line.strip() for line in block.split("\n")))
                # Keep an introduction together with the list or table after it.
                if re.match(r"(- |\d+\. |\|)", following):
                    paragraph.paragraph_format.keep_with_next = True

    def add_list(self, block):
        """Adds a bullet or numbered list."""
        numbered = block[0].isdigit()
        # Join wrapped lines, then split where a new item starts.
        items = re.split(r"\n(?=- |\d+\. )", block)
        number = None
        for item in items:
            text = " ".join(line.strip() for line in item.split("\n"))
            text = re.sub(r"^(- |\d+\. )(\[ \] )?", "", text)
            paragraph = self.document.add_paragraph(
                style="List Number" if numbered else "List Bullet")
            paragraph.paragraph_format.space_after = Pt(4)
            if numbered:
                number = number or restart_numbering(self.document, paragraph)
                properties = paragraph._p.get_or_add_pPr().get_or_add_numPr()
                properties.get_or_add_ilvl().val = 0
                properties.get_or_add_numId().val = number
            add_text(paragraph, text)


def update_contents(path):
    """Lets Word fill in the table of contents. Returns False without Word."""
    script = f"""
        $ErrorActionPreference = 'Stop'
        $word = New-Object -ComObject Word.Application
        try {{
            $word.DisplayAlerts = 0
            $document = $word.Documents.Open('{path}')
            $document.TablesOfContents.Item(1).Update()
            $document.Save()
            $document.Close()
        }} finally {{ $word.Quit() }}"""
    result = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                            capture_output=True, text=True, timeout=90)
    return result.returncode == 0


def main():
    document = Document()
    set_up_styles(document)
    document.core_properties.title = "BrioTrain design description"
    document.core_properties.author = "BrioTrain project"
    document.core_properties.comments = ""

    section = document.sections[0]
    section.page_width, section.page_height = PAGE_SHORT, PAGE_LONG
    section.left_margin = section.right_margin = MARGIN
    section.top_margin = section.bottom_margin = MARGIN

    # Page numbers. Later sections inherit this footer.
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("BrioTrain design description  |  Page ")
    add_field(footer, "PAGE", "1")

    # First page: title and table of contents.
    document.add_paragraph("BrioTrain", style="Title")
    document.add_paragraph(f"Design description, {date.today().isoformat()}")
    contents = document.add_paragraph()
    contents.paragraph_format.space_before = Pt(12)
    contents.add_run("Contents").bold = True
    add_field(document.add_paragraph(), r'TOC \o "1-2" \h \z', "Update this field to see the contents.")
    document.add_page_break()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        converter = Converter(document, folder)
        converter.add(DOCS / "design-description.md")
        for path, title, skip in (
                (DOCS / "user-guide.md", "Appendix A. User guide", ()),
                # The connections are already in the detailed hardware description.
                (ROOT / "electronics" / "README.md", "Appendix B. Electronics notes", ("Connections",))):
            converter.orientation(False)
            heading = document.add_heading(title, 1)
            heading.paragraph_format.page_break_before = True
            converter.add(path, skip, shift=0, pictures=False)
        document.save(OUTPUT)

    print("Written", OUTPUT)
    if not update_contents(OUTPUT):
        print("Word was not available: open the file and press F9 in the table of contents.")


if __name__ == "__main__":
    main()

"""Read local text, Word body paragraphs or text PDFs without saving uploads."""
import base64
import binascii
import io
import re
import shutil
import subprocess
import sys
import zlib
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from scripts.insight_rules import require, Stop, exact

MAX_FILE = 6 * 1024 * 1024
MAX_TEXT = 400_000


def docx(data):
    try:
        with ZipFile(io.BytesIO(data)) as doc:
            parts = [item for item in doc.infolist() if item.filename == 'word/document.xml']
            require(len(parts) == 1 and parts[0].file_size <= 10_000_000,
                    'Use a smaller Word document with a readable body.')
            raw = doc.read(parts[0])
        require(b'<!' not in raw and b'\0' not in raw, 'Export the Word text as UTF-8 and try again.')
        body = ElementTree.fromstring(raw)
        word = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
        lines = []
        for paragraph in body.iter(word+'p'):
            text = ''.join(node.text or '' if node.tag == word+'t' else
                           '\n' if node.tag in {word+'br', word+'cr'} else
                           '\t' if node.tag == word+'tab' else '' for node in paragraph.iter())
            if text.strip():
                lines.append(text.strip())
        return '\n'.join(lines)
    except (zlib.error, BadZipFile, RuntimeError, KeyError, ElementTree.ParseError, LookupError, OSError):
        raise Stop('Could not read this DOCX. Export the text or paste it here.') from None


def pdf(data):
    require(data.startswith(b'%PDF-'), 'Choose a valid PDF with selectable text.')
    if shutil.which('pdftotext'):
        command = ['pdftotext', '-enc', 'UTF-8', '-', '-']
    elif sys.platform == 'darwin':
        # macOS PDFKit reads bytes from stdin. Never evaluate document content.
        source = """
ObjC.import("Foundation")
ObjC.import("PDFKit")
const bytes = $.NSFileHandle.fileHandleWithStandardInput.readDataToEndOfFile
const doc = $.PDFDocument.alloc.initWithData(bytes)
if (!doc || doc.isLocked) throw Error("Locked")
let pages = []
for (let n=0; n<doc.pageCount; n++) pages.push(ObjC.unwrap(doc.pageAtIndex(n).string) || "")
pages.join("\\f")
"""
        command = ['/usr/bin/osascript', '-l', 'JavaScript', '-e', source]
    else:
        command = [sys.executable, '-I', '-c', """
import sys,io
from pypdf import PdfReader
doc = PdfReader(io.BytesIO(sys.stdin.buffer.read()))
if doc.is_encrypted: sys.exit(1)
sys.stdout.buffer.write(chr(12).join(page.extract_text() or '' for page in doc.pages).encode())
"""]
    try:
        result = subprocess.run(command, input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                check=True, timeout=25)
        pages = result.stdout.decode('utf8').rstrip('\r\n').removesuffix('\f').split('\f')
    except (OSError, subprocess.SubprocessError, UnicodeError):
        raise Stop('Cannot read this PDF. Paste selectable text, or use a local PDF reader such as pdftotext.') from None
    require(all(page.strip() for page in pages),
            'A page contains no readable text. Check blank or scanned pages and paste the complete text.')
    return '\n'.join(pages)


def decode(msg):
    exact(msg, ('format', 'bytes'))
    kind = msg['format']
    require(kind in ('txt', 'md', 'csv', 'docx', 'pdf'), 'Use TXT, MD, CSV, DOCX or a text PDF.')
    require(isinstance(msg['bytes'], str) and len(msg['bytes']) <= MAX_FILE*4//3, 'Use a file up to 6 MiB.')
    try:
        data = base64.b64decode(msg['bytes'], validate=True)
        require(0 < len(data) <= MAX_FILE, 'Choose a nonempty file up to 6 MiB.')
        text = (docx(data) if kind == 'docx' else pdf(data) if kind == 'pdf' else
                data.decode('utf-16' if data.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'))
    except (UnicodeError, binascii.Error):
        raise Stop('Could not read this file. Save text files as UTF-8 or paste the contents.') from None
    require(text.strip() and len(text) <= MAX_TEXT and not re.search(r'[\x00-\x08\x0e-\x1f]',text),
            'No readable text, binary data or more than 400,000 characters. Check the document.')
    warning = {'docx':'Word body paragraphs only. Check tables, text boxes, headers and speaker breaks.',
               'pdf':'Text layer only. Verify page order, columns and any images against the original.'}.get(kind,'')
    return {'text':text.replace('\r\n','\n').replace('\r','\n'), 'notice':warning}

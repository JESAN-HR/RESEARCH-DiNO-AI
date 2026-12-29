"""Local extraction with bounded child processes for container formats."""
from dataclasses import dataclass, field
import logging
import multiprocessing as mp
import os
from pathlib import Path
import time
from zipfile import ZipFile

from .model import Cancelled
from .storage import local_path
from .prose import blocks


class InputError(Exception):
    pass


@dataclass
class Document:
    text: str
    warning: str = ""
    structural: dict = field(default_factory=dict)

    @property
    def parts(self):
        return blocks(self.text, self.structural)


def _docx(path):
    from defusedxml import ElementTree as ET
    with ZipFile(path) as archive:
        files = archive.infolist()
        if len(files) > 20000 or len({f.filename for f in files}) != len(files):
            raise InputError("Unexpected DOCX structure. Export plain text instead.")
        info = archive.getinfo("word/document.xml")
        if info.flag_bits & 1 or info.file_size > 64 << 20 or info.file_size > 300 * max(1, info.compress_size):
            raise InputError("Encrypted or unusually compressed DOCX. Export UTF-8 text.")
        # Only read the body. Do not extract files, follow relationships or read macros.
        body = ET.fromstring(archive.read(info), forbid_dtd=True)
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    rows, structural, offset = [], {}, 0
    for node in body.find(ns + "body"):
        table = node.tag == ns + "tbl"
        for paragraph in node.iter(ns + "p"):
            buf = []
            for item in paragraph.iter():
                if item.tag == ns + "t":
                    buf.append(item.text or "")
                elif item.tag == ns + "tab":
                    buf.append("\t")
                elif item.tag == ns + "br":
                    buf.append("\f" if item.get(ns + "type") == "page" else "\n")
            line = "".join(buf)
            style = paragraph.find(f"{ns}pPr/{ns}pStyle")
            heading = style is not None and style.get(ns + "val", "").lower().startswith("heading")
            if table or heading:
                from .prose import LINES
                for m in LINES.finditer(line):
                    structural[offset + m.start()] = "Table cell" if table else "Heading style"
            rows.append(line)
            offset += len(line) + 1
    return Document("\n".join(rows), "DOCX body only. Check tables, revisions and reading order. "
                    "Headers, footnotes, drawings and automatic page breaks may be missing.", structural)


def _pdf(path):
    from pypdf import PdfReader
    with path.open("rb") as fh:
        reader = PdfReader(fh, strict=True)
        if reader.is_encrypted:
            raise InputError("Encrypted PDF. Open an unlocked local copy.")
        pages = [page.extract_text() for page in reader.pages]
    if not pages or not all(p.strip() for p in pages):
        raise InputError("Empty or scanned PDF page. Local OCR unavailable. Supply selectable text.")
    return Document("\f".join(pages), "Check page and column order. Images cannot be read. Local OCR unavailable.")


def _bound_memory():
    # Restrict the parser process only. Windows JOBOBJECT_EXTENDED_LIMIT_INFORMATION.
    if os.name == "nt":
        import ctypes as c
        from ctypes import wintypes as w

        class Limits(c.Structure):
            _fields_ = [("user_time", c.c_int64 * 2), ("flags", w.DWORD),
                        ("working", c.c_size_t * 2), ("active", w.DWORD),
                        ("affinity", c.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD),
                        ("io_counters", c.c_uint64 * 6), ("process_memory", c.c_size_t),
                        ("other_memory", c.c_size_t * 3)]

        kernel = c.WinDLL("kernel32")
        kernel.CreateJobObjectW.restype = w.HANDLE
        kernel.SetInformationJobObject.argtypes = (w.HANDLE, c.c_int, c.c_void_p, w.DWORD)
        kernel.AssignProcessToJobObject.argtypes = (w.HANDLE, w.HANDLE)
        job = kernel.CreateJobObjectW(None, None)
        limits = Limits(flags=0x100, process_memory=1024**3)
        if (not job or not kernel.SetInformationJobObject(job, 9, c.byref(limits), c.sizeof(limits))
                or not kernel.AssignProcessToJobObject(job, w.HANDLE(-1))):
            raise InputError("Could not isolate the parser. Supply UTF-8 text.")
    else:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))


def _parse(path, pipe):
    logging.disable(logging.CRITICAL)
    try:
        _bound_memory()
        doc = _pdf(path) if path.suffix.lower() == ".pdf" else _docx(path)
        if not doc.text.strip():
            raise InputError("No readable document body.")
        pipe.send(doc)
    except InputError as error:
        pipe.send(str(error))
    except MemoryError:
        pipe.send("Parser memory limit reached. Export UTF-8 text.")
    except Exception:
        pipe.send("Cannot extract this document. Check its format or supply UTF-8 text.")
    finally:
        pipe.close()


def read_document(path: Path, cancelled=lambda: False):
    try:
        path = local_path(path)
        if path.suffix.lower() == ".txt":
            data = path.read_bytes().decode("utf-8-sig")
            if "\x00" in data:
                raise InputError("Expected plain UTF-8 text.")
            return Document(data)
        if path.suffix.lower() not in (".pdf", ".docx"):
            raise InputError("Choose TXT, DOCX or PDF.")
        context = mp.get_context("spawn")
        reader, writer = context.Pipe(duplex=False)
        proc = context.Process(target=_parse, args=(path, writer), daemon=True)
        proc.start()
        writer.close()
        deadline = time.monotonic() + 90
        try:
            while not reader.poll(0.1):
                if cancelled():
                    raise Cancelled
                if not proc.is_alive() or time.monotonic() > deadline:
                    raise InputError("Parser stopped or timed out. Supply UTF-8 text.")
            value = reader.recv()
            if isinstance(value, str):
                raise InputError(value)
            return value
        finally:
            reader.close()
            proc.join(0.5)
            if proc.is_alive():
                proc.terminate()
                proc.join()
            proc.close()
    except (OSError, EOFError, UnicodeError):
        raise InputError("Cannot read the document. Check encoding, size and permissions.") from None

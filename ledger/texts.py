"""Episode 1's texts split into provisions: the smallest unit a compliance answer cites.

Each provision keeps the id a lawyer would write (MiCA Art. 49(4), Cap. 656 Sch. 2 s. 5(5), HKMA GL 3.3.3,
MAS 2023 Resp 4.1, PS Act (proposed) s. 6(15)), its regulator, its source and its text. Act 1's chunks ignore this
structure, the way a demo splits a PDF; they only remember which provisions each chunk overlaps, for scoring.
"""
from __future__ import annotations

import html
import re
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from ledger.sources import BY_KEY

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "ep01" / "raw"


@dataclass
class Provision:
    pid: str
    regulator: str
    source: str
    heading: str
    text: str


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace(" ", " ")).strip()


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _text(el) -> str:
    return _clean("".join(el.itertext()))


def _text_spaced(el) -> str:
    """Text with a space around each <num> ("following—(a) the paid-up ..."), as e-Legislation XML runs them on."""
    xml = ET.tostring(el, encoding="unicode")
    xml = re.sub(r"<(?:\w+:)?num\b", " \\g<0>", xml)
    xml = re.sub(r"</(?:\w+:)?num>", "\\g<0> ", xml)
    return _clean(html.unescape(re.sub(r"<[^>]+>", "", xml)))


# ------------------------------------------------------------------ MiCA (EU Publications Office XHTML)

def parse_mica(path: Path) -> list[Provision]:
    raw = path.read_text(encoding="utf-8")
    raw = re.sub(r"<!DOCTYPE[^>]*>", "", raw)
    root = ET.fromstring(raw)
    out: list[Provision] = []
    for el in root.iter():
        if _local(el.tag) != "div":
            continue
        ident = el.get("id", "")
        m = re.fullmatch(r"rct_(\d+)", ident)
        if m:
            text = re.sub(r"^\(\d+\)\s*", "", _text(el))
            out.append(Provision(f"MiCA Recital ({m.group(1)})", "EU", "mica", "Recital", text))
            continue
        m = re.fullmatch(r"art_(\d+)", ident)
        if m:
            out.extend(_mica_article(el, m.group(1)))
            continue
        m = re.fullmatch(r"anx_([IVX]+)", ident)
        if m:
            out.extend(_pieces(f"MiCA Annex {m.group(1)}", "EU", "mica", f"Annex {m.group(1)}",
                               [_text(p) for p in el.iter() if _local(p.tag) == "p"]))
    return out


def _mica_article(el, n: str) -> list[Provision]:
    title = " ".join(_text(p) for p in el.iter() if _local(p.tag) == "p" and p.get("class") == "oj-sti-art")
    out: list[Provision] = []
    lead: list[str] = []
    for child in el:
        cls, ident = child.get("class", ""), child.get("id", "")
        if cls in ("oj-ti-art", "eli-title"):
            continue
        m = re.fullmatch(r"\d{3}\.(\d{3})", ident)
        if m:
            text = re.sub(r"^\d+\.\s*", "", _text(child))
            out.append(Provision(f"MiCA Art. {n}({int(m.group(1))})", "EU", "mica", title, text))
        elif _text(child):
            if out:      # an unnumbered subparagraph belongs to the paragraph before it
                out[-1].text += " " + _text(child)
            else:
                lead.append(_text(child))
    if lead:
        out.insert(0, Provision(f"MiCA Art. {n}", "EU", "mica", title, " ".join(lead)))
    return out


def _pieces(base: str, regulator: str, source: str, heading: str, parts: list[str], size: int = 1200) -> list[Provision]:
    """Long unnumbered text (an annex) packed into pieces of about `size` characters."""
    out, buf, k = [], "", 1
    for p in filter(None, parts):
        if buf and len(buf) + len(p) > size:
            out.append(Provision(f"{base}, part {k}", regulator, source, heading, buf.strip()))
            buf, k = "", k + 1
        buf += " " + p
    if buf.strip():
        out.append(Provision(f"{base}, part {k}", regulator, source, heading, buf.strip()))
    return out


# ------------------------------------------------------------------ Cap. 656 (e-Legislation XML)

def _cap_id(temporal: str) -> str:
    """sch2_P2_s5_5 -> Sch. 2 s. 5(5); s12_3 -> s. 12(3); s12 -> s. 12."""
    parts = temporal.split("_")
    sch = next((p[3:] for p in parts if p.startswith("sch")), None)
    sec_i = next(i for i, p in enumerate(parts) if re.fullmatch(r"s\d+[A-Z]*", p))
    sec = parts[sec_i][1:]
    sub = parts[sec_i + 1] if len(parts) > sec_i + 1 else None
    label = f"s. {sec}" + (f"({sub})" if sub else "")
    return f"Cap. 656 Sch. {sch} {label}" if sch else f"Cap. 656 {label}"


def parse_cap656(path: Path) -> list[Provision]:
    root = ET.parse(path).getroot()
    out: list[Provision] = []
    for sec in root.iter():
        if _local(sec.tag) != "section" or not sec.get("temporalId"):
            continue
        heading = next((_text(c) for c in sec if _local(c.tag) == "heading"), "")
        subs = [c for c in sec if _local(c.tag) == "subsection"]
        if subs:
            for sub in subs:
                out.append(Provision(_cap_id(sub.get("temporalId")), "HK", "cap656", heading, _strip_num(_text_spaced(sub))))
        else:
            body = " ".join(_text_spaced(c) for c in sec if _local(c.tag) not in ("num", "heading"))
            out.append(Provision(_cap_id(sec.get("temporalId")), "HK", "cap656", heading, body))
    return out


def _strip_num(text: str) -> str:
    return re.sub(r"^\(\w+\)\s*", "", text)


# ------------------------------------------------------------------ PDFs: numbered paragraphs (HKMA, MAS papers)

def _pdf_lines(path: Path) -> list[str]:
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True, capture_output=True, text=True).stdout
    lines = text.replace("\f", "\n").split("\n")
    counts = Counter(_clean(l) for l in lines if _clean(l))
    keep = []
    for line in lines:
        c = _clean(line)
        if not c or re.fullmatch(r"\d{1,3}", c) or re.search(r"\.{5,}", c):
            keep.append("")
            continue
        if counts[c] >= 4 and len(c) < 160:      # running headers and footers
            keep.append("")
            continue
        keep.append(line.rstrip())
    return keep


PARA = re.compile(r"^\s{0,12}(\d{1,2}(?:\.\d{1,2}){1,3})\.?\s+(\S.*)$")
CHAPTER = re.compile(r"^\s{0,12}(\d{1,2})\.\s+([A-Z][^.]{2,90})$")


ANNEX = re.compile(r"^\s{0,4}Annex ([A-Z])\b(.*)$")


def parse_numbered(path: Path, prefix: str, regulator: str, source: str) -> list[Provision]:
    """Numbered paragraphs; from an "Annex X" heading on, each annex in pieces of about 1,200 characters
    ("MAS 2023 Resp Annex A, part 1"). A contents line ("Annex A: Summary ... 19") ends in a page number and is not
    a heading."""
    out: list[Provision] = []
    chapter, cur = "", None
    annex, annex_lines, annexes = None, [], []
    for line in _pdf_lines(path):
        m = ANNEX.match(line)
        if m and not re.search(r"\d\s*$", line):
            if annex:
                annexes.append((annex, annex_lines))
            annex, annex_lines, cur = m.group(1), [m.group(2).strip(" :")], None
            continue
        if annex:
            if line.strip():
                annex_lines.append(line.strip())
            continue
        m = PARA.match(line)
        if m and not re.match(r"^\d+(\.\d+)*\s*(million|billion|%|per)", m.group(2)):
            cur = Provision(f"{prefix} {m.group(1)}", regulator, source, chapter, m.group(2))
            out.append(cur)
            continue
        m = CHAPTER.match(line)
        if m:
            chapter, cur = _clean(m.group(2)), None
            continue
        if cur is not None and line.strip():
            cur.text += " " + line.strip()
    if annex:
        annexes.append((annex, annex_lines))
    for p in out:
        p.text = _clean(p.text)
    for letter, lines in annexes:
        out += _pieces(f"{prefix} Annex {letter}", regulator, source, f"Annex {letter}", [_clean(l) for l in lines])
    return _dedupe(out)


# ------------------------------------------------------------------ PS Act with the proposed amendments (Annex C)

SEC = re.compile(r"^\s{0,8}(\d{1,3}[A-Z]{0,2})\.\s?—\s?\((\d+[A-Z]{0,2})\)\s*(.*)$")
SEC_PLAIN = re.compile(r"^\s{0,8}(\d{1,3}[A-Z]{0,2})\.\s+([A-Z(“].*)$")
SUB = re.compile(r"^\s{1,10}\((\d+[A-Z]{0,2})\)\s+(\S.*)$")
SCHEDULE = re.compile(r"^\s*(FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH|SEVENTH)\s+SCHEDULE\b")


def parse_psa(path: Path) -> list[Provision]:
    out: list[Provision] = []
    sched, sec, cur = "", None, None
    for line in _pdf_lines(path):
        m = SCHEDULE.match(line)
        if m:
            sched, sec, cur = m.group(1).title(), None, None
            continue
        where = f"PS Act (proposed) {sched + ' Sch. ' if sched else ''}"
        m = SEC.match(line)
        if m:
            sec = m.group(1)
            cur = Provision(f"{where}s. {sec}({m.group(2)})", "SG", "psa_proposed", "", m.group(3))
            out.append(cur)
            continue
        m = SUB.match(line)
        if m and sec is not None:
            cur = Provision(f"{where}s. {sec}({m.group(1)})", "SG", "psa_proposed", "", m.group(2))
            out.append(cur)
            continue
        m = SEC_PLAIN.match(line)
        if m and not sched:
            sec = m.group(1)
            cur = Provision(f"{where}s. {sec}", "SG", "psa_proposed", "", m.group(2))
            out.append(cur)
            continue
        if cur is not None and line.strip():
            cur.text += " " + line.strip()
    for p in out:
        p.text = _clean(p.text)
    return _dedupe([p for p in out if len(p.text) >= 60])   # drops the table of contents


def _dedupe(provs: list[Provision]) -> list[Provision]:
    """The same id twice (a numbered list inside a paragraph, a reprinted section): later ones get a suffix, "#2" (not
    in brackets: answers cite ids in square brackets)."""
    seen: Counter = Counter()
    for p in provs:
        seen[p.pid] += 1
        if seen[p.pid] > 1:
            p.pid = f"{p.pid} #{seen[p.pid]}"
    return provs


# ------------------------------------------------------------------ everything

def load_all(raw: Path = RAW) -> list[Provision]:
    provs = parse_mica(raw / BY_KEY["mica"].file)
    provs += parse_cap656(raw / BY_KEY["cap656"].file)
    provs += parse_numbered(raw / BY_KEY["hkma_gl"].file, "HKMA GL", "HK", "hkma_gl")
    provs += parse_numbered(raw / BY_KEY["mas2023"].file, "MAS 2023 Resp", "SG", "mas2023")
    provs += parse_numbered(raw / BY_KEY["mas2026"].file, "MAS 2026 CP", "SG", "mas2026")
    provs += parse_psa(raw / BY_KEY["psa_proposed"].file)
    return [p for p in provs if p.text]


@dataclass
class Chunk:
    cid: int
    regulator: str
    source: str
    text: str
    pids: list[str]


def chunks(provs: list[Provision], size: int = 1000, overlap: int = 150) -> list[Chunk]:
    """Act 1's chunks: each source's text in fixed windows of `size` characters, `overlap` shared, cut at a space.
    The provision ids are not in the text; `pids` only records which provisions a chunk overlaps."""
    out: list[Chunk] = []
    by_source: dict[str, list[Provision]] = {}
    for p in provs:
        by_source.setdefault(p.source, []).append(p)
    for source, items in by_source.items():
        text, spans = "", []
        for p in items:
            start = len(text)
            text += p.text + "\n\n"
            spans.append((start, len(text), p.pid))
        i = 0
        while i < len(text):
            j = min(len(text), i + size)
            if j < len(text):
                cut = text.rfind(" ", i + size // 2, j)
                j = cut if cut > 0 else j
            piece = text[i:j].strip()
            if piece:
                pids = [pid for s, e, pid in spans if s < j and e > i]
                out.append(Chunk(len(out), items[0].regulator, source, piece, pids))
            if j >= len(text):
                break
            i = max(j - overlap, i + 1)
    return out

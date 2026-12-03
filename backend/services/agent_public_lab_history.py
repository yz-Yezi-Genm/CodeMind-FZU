"""Read the local index exhaustively for Agent's public-lab batch check."""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from inspect import iscoroutinefunction

from backend.contracts.models import DocumentMetadata, ParsedChunk, RetrievedChunk
from backend.contracts.protocols import Retriever
from backend.retrieval.local import local_index_chunk_ids
from backend.services.agent_generation import Evidence
from backend.services.agent_policy_context import (
    _LAB_NAME_FIELD, _LAB_SUBJECT, _LIST_HEADING, _PUBLIC_BATCH, _R4_CATEGORY, _batch_name, _explicit_periods,
    _lab_key, _lab_names,
)


def public_lab_index(retriever: Retriever, category: str = _R4_CATEGORY) -> Iterator[RetrievedChunk] | None:
    """Inventory the live index without relying on BM25's truncated hit list."""
    list_metadata = getattr(retriever, "list_document_metadata", None)
    list_chunks = getattr(retriever, "list_parsed_chunks", None)
    if any(not callable(method) or iscoroutinefunction(method) for method in (list_metadata, list_chunks)):
        return None
    return _enumerate_public_lab_index(retriever, list_metadata, list_chunks, category)


def _enumerate_public_lab_index(
    retriever: Retriever,
    list_metadata: Callable[..., list[DocumentMetadata]],
    list_chunks: Callable[..., list[ParsedChunk]],
    category: str,
) -> Iterator[RetrievedChunk]:
    versions = list_metadata(business_direction_code="COLLEGE_RESOURCES", category_name=category)
    if not isinstance(versions, list):
        raise ValueError("Batch enumeration must return a list of document metadata")
    for metadata in versions:
        yield from indexed_version_chunks(retriever, list_chunks, metadata)


def indexed_version_chunks(
    retriever: Retriever,
    list_chunks: Callable[..., list[ParsedChunk]],
    metadata: DocumentMetadata,
) -> Iterator[RetrievedChunk]:
    """Rebuild local hits from the version's own metadata and indexed chunks."""
    chunks = list_chunks(record_code=metadata.record_code, version_no=metadata.version_no)
    if not isinstance(chunks, list) or not chunks:
        raise ValueError("The enumerated version is no longer available")
    for parsed in chunks:
        document_id, version_id, file_id, chunk_id = local_index_chunk_ids(metadata, parsed)
        # The optional enumeration returns DTOs without UUIDs. Confirm their
        # local identities against point lookups before applying evidence gates.
        if retriever.get_document_metadata(version_id) != metadata or retriever.get_parsed_chunk(chunk_id) != parsed:
            raise ValueError("The enumerated index is inconsistent with its point lookups")
        yield RetrievedChunk(
            chunk_id=chunk_id, document_id=document_id, version_id=version_id,
            file_id=file_id, content=parsed.content, title=metadata.title,
            publisher=metadata.publisher, source_url=metadata.source_url,
            published_on=metadata.published_on, effective_on=metadata.effective_on,
            locator=parsed.locator, original_locator=parsed.original_locator,
            score=0.0, retrieval_method="bm25",
            source_verification_status=metadata.source_verification_status,
            timeliness_verification_status=metadata.timeliness_verification_status,
            retrieval_status=metadata.retrieval_status,
        )


@dataclass(frozen=True)
class PublicLabBatch:
    year: int | None
    name: str | None

    def label(self, evidence: list[Evidence]) -> str:
        period = max((item.period or "" for item in evidence), key=len)
        return period + (self.name or "")


_BATCH_FIELD = re.compile(r"^(?:资料批次|适用批次|报名批次|招募批次|批次)\s*[:：]\s*([^\n；;]+)", re.M)
_SOURCE_HEADING = re.compile(r"^#{1,6}[ \t]+([^\n]+)", re.M)
_PACKAGING_HEADING = re.compile(r"^R[34]·实验室序号")
_SOURCE_BATCH_LINE = re.compile(r"^(?:20\d{2}(?:\s*年(?:度)?|[-—]20\d{2}学年)\s*)?(?:第|春季|夏季|秋季|冬季|春招|秋招)")


def public_lab_batch(
    item: Evidence, *, version_items: list[Evidence] | None = None,
    version_sources: list[ParsedChunk] | None = None,
    metadata_conflicts: set[str] | None = None,
) -> PublicLabBatch:
    """Resolve one batch from the same version's original text and reviewed metadata."""
    items = version_items if version_items is not None else [item]
    labels = set()
    for entry in items:
        content = entry.chunk.content
        headings = [line for line in _SOURCE_HEADING.findall(content) if not _PACKAGING_HEADING.match(line)]
        first_line = content.lstrip().partition("\n")[0]
        if _SOURCE_BATCH_LINE.match(first_line):
            headings.append(first_line)
        for text in (entry.metadata.title, *headings, *_BATCH_FIELD.findall(content)):
            labels.update(_batch_name(match) for match in _PUBLIC_BATCH.finditer(unicodedata.normalize("NFKC", text)))
    if len(labels) > 1:
        raise PublicLabVersionConflict("The same source version declares conflicting batches")
    source_label = next(iter(labels), None)
    sources = version_sources if version_sources is not None else [entry.parsed for entry in items]
    reviewed_label = _reviewed_batch_name(item, sources)
    if source_label and reviewed_label and source_label != reviewed_label and metadata_conflicts is not None:
        metadata_conflicts.add(str(item.chunk.version_id))
    return PublicLabBatch(int(item.period[:4]) if item.period else None, source_label or reviewed_label)


def _reviewed_batch_name(item: Evidence, sources: list[ParsedChunk]) -> str | None:
    notes = item.metadata.temporal_notes or {}
    if notes.get("human_approved") is not True or notes.get("资料批次_human_approved") is not True:
        return None
    name = notes.get("资料批次")
    source = notes.get("资料批次_来源")
    if not isinstance(name, str) or not isinstance(source, dict):
        return None
    name = unicodedata.normalize("NFKC", name).strip()
    match = _PUBLIC_BATCH.fullmatch(name)
    file_key = source.get("original_file_key")
    locator = source.get("original_locator")
    if (not match or _explicit_periods(name) or not isinstance(file_key, str) or not file_key.strip()
            or not isinstance(locator, str) or not locator.strip()):
        return None
    if not any(parsed.original_file_key == file_key and parsed.original_locator == locator for parsed in sources):
        return None
    return _batch_name(match)


class PublicLabVersionConflict(ValueError):
    """Eligible versions of one record disagree on the requested public information."""


_FACT_PUNCTUATION = re.compile(
    r"[\s，。！？、；：,.!?;:（）()\[\]【】《》〈〉「」『』“”‘’\"'—–‑‒―\-·…～〜]+"
)
_CONTACT_FACT_FIELDS = frozenset({"联系人", "电话", "邮箱"})
_DIRECTION_FACT = re.compile(r"研究方向\s*(?:为|是|[:：])?\s*([^\n。；;]+)")
# Only reviewed, meaning-preserving typo variants.  A general edit distance is
# deliberately not used: 图像分类 / 图像分割 differ by one character but are
# different research directions.
_TYPO_VARIANTS = {frozenset("试式")}


def _normalize_fact(text: str) -> str:
    return _FACT_PUNCTUATION.sub("", unicodedata.normalize("NFKC", text))


def _controlled_typo(left: str, right: str) -> bool:
    if len(left) != len(right) or left == right:
        return False
    differences = [(a, b) for a, b in zip(left, right) if a != b]
    return len(differences) == 1 and frozenset(differences[0]) in _TYPO_VARIANTS


def _same_direction_sets(left: tuple[str, ...], right: tuple[str, ...]) -> bool:
    if len(left) != len(right):
        return False
    remaining = list(right)
    for value in left:
        for index, candidate in enumerate(remaining):
            if value == candidate or _controlled_typo(value, candidate):
                remaining.pop(index)
                break
        else:
            return False
    return True


def _business_facts(
    items: list[Evidence],
) -> tuple[tuple[str, ...], tuple[str, ...], tuple[tuple[str, str], ...], tuple[str, ...]]:
    """Lab names, research directions, contacts and the remaining body.

    ``original_locator`` is never part of the facts.
    """
    names: set[str] = set()
    directions: set[str] = set()
    contacts: set[tuple[str, str]] = set()
    bodies: set[str] = set()
    for item in items:
        content = item.chunk.content
        names.update(_lab_names(item.metadata, content))
        directions.update(_normalize_fact(value) for value in _DIRECTION_FACT.findall(content))
        contacts.update(lab_contact_values(content, _CONTACT_FACT_FIELDS))
        bodies.add(_normalize_fact(_DIRECTION_FACT.sub("", content)))
    return tuple(sorted(names)), tuple(sorted(directions)), tuple(sorted(contacts)), tuple(sorted(bodies))


def coalesce_public_lab_versions(
    versions: list[list[Evidence]], batch_by_version: dict[str, PublicLabBatch],
) -> list[Evidence]:
    """Merge versions that agree on the relevant business facts.

    Punctuation, typos and layout may differ; a lab name, research direction,
    contact or contact detail that differs is still a conflict.  ``original_locator``
    alone never conflicts, and every citable source keeps its own locator.
    """
    reference = versions[0]
    if any(not version for version in versions):
        raise PublicLabVersionConflict("The requested lab is missing from another eligible version")

    first = reference[0]
    expected = _business_facts(reference)
    merged: list[Evidence] = []
    seen: set[tuple[str, str | None]] = set()
    for version in versions:
        if (
            batch_by_version[first.metadata.version_no] != batch_by_version[version[0].metadata.version_no]
            or first.period != version[0].period
            or first.mode != version[0].mode
            or first.metadata.applicability_raw != version[0].metadata.applicability_raw
        ):
            raise PublicLabVersionConflict("Eligible versions of the same lab record disagree")
        names, directions, contacts, bodies = _business_facts(version)
        # Names and contacts must match exactly. Directions tolerate only the
        # reviewed typo variants; everything outside the direction field must
        # match after punctuation/layout normalisation.
        if (
            names != expected[0]
            or not _same_direction_sets(directions, expected[1])
            or contacts != expected[2]
            or bodies != expected[3]
        ):
            raise PublicLabVersionConflict("Eligible versions disagree on the requested lab facts")
        for item in version:
            if not (item.chunk.original_locator or item.chunk.locator):
                raise PublicLabVersionConflict("An eligible version has no traceable locator")
            key = (
                item.metadata.source_url or item.chunk.source_url,
                item.chunk.content,
                item.chunk.original_locator or item.chunk.locator,
            )
            if key not in seen:
                seen.add(key)
                merged.append(item)
    return merged or reference


_ROSTER_SEQUENCE = re.compile(
    r"^#{1,6}\s*R4·实验室序号(\d+)·|^序号(?:[（(][^）)\n]+[）)])?[：:][ \t]*\n?[ \t]*(\d+)[ \t]*$", re.M,
)
_ROSTER_NAME = re.compile(r"""[\w \u00a0+·（）()“”「」'"’&,，\-—]{1,150}""")


def has_lab_directory(evidence: list[Evidence]) -> bool:
    """Recognize a directory source or multiple numbered rows from the same table."""
    return any(
        _LIST_HEADING.search(item.metadata.title) or _LIST_HEADING.search(item.chunk.content.partition("\n")[0])
        for item in evidence
    ) or len({
        int(heading or field)
        for item in evidence for heading, field in _ROSTER_SEQUENCE.findall(item.chunk.content)
    }) > 1


_CONTACT_SECTION = re.compile(
    r"^(?:[-*][ \t]+)?(联系人|联络人|负责人|联系电话或邮箱|联系方式|联系电话|手机|电话|电子邮箱|邮箱)"
    r"(?:[（(][^）)\n]+[）)])?[ \t]*[：:][ \t]*(?:\n)?([^\n]+(?:\n(?=[^\s#\n])[^\n]+)*)",
    re.M,
)
_INLINE_CONTACT = re.compile(r"(?P<label>联系人|联络人|负责人|联系电话|电话|电子邮箱|邮箱)[：:][ \t]*(?P<value>[^\n，,。；;]+)")
_PHONE = re.compile(r"(?<!\d)(?:1[3-9]\d{9}|0\d{2,3}[- ]?\d{7,8})(?!\d)")
_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_CONTACT_NAME = re.compile(r"[\w·]{2,36}(?:[、/／，,\s]+[\w·]{2,36})*")


def lab_contact_values(content: str, fields: frozenset[str]) -> frozenset[tuple[str, str]]:
    """Project contact fields from the R3 excerpt, retaining source text for citations."""
    values: set[tuple[str, str]] = set()
    entries = [(match["label"], match["value"]) for match in _INLINE_CONTACT.finditer(content)]
    entries.extend(_CONTACT_SECTION.findall(content))
    for label, raw in entries:
        # Structured cells can run onto adjacent layout lines. Only read the
        # contact cell, and keep phone/email values in their original form.
        raw = re.split(r"\n(?=[^\n]+[：:])", raw, maxsplit=1)[0]
        if label in {"联系人", "联络人", "负责人"} and "联系人" in fields:
            for name in re.split(r"[\n、/／，,]+", raw):
                name = re.split(r"[（(：:]|\s+(?=\d)", name.strip(), maxsplit=1)[0].strip()
                if _CONTACT_NAME.fullmatch(name) and not re.search(r"\d|暂无|未公开|电话|邮箱|招募|报名", name):
                    values.add(("联系人", name))
        if "电话" in fields and label not in {"电子邮箱", "邮箱"}:
            values.update(("电话", phone) for phone in _PHONE.findall(raw))
        if "邮箱" in fields and label not in {"手机", "联系电话", "电话"}:
            values.update(("邮箱", address) for address in _EMAIL.findall(raw))
    return frozenset(values)


class PublicLabDirectoryConflict(ValueError):
    """The original row identity does not agree across directory excerpts."""


def public_lab_directory(evidence: list[Evidence]) -> list[tuple[int | None, str, list[Evidence]]]:
    """Keep one public name per original row, with every agreeing source kept.

    Versions that agree on the row (only punctuation/locator differ) still each
    carry a real locator, so all of them stay citable.
    """
    rows: dict[int, tuple[str, list[Evidence]]] = {}
    unnumbered: dict[str, tuple[str, list[Evidence]]] = {}
    for item in evidence:
        content = item.chunk.content
        labels = _LAB_NAME_FIELD.findall(content)
        if not labels:
            match = _LAB_SUBJECT.match(content.partition("\n")[0])
            labels = [match["name"]] if match else []
        if len(labels) != 1:
            continue
        name = labels[0].strip()
        sequences = {int(heading or field) for heading, field in _ROSTER_SEQUENCE.findall(content)}
        if len(sequences) > 1:
            raise PublicLabDirectoryConflict("An excerpt has conflicting original row numbers")
        if sequences:
            sequence = next(iter(sequences))
            previous_name, items = rows.setdefault(sequence, (name, [item]))
            if _lab_key(previous_name) != _lab_key(name):
                raise PublicLabDirectoryConflict("The same original row has different lab names")
            if item not in items:
                items.append(item)
        else:
            previous_name, items = unnumbered.setdefault(_lab_key(name), (name, [item]))
            if item not in items:
                items.append(item)
    numbered_names = {_lab_key(name) for name, _ in rows.values()}
    entries = [
        (number, name, items) for number, (name, items) in sorted(rows.items())
    ] + [
        (None, name, items) for key, (name, items) in unnumbered.items() if key not in numbered_names
    ]
    return [
        (number, name, items) for number, name, items in entries
        if _ROSTER_NAME.fullmatch(name) and not re.search(r"电话|邮箱|报名|招募|接收|名额|截止|\d{7,}", name)
    ]

"""Build/check blocked B8 packages, mirroring existing scoped human signoff.

python -m knowledge_base.processing.build_qinghe_b8 [--check]
Uses existing contracts/parser; never writes approved/ or changes the 8-package
review baseline. Source preflight runs before any output is overwritten.
"""
from __future__ import annotations

import argparse
import asyncio
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.contracts import DocumentMetadata, DocumentPackage, RetrievalRequest
from backend.document_processing import TextDocumentParser
from backend.retrieval.local import LocalBM25Retriever
from knowledge_base.processing import build_beta_policy_review as baseline
from knowledge_base.processing.extract_policy_review import html_units
from knowledge_base.processing.extract_qinghe_labs import extract

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path("knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23")
MAPPING = baseline.REVIEW / "qinghe-b8-source-map.json"
VERSION = "beta-b8-2026-11-23-1"
MAX_CHARS = 16384  # one lab per section; fail rather than silently split a row
CATEGORIES = {"R3": "实验室与科研团队", "R4": "研究方向与公开介绍"}
COLUMNS = {"R3": "ABDEFGH", "R4": "ABCI"}
FIVE_KEYS = ("适用年级", "适用专业", "适用对象", "学院", "适用届别")
APPROVAL_LEDGER = Path("docs/assignment-03/beta/beta-human-review-ledger.md")
LINK_AUDIT = baseline.REVIEW / "qinghe-b8-link-repairs.json"
TECHNICAL_REVIEW = baseline.REVIEW / "qinghe-technical-review.json"
REVIEW_BASELINE = "ea30d7c337a0dd7fe83a95bb175c2e6f8a7bbad0"
REVIEW_BASELINE_SHA256 = {
    "R3": "a74cb3c2d4a776c9cd2edf6b2bc45566e6ff3a170e2718fb0a2b2d43e7d155c4",
    "R4": "56b452722183fd844f1f5cbd702bb5e087002c30418591587b425cc77f81a870",
}
PENDING_TECHNICAL_REVIEW = "pending_group_lead_recheck_after_email_link_repair"
DIGEST_SPEC = {
    "algorithm": "sha256",
    "canonicalization": "UTF-8 JSON; ensure_ascii=false; sort_keys=true; separators=(',', ':'); no trailing newline",
    "excluded_json_pointers": ["/metadata/temporal_notes/technical_review_status"],
}
EMAIL_REPAIRS = {"F11": "lzc@fzu.edu.cn", "F12": "rcheng@fzu.edu.cn",
                 "F23": "qinqinzhou@fzu.edu.cn", "F26": "309568144@qq.com"}
APPROVAL_SECTIONS = {
    "R3": ("08", "5da08293c47754946943b0d09d1841dcf3e6d89837e5e73eb9a54f47f3f33147", "- 组长确认的签核范围："),
    "R4": ("09", "d4abaf59d13fc569381792c7a90fef68ba8a47b5d649fab396205eb51eb969b7", "- 组长限定范围历史签核结论："),
}


def content_digest(package):
    """Hash all reviewed content except the single mutable technical status."""
    content = deepcopy(package)
    del content["metadata"]["temporal_notes"]["technical_review_status"]
    return sha256(json.dumps(content, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode("utf-8")).hexdigest()


def load_technical_review():
    """Read the independent leader decision strictly, never infer approval."""
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate technical review key")
            result[key] = value
        return result
    try:
        record = json.loads((ROOT / TECHNICAL_REVIEW).read_text(encoding="utf-8-sig"),
                            object_pairs_hook=unique_keys)
        header = {"schema_version": 1, "reviewed_on": "2026-12-04", "reviewer": "组长",
                  "decision": "passed", "baseline_commit": REVIEW_BASELINE,
                  "formal_retrieval_release": False, "content_digest_spec": DIGEST_SPEC}
        if (type(record) is not dict or set(record) != set(header) | {"statement", "packages"}
                or type(record["schema_version"]) is not int
                or record["formal_retrieval_release"] is not False
                or any(record[key] != value for key, value in header.items())
                or record["statement"] != "R3、R4技术复核通过；技术复核通过不等于正式检索放行。"
                or type(record["packages"]) is not dict or set(record["packages"]) != set(CATEGORIES)):
            raise ValueError("invalid technical review header")
        for category, entry in record["packages"].items():
            expected = {"package_path": (OUTPUT / f"qinghe-{category.lower()}.json").as_posix(),
                        "baseline_package_sha256": REVIEW_BASELINE_SHA256[category],
                        "technical_review_status": "passed"}
            if (type(entry) is not dict or set(entry) != set(expected) | {"content_sha256"}
                    or any(entry[key] != value for key, value in expected.items())
                    or type(entry["content_sha256"]) is not str or len(entry["content_sha256"]) != 64
                    or any(c not in "0123456789abcdef" for c in entry["content_sha256"])):
                raise ValueError("invalid technical review package entry")
        return record
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"Qinghe technical review record invalid: {exc}") from exc


def verify_technical_content(category, package):
    """Bind the stable digest back to the exact independently reviewed baseline.

    Replacing only the status with its reviewed value reconstructs ea30d7c's
    original UTF-8/indent=2/LF JSON. Thus changing both content and its recorded
    digest cannot silently substitute a different reviewed package. No Git or
    network is needed when rebuilding an exported checkout.
    """
    record = load_technical_review()
    try:
        status = package["metadata"]["temporal_notes"]["technical_review_status"]
        if status not in (PENDING_TECHNICAL_REVIEW, "passed"):
            raise ValueError("unrecognized technical status")
        snapshot = deepcopy(package)
        snapshot["metadata"]["temporal_notes"]["technical_review_status"] = PENDING_TECHNICAL_REVIEW
        raw = (json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if sha256(raw).hexdigest() != REVIEW_BASELINE_SHA256[category]:
            raise ValueError("reviewed baseline SHA mismatch")
        if content_digest(package) != record["packages"][category]["content_sha256"]:
            raise ValueError("reviewed content digest mismatch")
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Qinghe {category} technical review content invalid: {exc}") from exc
    return record["packages"][category]["technical_review_status"]


def scoped_approval(category):
    """Mirror the signed ledger snapshot; never infer a new approval."""
    number, expected_sha, prefix = APPROVAL_SECTIONS[category]
    ledger = (ROOT / APPROVAL_LEDGER).read_text(encoding="utf-8-sig")
    marker = f"## {number} 青禾{category}："
    if ledger.count(marker) != 1:
        raise ValueError("Qinghe scoped approval section missing/ambiguous")
    section = ledger.split(marker, 1)[1].split("\n## ", 1)[0].strip()
    if sha256(section.encode()).hexdigest() != expected_sha:
        raise ValueError("Qinghe scoped approval ledger changed; review before rebuilding")
    scope = next(line[len(prefix):] for line in section.splitlines() if line.startswith(prefix))
    caveats = [line[2:] for line in section.splitlines() if line.startswith((
        "- 需特别保留的语义边界", "- 时效变化提示", "- 分类边界", "- 其他回答边界"))]
    status = verify_technical_content(category, read(OUTPUT / f"qinghe-{category.lower()}.json"))
    return {"human_approved": True, "reviewer": "组长", "reviewed_on": "2026-11-25",
            "decision": "approved_scoped", "scope_limitations": scope, "scope_caveats": caveats,
            "source_ledger": APPROVAL_LEDGER.as_posix(), "source_section": marker,
            "source_section_sha256": expected_sha,
            "technical_review_status": status}


def repair_links(coordinate, value, links):
    """Normalize only four reviewed email hrefs; preserve all other links."""
    repairs, rendered = [], []
    for href in links:
        target = href
        if coordinate in EMAIL_REPAIRS and href == "http://" + EMAIL_REPAIRS[coordinate]:
            if value != EMAIL_REPAIRS[coordinate]:
                raise ValueError("Qinghe email text differs from reviewed repair")
            target = "mailto:" + value
            repairs.append({"original_href": href, "corrected_href": target,
                "reason": "原表将邮箱误标为HTTP；仅修复派生稿的mailto语义，邮箱文本不变",
                "original_file_key": (baseline.REVIEW / "qinghe-labs.xlsx").as_posix(),
                "original_locator": "Sheet1!" + coordinate})
        rendered.append(target)
    return rendered, repairs


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def dump(path, value):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def file_digest(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def prepare():
    # Includes independent raw re-extraction, original/file inventory hashes and
    # blocked gates of the retained candidate baseline; no generation writes.
    asyncio.run(baseline.check())
    parent = DocumentPackage.model_validate(read(baseline.OUTPUT / "qinghe.json"))
    _, audit = extract(ROOT / baseline.REVIEW / "qinghe-labs.xlsx")
    notice, _ = html_units(ROOT / baseline.REVIEW / "qinghe.html")
    cells = {c["cell"]: c for c in audit["cells"]}
    headers = {letter: cells[f"{letter}2"]["value"].replace("\n", " ") for letter in "ABCDEFGHI"}
    approvals = {category: scoped_approval(category) for category in CATEGORIES}
    result = {}
    for category in CATEGORIES:
        meta = parent.metadata.model_dump(mode="json")
        meta.update(title=f"2026—2027学年青禾计划·{CATEGORIES[category]}", category_name=CATEGORIES[category],
                    record_code=parent.metadata.record_code + "-" + category, version_no=VERSION,
                    document_type="年度实验室招募资料" if category == "R3" else "历史公开资源介绍",
                    business_direction_codes=["COLLEGE_RESOURCES"],
                    deadline_on="2026-10-31" if category == "R3" else None,
                    timeliness_verification_status="expired" if category == "R3" else "historical",
                    applicability_raw={"适用年级": "全体本科生；具体实验室另有接收条件",
                        "适用专业": None, "适用对象": "计算机与大数据学院（软件学院）本科生；具体实验室按原行条件",
                        "学院": "福州大学计算机与大数据学院（软件学院）", "适用届别": None},
                    policy_status="2026—2027学年报名已截止；限定历史范围签核已登记，技术修复待复核" if category == "R3" else "2026-10历史公开介绍；限定范围签核已登记，不证明当前方向或招募状态",
                    verification_note="B8按原序号拆分；本包仅" + CATEGORIES[category] + "。原文‘无’按缺失处理；未提供专业/届别不推断。仅镜像2026-11-25组长限定范围签核，修复后待复核；保持blocked。",
                    retrieval_status="blocked")
        meta["temporal_notes"] = {
            "checked_on": "2026-12-02", "beta_domains": ["S4"], **approvals[category],
            "resource_category": category, "source_academic_year": "2026—2027学年",
            "source_record_code": parent.metadata.record_code, "source_version_no": parent.metadata.version_no,
            "source_package": (baseline.OUTPUT / "qinghe.json").as_posix(),
            "split_contract": "B8: R3/R4 two independent packages, 24 chunks each; preserve row IDs",
            "scope_notes": "适用专业/届别原文未明确，不推断不限；全体本科生只指本院，仍看每行接收条件。",
            "deadline_meaning": "通知10月31日前报名，未给具体时刻；2026批次已过期" if category == "R3" else "本包不承担报名流程/资格判断；不得继承招募时效为现行介绍",
            "missing_value_policy": "空白或仅‘无’标为未提供；原始值及坐标保留在原件/审计映射中",
        }
        metadata = DocumentMetadata.model_validate(meta)
        units = []
        for number in range(1, 25):
            row = number + 2
            name = cells[f"B{row}"]["value"].strip()
            context = ("2026—2027学年青禾计划当期记录；学院本科生，仍须符合本行接收条件。2026年10月31日前报名已截止，接收人数是当时计划，不是实时余量；联系渠道未核实当前可达。"
                       if category == "R3" else
                       "以下为2026年10月官方附件中的历史公开介绍，仅供了解当时研究内容和成果；不证明目前招募、资格、名额或联系方式。成果/去向是原表介绍，不保证个人结果。")
            fields, missing, references = [], [], []
            for letter in COLUMNS[category]:
                coordinate = f"{letter}{row}"
                cell = cells.get(coordinate)
                value = cell["value"] if cell else None
                absent = value is None or not value.strip() or value.strip() == "无"
                shown = "未提供（原表为‘无’或空白；不能推断）" if absent else value
                fields.append(f"{headers[letter]}（{coordinate}）：\n{shown}")
                if absent:
                    missing.append(coordinate)
                links = list(dict.fromkeys(([cell["hyperlink"]] if cell and cell["hyperlink"] else []) + audit["wps_rich_text_links"].get(coordinate, [])))
                rendered, repairs = repair_links(coordinate, value, links)
                if not absent:
                    for original, url in zip(links, rendered):
                        fields.append(f"邮箱超链接（{coordinate}；mailto修复，未验证可达）：[{value}]({url})"
                                      if original != url else f"原单元格链接（{coordinate}；未访问或验证）：{url}")
                references.append({"cell": coordinate, "raw_value": value, "missing": absent,
                                   "hyperlinks": links, "raw_value_sha256": sha256((value or "").encode()).hexdigest()})
                if repairs:
                    references[-1].update(rendered_hyperlinks=rendered, link_repairs=repairs)
            if category == "R3":
                # Keep the verified notice verbatim, including the deadline and
                # initial screening/interview steps; the row never invents them.
                fields.append("本批报名及选拔流程（官方通知原文，历史流程）：\n" + "\n".join(u["content"] for u in notice[:7]))
            units.append({"lab_no": number, "heading": f"{category}·实验室序号{number:02d}·{name}",
                          "content": context + "\n\n" + "\n\n".join(fields), "cells": references,
                          "missing_cells": missing, "source_range": f"Sheet1!A{row}:I{row}",
                          "notice_locators": [u["locator"] for u in notice[:7]] if category == "R3" else []})
        text, intervals = "", []
        for unit in units:
            start = len(text)
            text += f"## {unit['heading']}\n\n{unit['content']}\n\n"
            intervals.append((start, len(text), unit))
        result[category] = {"metadata": metadata, "units": units, "text": text, "intervals": intervals,
                            "originals": [f.model_copy(deep=True) for f in parent.files if f.storage_key != parent.chunks[0].source_file_key]}
    return result


def link_audit_for(prepared):
    repairs, counts = [], {}
    for category, data in prepared.items():
        fields = [field for unit in data["units"] for field in unit["cells"]]
        links = [(field, link) for field in fields for link in field["hyperlinks"]]
        changes = [dict(category=category, cell=field["cell"], **repair)
                   for field in fields for repair in field.get("link_repairs", [])]
        repairs.extend(changes)
        counts[category] = {"original_link_occurrences": len(links), "repaired": len(changes),
                            "unchanged": len(links) - len(changes)}
    if {row["cell"] for row in repairs} != set(EMAIL_REPAIRS) or len(repairs) != 4:
        raise ValueError("Qinghe repair inventory must match the four reviewed cells")
    return {"checked_on": "2026-12-02", "original_sha256": file_digest(baseline.REVIEW / "qinghe-labs.xlsx"),
            "original_modified": False, "links_visited": False, "counts": counts, "repairs": repairs}


def package_for(category, data, *, storage_root=None):
    # Builds parse their staged Markdown at the SAME repository-relative key.
    # check() still reads the committed Markdown under ROOT without staging.
    storage_root = ROOT if storage_root is None else Path(storage_root)
    path = OUTPUT / "texts" / f"qinghe-{category.lower()}.md"
    if (storage_root / path).read_text(encoding="utf-8") != data["text"]:
        raise ValueError("B8 Markdown differs from freshly extracted raw fields")
    package = TextDocumentParser(storage_root, max_chunk_chars=MAX_CHARS, file_role="curated").parse_document(path, data["metadata"])
    if len(package.chunks) != 24:
        raise ValueError("B8 requires exactly one complete chunk for each of the 24 labs")
    package.files.extend(data["originals"])
    mappings = []
    original_key = (baseline.REVIEW / "qinghe-labs.xlsx").as_posix()
    notice_key = (baseline.REVIEW / "qinghe.html").as_posix()
    for chunk, (start, end, unit) in zip(package.chunks, data["intervals"]):
        note = json.loads(chunk.locator_note)
        if chunk.chunk_no != unit["lab_no"] or not start <= note["char_start"] < note["char_end"] <= end:
            raise ValueError("B8 lab row or interval mismatch")
        chunk.original_file_key, chunk.original_locator = original_key, unit["source_range"]
        mappings.append({"package": f"qinghe-{category.lower()}.json", "category": category,
            "lab_no": unit["lab_no"], "chunk_no": chunk.chunk_no, "source_file_key": chunk.source_file_key,
            "original_file_key": original_key, "original_sha256": file_digest(Path(original_key)),
            "original_locator": chunk.original_locator, "locator_note": note, "fields": unit["cells"],
            "missing_cells": unit["missing_cells"], "selected_columns": COLUMNS[category],
            "notice": {"original_file_key": notice_key, "sha256": file_digest(Path(notice_key)), "locators": unit["notice_locators"]} if category == "R3" else None})
    verify_technical_content(category, package.model_dump(mode="json"))
    return DocumentPackage.model_validate(package.model_dump(mode="json")), mappings


def manifest_for(packages):
    return {"stage": "pending-review", "package_format": "backend.contracts.DocumentPackage", "checked_on": "2026-12-04",
        "human_approved_packages": 2, "enabled_packages": 0, "total_chunks": 48,
        "technical_review_record": TECHNICAL_REVIEW.as_posix(),
        "supersedes_for_s4": (baseline.OUTPUT / "qinghe.json").as_posix(),
        "notice": "旧35片段混合包仅核验基线；R3/R4限定范围签核及组长技术复核通过，仍blocked，不进入approved。技术复核通过不等于正式检索放行。",
        "packages": [{"package": (OUTPUT / f"qinghe-{c.lower()}.json").as_posix(),
            "record_code": p.metadata.record_code, "category_name": p.metadata.category_name,
            "business_direction_codes": ["COLLEGE_RESOURCES"], "chunk_count": 24,
            "retrieval_status": "blocked", "human_approved": p.metadata.temporal_notes["human_approved"],
            "technical_review_status": p.metadata.temporal_notes["technical_review_status"]} for c, p in packages.items()]}


def build():
    prepared = prepare()  # all raw/metadata/source preflight happens before writes
    audit = link_audit_for(prepared)
    packages, mapping = {}, []
    artifacts = {}
    with TemporaryDirectory(prefix="qinghe-b8-build-") as directory:
        staging = Path(directory)
        for category, data in prepared.items():
            relative = OUTPUT / "texts" / f"qinghe-{category.lower()}.md"
            path = staging / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data["text"], encoding="utf-8", newline="\n")
            package, rows = package_for(category, data, storage_root=staging)
            packages[category] = package
            mapping.extend(rows)
            artifacts[relative] = path.read_bytes()
        if set(packages) != set(CATEGORIES) or len(mapping) != 48:
            raise ValueError("B8 staged generation must contain both packages and all 48 mappings")
        # Serialize every output BEFORE touching the existing artifacts. A late
        # R4 parse/validation or manifest/serialization failure cannot overwrite
        # a good R3 package, Markdown, source map, audit or manifest.
        generated = {OUTPUT / f"qinghe-{c.lower()}.json": p.model_dump(mode="json")
                     for c, p in packages.items()}
        generated.update({MAPPING: mapping, LINK_AUDIT: audit,
                          OUTPUT / "manifest.json": manifest_for(packages)})
        for relative, value in generated.items():
            artifacts[relative] = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    # Publication starts only after every staged package and serialized output
    # passed. This is generation-failure isolation, not a filesystem transaction
    # across multiple files if the OS fails during the following writes.
    for relative, content in artifacts.items():
        target = ROOT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)


def check():
    prepared = prepare()
    packages, mapping = {}, []
    for category, data in prepared.items():
        expected, rows = package_for(category, data)
        path = OUTPUT / f"qinghe-{category.lower()}.json"
        actual = DocumentPackage.model_validate(read(path))
        if actual.metadata.retrieval_status.value != "blocked" or (actual.metadata.temporal_notes or {}).get("human_approved") is not True:
            raise ValueError("B8 must remain blocked and mirror scoped approval with strict boolean true")
        if actual.model_dump(mode="json") != expected.model_dump(mode="json"):
            raise ValueError(f"B8 {category} package differs from raw-derived candidate")
        for file in actual.files:
            if file.sha256 != file_digest(Path(file.storage_key)):
                raise ValueError("B8 package file SHA mismatch")
        packages[category] = actual
        mapping.extend(rows)
    if read(MAPPING) != mapping:
        raise ValueError("B8 raw row/cell mapping mismatch")
    audit = link_audit_for(prepared)
    if read(LINK_AUDIT) != audit:
        raise ValueError("B8 email repair audit mismatch")
    manifest = read(OUTPUT / "manifest.json")
    if (json.dumps(manifest, sort_keys=True) != json.dumps(manifest_for(packages), sort_keys=True)):
        raise ValueError("B8 pending-review manifest mismatch")
    async def isolation():
        store = LocalBM25Retriever(file_root=ROOT)
        counts = []
        for category, package in packages.items():
            result = await store.index_document(package)
            if result.status.value != "indexed" or result.indexed_count != 24 or result.warnings:
                raise ValueError("B8 candidate technical indexing failed")
            ids = [identity for identity, (version, _) in store._chunk_index.items() if version == result.version_id]
            if len(ids) != 24 or store.get_document_metadata(result.version_id) is not None or any(store.get_parsed_chunk(i) is not None for i in ids):
                raise ValueError("B8 blocked metadata/chunk gate failed")
            counts.append({"category": category, "indexed_chunks": 24, "metadata_hidden": True, "chunk_lookups_hidden": 24})
        if await store.retrieve(RetrievalRequest(query="青禾 实验室 报名 方向", business_direction_code="COLLEGE_RESOURCES")):
            raise ValueError("B8 candidates leaked into formal retrieval")
        return counts
    counts = asyncio.run(isolation())
    return {"packages": 2, "chunks": 48, "enabled_packages": 0, "human_approved_packages": 2,
            "approval_basis": APPROVAL_LEDGER.as_posix(), "email_link_audit": audit,
            "technical_review": {"record": TECHNICAL_REVIEW.as_posix(),
                "baseline_commit": REVIEW_BASELINE,
                "packages": {c: {"technical_review_status": "passed",
                    "baseline_package_sha256": REVIEW_BASELINE_SHA256[c],
                    "content_sha256": content_digest(p.model_dump(mode="json"))} for c, p in packages.items()}},
            "raw_labs": 24, "original_sha256": file_digest(baseline.REVIEW / "qinghe-labs.xlsx"), "index_checks": counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check:
        build()
    report = check()
    dump(baseline.DOCS / "qinghe-b8-validation-report.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

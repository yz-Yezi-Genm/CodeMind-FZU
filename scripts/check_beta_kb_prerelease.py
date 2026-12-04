"""Read-only technical acceptance audit for the 9 Beta KB packages (514 chunks).

NEVER modifies any package, manifest, or directory on disk, and NEVER enables
R3/R4 production retrieval or writes to knowledge_base/processed/alpha/approved/.

Verifies all post-Batch-1 technical acceptance items:
1. Manifest consistency, file SHA-256 integrity, and original source locators (514/514 chunks).
2. Total pending-review candidate chunk count == 514 across S1 (310), S2 (127), S3 (29), S4 (48).
3. Legacy 35-chunk mixed Qinghe package is excluded and never double-loaded.
4. Qinghe R3 / R4 are independently registered, preserve expired/historical timeliness,
   contain zero unrepaired ``http://<email>`` hrefs, and pass fail-closed validation
   against ``qinghe-technical-review.json`` while remaining blocked / unreleased.
5. Current disk state (pending-review 9 candidates all blocked; approved/ contains exact
   Batch-1 7 packages / 466 chunks with 0 COLLEGE_RESOURCES hits) AND an in-memory
   dry-run simulation of BM25 loading, indexing, batch enumeration, retrieval, and
   Citation DTO construction for all 9 packages.

Run from repository root:
    python -B -X utf8 -m scripts.check_beta_kb_prerelease
"""
from __future__ import annotations

import asyncio
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from backend.contracts import (
    Citation,
    DocumentPackage,
    RetrievalRequest,
    RetrievalStatus,
)
from backend.retrieval.alpha_corpus import PROJECT_ROOT, load_approved_alpha_retriever
from backend.retrieval.local import LocalBM25Retriever
from knowledge_base.processing import build_qinghe_b8 as qinghe_b8
from scripts.verify_beta_kb_batch1_release import run_batch1_release_verification

BETA_DIR = Path("knowledge_base/processed/alpha/pending-review/beta-2026-11-23")
QINGHE_DIR = Path("knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23")
APPROVED_DIR = Path("knowledge_base/processed/alpha/approved")
LEGACY_QINGHE_PATH = BETA_DIR / "qinghe.json"
PENDING_TECHNICAL_REVIEW = qinghe_b8.PENDING_TECHNICAL_REVIEW
QINGHE_CATEGORIES: dict[str, str] = {"qinghe-r3": "R3", "qinghe-r4": "R4"}
APPROVED_BATCH1_KEYS: frozenset[str] = frozenset({
    "competition",
    "innovation",
    "scholarship",
    "college-scholarship",
    "xinghuo",
    "recommendation",
    "retest",
})
APPROVED_BATCH1_CHUNKS = 466

# (domain, key, rel_path, expected_chunks, expected_timeliness, dry_run_query, direction_code)
SELECTION: tuple[tuple[str, str, str, int, str, str, str], ...] = (
    (
        "S1",
        "competition",
        (BETA_DIR / "competition.json").as_posix(),
        224,
        "current",
        "大学生学科竞赛级别认定 2026年版 直接认定",
        "COMPETITION_RESEARCH",
    ),
    (
        "S1",
        "innovation",
        (BETA_DIR / "innovation.json").as_posix(),
        86,
        "current",
        "创新创业实践与素质拓展学分认定 原始分 团队前八名",
        "COMPETITION_RESEARCH",
    ),
    (
        "S2",
        "scholarship",
        (BETA_DIR / "scholarship.json").as_posix(),
        59,
        "current",
        "本科生奖学金评定管理办法 综合奖学金 综测排名",
        "POLICY_AFFAIRS",
    ),
    (
        "S2",
        "college-scholarship",
        (BETA_DIR / "college-scholarship.json").as_posix(),
        33,
        "expired",
        "院级奖学金 爱国者之星 UPTOP 荣耀计算机",
        "POLICY_AFFAIRS",
    ),
    (
        "S2",
        "xinghuo",
        (BETA_DIR / "xinghuo.json").as_posix(),
        35,
        "expired",
        "星火奖教奖学金 掌中云 每人4000元 30人",
        "POLICY_AFFAIRS",
    ),
    (
        "S3",
        "recommendation",
        (BETA_DIR / "recommendation.json").as_posix(),
        20,
        "expired",
        "2027年推荐优秀应届本科毕业生免试攻读研究生 志愿服务",
        "EDUCATION_CAREER",
    ),
    (
        "S3",
        "retest",
        (BETA_DIR / "retest.json").as_posix(),
        9,
        "expired",
        "2027年接收推免生 直博生 复试方案 预报名",
        "EDUCATION_CAREER",
    ),
    (
        "S4",
        "qinghe-r3",
        (QINGHE_DIR / "qinghe-r3.json").as_posix(),
        24,
        "expired",
        "青禾计划 实验室 报名 联系人 考核方式 EDA创新实验室",
        "COLLEGE_RESOURCES",
    ),
    (
        "S4",
        "qinghe-r4",
        (QINGHE_DIR / "qinghe-r4.json").as_posix(),
        24,
        "historical",
        "青禾计划 研究方向 公开介绍 科研成果 福州大学超算团队",
        "COLLEGE_RESOURCES",
    ),
)

DIRECTIONS: tuple[str, ...] = (
    "COMPETITION_RESEARCH",
    "POLICY_AFFAIRS",
    "EDUCATION_CAREER",
    "COLLEGE_RESOURCES",
)

_BAD_EMAIL_HTTP_HREF = re.compile(r"http://[^\s)\]>]+@[^\s)\]>]+", re.IGNORECASE)
_MAILTO_HREF = re.compile(r"mailto:[^\s)\]>]+@[^\s)\]>]+", re.IGNORECASE)


def _sha256_file(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _verify_qinghe_technical_review(
    key: str,
    rel_path: str,
    record_code: str,
    raw_package: dict[str, object],
    tech_review_status: object,
) -> tuple[bool, dict[str, object] | None]:
    """Validate Qinghe R3/R4 technical_review_status fail-closed against the leader record.

    Returns ``(is_technical_blocker, verified_entry_or_none)``.
    - ``PENDING_TECHNICAL_REVIEW`` remains a technical review blocker.
    - ``"passed"`` closes the technical review blocker ONLY when the independent
      leader review record exists, passes strict header/identity/reviewer/date
      checks, and matches both the baseline SHA-256 and canonical content digest.
    - Any missing/tampered record, digest mismatch, or forged status raises.
    """
    category = QINGHE_CATEGORIES[key]
    if tech_review_status == PENDING_TECHNICAL_REVIEW:
        return True, None
    if tech_review_status != "passed":
        raise RuntimeError(
            f"Unrecognized or forged technical_review_status for {key}: {tech_review_status!r}"
        )
    try:
        review_record = qinghe_b8.load_technical_review()
        snapshot = deepcopy(raw_package)
        snapshot["metadata"]["temporal_notes"]["technical_review_status"] = PENDING_TECHNICAL_REVIEW
        baseline_raw = (json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        actual_baseline_sha = sha256(baseline_raw).hexdigest()
        actual_content_sha = qinghe_b8.content_digest(raw_package)
    except (ValueError, KeyError, TypeError) as exc:
        raise RuntimeError(f"Qinghe technical review verification failed for {key}: {exc}") from exc

    pkg_entry = review_record["packages"][category]
    expected_record_code = f"计算机学院-2026-青禾计划-{category}"
    if (
        review_record.get("reviewer") != "组长"
        or not isinstance(review_record.get("reviewed_on"), str)
        or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", review_record["reviewed_on"])
        or review_record.get("decision") != "passed"
        or review_record.get("formal_retrieval_release") is not False
        or pkg_entry.get("package_path") != rel_path
        or pkg_entry.get("technical_review_status") != "passed"
        or actual_baseline_sha != pkg_entry.get("baseline_package_sha256")
        or actual_content_sha != pkg_entry.get("content_sha256")
        or record_code != expected_record_code
    ):
        raise RuntimeError(f"Qinghe technical review record identity/status/digest mismatch for {key}")

    return False, {
        "category": category,
        "record_path": qinghe_b8.TECHNICAL_REVIEW.as_posix(),
        "reviewer": review_record["reviewer"],
        "reviewed_on": review_record["reviewed_on"],
        "decision": review_record["decision"],
        "formal_retrieval_release": review_record["formal_retrieval_release"],
        "statement": review_record["statement"],
        "package_path": pkg_entry["package_path"],
        "baseline_package_sha256": pkg_entry["baseline_package_sha256"],
        "content_sha256": pkg_entry["content_sha256"],
        "technical_review_status": "passed",
    }


def _check_manifest_and_legacy_exclusion() -> dict[str, object]:
    beta_manifest = json.loads((PROJECT_ROOT / BETA_DIR / "manifest.json").read_bytes())
    qinghe_manifest = json.loads((PROJECT_ROOT / QINGHE_DIR / "manifest.json").read_bytes())

    if beta_manifest.get("enabled_packages") != 0:
        raise RuntimeError("beta manifest enabled_packages must be 0")
    if beta_manifest.get("human_approved_packages") != 7:
        raise RuntimeError("beta manifest human_approved_packages must be 7")
    if qinghe_manifest.get("enabled_packages") != 0:
        raise RuntimeError("qinghe manifest enabled_packages must be 0")
    if qinghe_manifest.get("human_approved_packages") != 2:
        raise RuntimeError("qinghe manifest human_approved_packages must be 2")
    if qinghe_manifest.get("supersedes_for_s4") != LEGACY_QINGHE_PATH.as_posix():
        raise RuntimeError("qinghe manifest supersedes_for_s4 mismatch")

    legacy_pkg = DocumentPackage.model_validate_json((PROJECT_ROOT / LEGACY_QINGHE_PATH).read_bytes())
    legacy_row = next(r for r in beta_manifest["packages"] if r["key"] == "qinghe")
    if (
        len(legacy_pkg.chunks) != 35
        or legacy_pkg.metadata.retrieval_status != RetrievalStatus.BLOCKED
        or (legacy_pkg.metadata.temporal_notes or {}).get("human_approved") is not False
        or legacy_row.get("human_approved") is not False
        or legacy_row.get("retrieval_status") != "blocked"
    ):
        raise RuntimeError("legacy 35-chunk Qinghe baseline status invalid")

    by_path: dict[str, dict[str, object]] = {}
    for label, rows in (
        ("beta-2026-11-23/manifest.json", beta_manifest["packages"]),
        ("qinghe-b8-2026-11-23/manifest.json", qinghe_manifest["packages"]),
    ):
        seen_local: set[str] = set()
        for row in rows:
            pkg_key = row["package"]
            if pkg_key in seen_local or pkg_key in by_path:
                raise RuntimeError(f"Duplicate package entry across manifests ({label}): {pkg_key}")
            seen_local.add(pkg_key)
            by_path[pkg_key] = row

    selected_paths = {row[2] for row in SELECTION}
    if LEGACY_QINGHE_PATH.as_posix() in selected_paths:
        raise RuntimeError("Legacy 35-chunk Qinghe package must never appear in 9-package selection")
    expected_manifest_paths = selected_paths | {LEGACY_QINGHE_PATH.as_posix()}
    if set(by_path) != expected_manifest_paths:
        raise RuntimeError("Manifest package set does not match expected 9 candidates + legacy baseline")

    return {
        "beta_manifest_packages": len(beta_manifest["packages"]),
        "beta_manifest_human_approved": beta_manifest["human_approved_packages"],
        "beta_manifest_enabled": beta_manifest["enabled_packages"],
        "qinghe_manifest_packages": len(qinghe_manifest["packages"]),
        "qinghe_manifest_human_approved": qinghe_manifest["human_approved_packages"],
        "qinghe_manifest_enabled": qinghe_manifest["enabled_packages"],
        "supersedes_for_s4": qinghe_manifest["supersedes_for_s4"],
        "legacy_qinghe_chunks": len(legacy_pkg.chunks),
        "legacy_qinghe_human_approved": False,
        "legacy_qinghe_retrieval_status": legacy_pkg.metadata.retrieval_status.value,
        "legacy_qinghe_in_selection": False,
        "manifest_by_path": by_path,
    }


async def run_prerelease_audit() -> dict[str, object]:
    manifest_info = _check_manifest_and_legacy_exclusion()
    manifest_by_path: dict[str, dict[str, object]] = manifest_info.pop("manifest_by_path")  # type: ignore[assignment]

    blocked_store = LocalBM25Retriever(file_root=PROJECT_ROOT)
    dry_run_store = LocalBM25Retriever(file_root=PROJECT_ROOT)

    domain_chunks = {"S1": 0, "S2": 0, "S3": 0, "S4": 0}
    seen_record_codes: set[str] = set()
    seen_version_ids: set[str] = set()
    package_reports: list[dict[str, object]] = []
    loaded_dry_run_packages: dict[str, tuple[DocumentPackage, str, str, str]] = {}
    qinghe_technical_review_entries: dict[str, dict[str, object]] = {}

    for domain, key, rel_path, expected_chunks, expected_timeliness, query, direction in SELECTION:
        pkg_path = PROJECT_ROOT / rel_path
        raw_bytes = pkg_path.read_bytes()
        pkg_sha256 = sha256(raw_bytes).hexdigest()
        raw_package = json.loads(raw_bytes.decode("utf-8"))
        pkg = DocumentPackage.model_validate(raw_package)
        meta = pkg.metadata
        tn = meta.temporal_notes or {}

        # 1. Manifest consistency
        mrow = manifest_by_path.get(rel_path)
        if mrow is None:
            raise RuntimeError(f"Package missing from manifest: {rel_path}")
        if (
            mrow.get("record_code") != meta.record_code
            or mrow.get("chunk_count") != expected_chunks
            or mrow.get("retrieval_status") != "blocked"
            or mrow.get("human_approved") is not True
        ):
            raise RuntimeError(f"Manifest row mismatch for {key}: {mrow}")

        if meta.record_code in seen_record_codes:
            raise RuntimeError(f"Duplicate record_code in 9-package selection: {meta.record_code}")
        seen_record_codes.add(meta.record_code)

        if len(pkg.chunks) != expected_chunks:
            raise RuntimeError(f"Chunk count mismatch for {key}: {len(pkg.chunks)} != {expected_chunks}")
        if meta.timeliness_verification_status.value != expected_timeliness:
            raise RuntimeError(f"Timeliness mismatch for {key}: {meta.timeliness_verification_status.value}")
        if meta.retrieval_status != RetrievalStatus.BLOCKED:
            raise RuntimeError(f"Package must remain blocked on disk: {key}")
        if tn.get("human_approved") is not True:
            raise RuntimeError(f"Package must have human_approved=True: {key}")

        # 2. File existence & SHA-256 verification
        file_keys = {f.storage_key for f in pkg.files}
        verified_files = 0
        for pf in pkg.files:
            disk_file = (PROJECT_ROOT / pf.storage_key).resolve(strict=True)
            if not disk_file.is_relative_to(PROJECT_ROOT) or not disk_file.is_file():
                raise RuntimeError(f"ParsedFile outside repo or missing: {pf.storage_key}")
            if not pf.sha256 or _sha256_file(disk_file) != pf.sha256:
                raise RuntimeError(f"SHA-256 mismatch for {pf.storage_key}")
            verified_files += 1

        # 3. Original source locator & char-span check for every chunk
        md_cache: dict[str, str] = {}
        chunks_with_locator = 0
        chunks_with_original_locator = 0
        bad_email_hrefs = 0
        mailto_hrefs = 0
        for chunk in pkg.chunks:
            if chunk.source_file_key not in file_keys:
                raise RuntimeError(f"Missing source_file_key in files: {key}#{chunk.chunk_no}")
            if not chunk.original_file_key or chunk.original_file_key not in file_keys:
                raise RuntimeError(f"Missing original_file_key in files: {key}#{chunk.chunk_no}")
            if not chunk.locator or not chunk.locator.strip():
                raise RuntimeError(f"Missing locator: {key}#{chunk.chunk_no}")
            if not chunk.original_locator or not chunk.original_locator.strip():
                raise RuntimeError(f"Missing original_locator: {key}#{chunk.chunk_no}")
            chunks_with_locator += 1
            chunks_with_original_locator += 1

            note = json.loads(chunk.locator_note or "{}")
            start, end = note.get("char_start"), note.get("char_end")
            if chunk.source_file_key not in md_cache:
                md_cache[chunk.source_file_key] = (PROJECT_ROOT / chunk.source_file_key).read_text(encoding="utf-8")
            md_text = md_cache[chunk.source_file_key]
            if not (
                type(start) is int
                and type(end) is int
                and 0 <= start < end <= len(md_text)
                and md_text[start:end] == chunk.content
            ):
                raise RuntimeError(f"Chunk char span mismatch: {key}#{chunk.chunk_no}")

            bad_email_hrefs += len(_BAD_EMAIL_HTTP_HREF.findall(chunk.content))
            mailto_hrefs += len(_MAILTO_HREF.findall(chunk.content))

        if key == "qinghe-r3" and (bad_email_hrefs != 0 or mailto_hrefs < 4):
            raise RuntimeError(f"R3 email link repair check failed: bad={bad_email_hrefs}, mailto={mailto_hrefs}")

        # 4. Current blocked index check
        blocked_res = await blocked_store.index_document(pkg)
        if (
            blocked_res.status.value != "indexed"
            or blocked_res.warnings
            or blocked_res.indexed_count != expected_chunks
        ):
            raise RuntimeError(f"Blocked offline indexing failed for {key}: {blocked_res}")
        vid_str = str(blocked_res.version_id)
        if vid_str in seen_version_ids:
            raise RuntimeError(f"Duplicate version_id: {vid_str}")
        seen_version_ids.add(vid_str)
        if blocked_store.get_document_metadata(blocked_res.version_id) is not None:
            raise RuntimeError(f"Blocked metadata leaked for {key}")
        stored_chunk_ids = [
            cid for cid, (vid, _) in blocked_store._chunk_index.items()
            if vid == blocked_res.version_id
        ]
        if len(stored_chunk_ids) != expected_chunks:
            raise RuntimeError(f"Blocked stored chunk count mismatch for {key}")
        if any(blocked_store.get_parsed_chunk(cid) is not None for cid in stored_chunk_ids):
            raise RuntimeError(f"Blocked chunk lookup leaked for {key}")

        # 5. In-memory enabled dry-run validation & indexing (ZERO disk writes)
        dry_meta = meta.model_copy(update={"retrieval_status": RetrievalStatus.ENABLED})
        dry_meta = type(meta).model_validate(dry_meta.model_dump())
        dry_pkg = DocumentPackage(metadata=dry_meta, files=list(pkg.files), chunks=list(pkg.chunks))
        dry_res = await dry_run_store.index_document(dry_pkg)
        if (
            dry_res.status.value != "indexed"
            or dry_res.warnings
            or dry_res.indexed_count != expected_chunks
        ):
            raise RuntimeError(f"Dry-run enabled indexing failed for {key}: {dry_res}")

        loaded_dry_run_packages[key] = (dry_pkg, vid_str, query, direction)
        domain_chunks[domain] += expected_chunks

        tech_review_status = tn.get("technical_review_status")
        approved_in_batch1 = key in APPROVED_BATCH1_KEYS
        blockers: list[str] = (
            []
            if approved_in_batch1
            else ["尚未获组长最终正式放行授权（当前仍位于 pending-review/ 且 retrieval_status=blocked，未进入 approved/）"]
        )
        if key in QINGHE_CATEGORIES:
            is_tech_blocker, verified_entry = _verify_qinghe_technical_review(
                key=key,
                rel_path=rel_path,
                record_code=meta.record_code,
                raw_package=raw_package,
                tech_review_status=tech_review_status,
            )
            if is_tech_blocker:
                blockers.insert(0, f"temporal_notes.technical_review_status={tech_review_status}（待组长复核确认关闭）")
            elif verified_entry is not None:
                qinghe_technical_review_entries[QINGHE_CATEGORIES[key]] = verified_entry
        elif tech_review_status is not None:
            blockers.insert(0, f"temporal_notes.technical_review_status={tech_review_status}（待组长复核确认关闭）")

        package_reports.append({
            "key": key,
            "domain": domain,
            "record_code": meta.record_code,
            "version_no": meta.version_no,
            "version_id": vid_str,
            "package": rel_path,
            "package_sha256": pkg_sha256,
            "category_name": meta.category_name,
            "business_direction_codes": list(meta.business_direction_codes),
            "timeliness_verification_status": meta.timeliness_verification_status.value,
            "source_verification_status": meta.source_verification_status.value,
            "extraction_status": meta.extraction_status.value,
            "v1_inclusion_status": meta.v1_inclusion_status.value,
            "retrieval_status_on_disk": meta.retrieval_status.value,
            "approved_in_batch1": approved_in_batch1,
            "human_approved": tn.get("human_approved"),
            "technical_review_status": tech_review_status,
            "files_verified": verified_files,
            "chunks": expected_chunks,
            "chunks_with_locator": chunks_with_locator,
            "chunks_with_original_locator": chunks_with_original_locator,
            "bad_email_http_hrefs": bad_email_hrefs,
            "mailto_hrefs": mailto_hrefs,
            "dry_run_enabled_schema_valid": True,
            "dry_run_indexed_chunks": dry_res.indexed_count,
            "remaining_blockers": blockers,
        })

    # Verify blocked store has 0 formal hits & 0 enumerated docs
    blocked_hits = {
        direction: len(
            await blocked_store.retrieve(
                RetrievalRequest(query="竞赛 奖学金 推免 青禾 实验室", business_direction_code=direction)
            )
        )
        for direction in DIRECTIONS
    }
    if any(blocked_hits.values()) or blocked_store.list_document_metadata():
        raise RuntimeError("Blocked store leaked hits or enumerated metadata")

    # Verify pending-review/ directories load 0 packages via formal loader
    for pending_dir in (BETA_DIR, QINGHE_DIR):
        _, pending_report = await load_approved_alpha_retriever(
            corpus_dir=PROJECT_ROOT / pending_dir,
            file_root=PROJECT_ROOT,
            allow_missing=False,
        )
        if pending_report.loaded_packages or pending_report.total_indexed_chunks != 0:
            raise RuntimeError(f"Formal loader accepted blocked pending-review packages in {pending_dir}")

    # Verify formal approved/ directory matches exact Batch-1 release (per-package
    # manifest keys, record_code, chunk_count, SHA-256, 1-field diff, real BM25 & S4=0)
    batch1_result = await run_batch1_release_verification()
    approved_root = PROJECT_ROOT / APPROVED_DIR
    approved_retriever, approved_report = await load_approved_alpha_retriever(
        corpus_dir=approved_root,
        file_root=PROJECT_ROOT,
        allow_missing=False,
    )
    if (
        batch1_result["loaded_packages"] != len(APPROVED_BATCH1_KEYS)
        or batch1_result["total_indexed_chunks"] != APPROVED_BATCH1_CHUNKS
        or len(approved_report.loaded_packages) != len(APPROVED_BATCH1_KEYS)
        or approved_report.skipped_packages
        or approved_report.total_indexed_chunks != APPROVED_BATCH1_CHUNKS
        or any(res.status.value != "indexed" or res.warnings for res in approved_report.index_results)
    ):
        raise RuntimeError(f"approved/ Batch-1 load mismatch: {approved_report}")
    approved_s4_metas = approved_retriever.list_document_metadata(business_direction_code="COLLEGE_RESOURCES")
    approved_s4_hits = len(
        await approved_retriever.retrieve(
            RetrievalRequest(query="青禾计划 实验室 研究方向 报名", business_direction_code="COLLEGE_RESOURCES")
        )
    )
    if approved_s4_hits != 0 or approved_s4_metas:
        raise RuntimeError("Unreleased S4 Qinghe packages leaked into approved/ retrieval")

    # Verify dry-run store batch enumeration & BM25 retrieval + Citation construction for all 9 packages
    enum_metas = dry_run_store.list_document_metadata()
    if len(enum_metas) != 9:
        raise RuntimeError(f"Expected 9 enumerated packages in dry-run, got {len(enum_metas)}")
    enum_total_chunks = sum(
        len(dry_run_store.list_parsed_chunks(record_code=m.record_code, version_no=m.version_no))
        for m in enum_metas
    )
    if enum_total_chunks != 514:
        raise RuntimeError(f"Expected 514 enumerated chunks in dry-run, got {enum_total_chunks}")

    r3_enum = dry_run_store.list_document_metadata(
        business_direction_code="COLLEGE_RESOURCES",
        category_name="实验室与科研团队",
    )
    r4_enum = dry_run_store.list_document_metadata(
        business_direction_code="COLLEGE_RESOURCES",
        category_name="研究方向与公开介绍",
    )
    if (
        len(r3_enum) != 1
        or r3_enum[0].record_code != "计算机学院-2026-青禾计划-R3"
        or r3_enum[0].timeliness_verification_status.value != "expired"
        or len(r4_enum) != 1
        or r4_enum[0].record_code != "计算机学院-2026-青禾计划-R4"
        or r4_enum[0].timeliness_verification_status.value != "historical"
    ):
        raise RuntimeError("R3/R4 independent enumeration or timeliness check failed")

    dry_run_citation_checks: list[dict[str, object]] = []
    for report_row in package_reports:
        key = str(report_row["key"])
        dry_pkg, expected_vid, query, direction = loaded_dry_run_packages[key]
        hits = await dry_run_store.retrieve(
            RetrievalRequest(query=query, business_direction_code=direction, top_k=5)
        )
        matched_hit = next((h for h in hits if str(h.version_id) == expected_vid), None)
        if matched_hit is None:
            raise RuntimeError(f"Dry-run BM25 failed to retrieve {key} in Top-5 for query={query!r}")
        rank = next(idx for idx, h in enumerate(hits, 1) if str(h.version_id) == expected_vid)
        if rank != 1:
            raise RuntimeError(f"Dry-run BM25 requires Rank #1 for {key}, got rank={rank} for query={query!r}")

        # Construct strict Citation DTO from RetrievedChunk
        citation = Citation(
            document_id=matched_hit.document_id,
            version_id=matched_hit.version_id,
            chunk_id=matched_hit.chunk_id,
            title=matched_hit.title,
            publisher=matched_hit.publisher,
            source_url=matched_hit.source_url,
            published_on=matched_hit.published_on,
            effective_on=matched_hit.effective_on,
            locator=matched_hit.locator,
            original_locator=matched_hit.original_locator,
            excerpt=matched_hit.content[:200],
            source_verification_status=matched_hit.source_verification_status,
            timeliness_verification_status=matched_hit.timeliness_verification_status,
            retrieval_status=matched_hit.retrieval_status,
        )
        parsed = dry_run_store.get_parsed_chunk(matched_hit.chunk_id)
        meta_lookup = dry_run_store.get_document_metadata(matched_hit.version_id)
        if (
            parsed is None
            or meta_lookup is None
            or not citation.locator
            or not citation.original_locator
            or citation.title != meta_lookup.title
            or citation.source_url != meta_lookup.source_url
            or citation.locator != parsed.locator
            or citation.original_locator != parsed.original_locator
            or citation.excerpt != parsed.content[:200]
        ):
            raise RuntimeError(f"Dry-run Citation/lookup check failed for {key}")

        report_row["dry_run_bm25_rank"] = rank
        report_row["dry_run_bm25_score"] = round(matched_hit.score, 4)
        report_row["dry_run_citation_valid"] = True
        dry_run_citation_checks.append({
            "key": key,
            "query": query,
            "direction": direction,
            "rank": rank,
            "score": round(matched_hit.score, 4),
            "locator": citation.locator,
            "original_locator": citation.original_locator,
            "timeliness": citation.timeliness_verification_status.value,
        })

    return {
        "audit_date": "2026-12-04",
        "mode": "read_only_prerelease_audit_and_in_memory_dry_run",
        "packages_selected": len(package_reports),
        "total_chunks": sum(domain_chunks.values()),
        "domain_chunks": domain_chunks,
        "approved_dir_packages_on_disk": len(approved_report.loaded_packages),
        "approved_indexed_chunks_on_disk": approved_report.total_indexed_chunks,
        "approved_s4_hits_on_disk": approved_s4_hits,
        "approved_s4_enumerated_on_disk": len(approved_s4_metas),
        "enabled_packages_on_disk": len(approved_report.loaded_packages),
        "pending_enabled_packages_on_disk": 0,
        "r3_r4_released_on_disk": False,
        "human_approved_packages_on_disk": sum(1 for r in package_reports if r["human_approved"] is True),
        "blocked_formal_hits": blocked_hits,
        "manifest_and_legacy_exclusion": manifest_info,
        "r3_r4_independent_check": {
            "r3_record_code": r3_enum[0].record_code,
            "r3_category": r3_enum[0].category_name,
            "r3_timeliness": r3_enum[0].timeliness_verification_status.value,
            "r3_chunks": 24,
            "r4_record_code": r4_enum[0].record_code,
            "r4_category": r4_enum[0].category_name,
            "r4_timeliness": r4_enum[0].timeliness_verification_status.value,
            "r4_chunks": 24,
        },
        "qinghe_technical_review": {
            "record_path": qinghe_b8.TECHNICAL_REVIEW.as_posix(),
            "technical_review_passed": (
                len(qinghe_technical_review_entries) == 2
                and all(e["technical_review_status"] == "passed" for e in qinghe_technical_review_entries.values())
            ),
            "formal_retrieval_release": False,
            "packages": qinghe_technical_review_entries,
        },
        "dry_run_summary": {
            "enumerated_packages": len(enum_metas),
            "enumerated_chunks": enum_total_chunks,
            "legacy_qinghe_loaded": False,
            "packages_retrieved_in_top5": len(dry_run_citation_checks),
            "packages_retrieved_at_rank1": len(dry_run_citation_checks),
            "citations_validated": len(dry_run_citation_checks),
        },
        "dry_run_citation_checks": dry_run_citation_checks,
        "packages": package_reports,
    }


def main() -> None:
    report = asyncio.run(run_prerelease_audit())
    sys.stdout.buffer.write((json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()

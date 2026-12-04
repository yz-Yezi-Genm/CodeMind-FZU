"""Real formal-release acceptance check for Beta Batch-1 approved/ corpus (7 packages, 466 chunks).

Uses ``load_approved_alpha_retriever(allow_missing=False)`` directly on
``knowledge_base/processed/alpha/approved/`` (NO in-memory dry-run).

Verifies:
1. Exact 7 Batch-1 packages (466 chunks) loaded with IndexingStatus.INDEXED, 0 warnings, 0 skipped.
2. Each approved/<key>.json matches pending-review/beta-2026-11-23/<key>.json identically
   except metadata.retrieval_status ('blocked' -> 'enabled'), and pending-review/ stays blocked.
3. Unreleased packages (qinghe-r3, qinghe-r4, legacy 35-chunk qinghe) are absent from approved/
   and return 0 formal hits on COLLEGE_RESOURCES.
4. Real BM25 retrieval across all 4 business directions, strict Citation DTO construction,
   original source locator verification, and preserved timeliness_verification_status.

Run from repository root:
    python -B -X utf8 -m scripts.verify_beta_kb_batch1_release
"""
from __future__ import annotations

import asyncio
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from backend.contracts import (
    Citation,
    DocumentPackage,
    IndexingStatus,
    RetrievalRequest,
    RetrievalStatus,
)
from backend.retrieval.alpha_corpus import (
    DEFAULT_APPROVED_DIR,
    PROJECT_ROOT,
    load_approved_alpha_retriever,
)

PENDING_BETA_DIR = PROJECT_ROOT / "knowledge_base/processed/alpha/pending-review/beta-2026-11-23"
PENDING_QINGHE_DIR = PROJECT_ROOT / "knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23"

# (domain, key, expected_chunks, expected_timeliness, direction_code, query)
BATCH1_SPEC: tuple[tuple[str, str, int, str, str, str], ...] = (
    ("S1", "competition", 224, "current", "COMPETITION_RESEARCH", "大学生学科竞赛级别认定 2026年版 直接认定"),
    ("S1", "innovation", 86, "current", "COMPETITION_RESEARCH", "创新创业实践与素质拓展学分认定 原始分 团队前八名"),
    ("S2", "scholarship", 59, "current", "POLICY_AFFAIRS", "本科生奖学金评定管理办法 综合奖学金 综测排名"),
    ("S2", "college-scholarship", 33, "expired", "POLICY_AFFAIRS", "院级奖学金 爱国者之星 UPTOP 荣耀计算机"),
    ("S2", "xinghuo", 35, "expired", "POLICY_AFFAIRS", "星火奖教奖学金 掌中云 每人4000元 30人"),
    ("S3", "recommendation", 20, "expired", "EDUCATION_CAREER", "2027年推荐优秀应届本科毕业生免试攻读研究生 志愿服务"),
    ("S3", "retest", 9, "expired", "EDUCATION_CAREER", "2027年接收推免生 直博生 复试方案 预报名"),
)

UNRELEASED_PENDING_FILES: tuple[Path, ...] = (
    PENDING_QINGHE_DIR / "qinghe-r3.json",
    PENDING_QINGHE_DIR / "qinghe-r4.json",
    PENDING_BETA_DIR / "qinghe.json",
)


def _sha256_bytes(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


async def run_batch1_release_verification() -> dict[str, object]:
    manifest_path = DEFAULT_APPROVED_DIR / "manifest.json"
    if not manifest_path.is_file():
        raise RuntimeError("Missing approved/manifest.json")
    manifest = json.loads(manifest_path.read_bytes())

    # 1. Verify approved/ directory exact JSON inventory & manifest header
    approved_rel_jsons = sorted(
        p.relative_to(DEFAULT_APPROVED_DIR).as_posix() for p in DEFAULT_APPROVED_DIR.rglob("*.json")
    )
    expected_keys = {row[1] for row in BATCH1_SPEC}
    expected_rel_jsons = sorted(["manifest.json", *(f"{k}.json" for k in expected_keys)])
    if approved_rel_jsons != expected_rel_jsons:
        raise RuntimeError(f"approved/ JSON inventory mismatch: {approved_rel_jsons}")
    if (
        manifest.get("stage") != "approved"
        or manifest.get("enabled_packages") != 7
        or manifest.get("human_approved_packages") != 7
        or manifest.get("total_chunks") != 466
        or len(manifest.get("packages", [])) != 7
    ):
        raise RuntimeError("approved/manifest.json header mismatch")

    manifest_by_key = {row["key"]: row for row in manifest["packages"]}
    if set(manifest_by_key) != expected_keys:
        raise RuntimeError("approved/manifest.json package keys mismatch")

    # 2. Load real approved corpus via load_approved_alpha_retriever(allow_missing=False)
    retriever, report = await load_approved_alpha_retriever(
        corpus_dir=DEFAULT_APPROVED_DIR,
        file_root=PROJECT_ROOT,
        allow_missing=False,
    )
    if (
        not report.corpus_dir.is_dir()
        or len(report.loaded_packages) != 7
        or report.skipped_packages
        or report.total_indexed_chunks != 466
        or len(report.index_results) != 7
    ):
        raise RuntimeError(f"Formal loader report mismatch: {report}")
    for idx_res in report.index_results:
        if idx_res.status != IndexingStatus.INDEXED or idx_res.warnings or idx_res.indexed_count != idx_res.chunk_count:
            raise RuntimeError(f"Incomplete formal index result: {idx_res}")

    # 3. Verify pending-review originals remain blocked & approved copies only flipped retrieval_status
    for unreleased in UNRELEASED_PENDING_FILES:
        pkg = DocumentPackage.model_validate_json(unreleased.read_bytes())
        if pkg.metadata.retrieval_status != RetrievalStatus.BLOCKED:
            raise RuntimeError(f"Unreleased pending package is not blocked: {unreleased}")

    idx_by_record_version = {}
    for idx_res in report.index_results:
        meta = retriever.get_document_metadata(idx_res.version_id)
        if meta is None:
            raise RuntimeError(f"Metadata missing for indexed version {idx_res.version_id}")
        idx_by_record_version[(meta.record_code, meta.version_no)] = idx_res

    package_results: list[dict[str, object]] = []
    version_id_by_key: dict[str, str] = {}
    for domain, key, expected_chunks, expected_timeliness, _, _ in BATCH1_SPEC:
        approved_file = DEFAULT_APPROVED_DIR / f"{key}.json"
        pending_file = PENDING_BETA_DIR / f"{key}.json"
        approved_raw = json.loads(approved_file.read_bytes())
        pending_raw = json.loads(pending_file.read_bytes())
        idx_res = idx_by_record_version.get(
            (approved_raw["metadata"]["record_code"], approved_raw["metadata"]["version_no"])
        )
        if idx_res is None:
            raise RuntimeError(f"Indexed version missing for {key}")

        if pending_raw["metadata"]["retrieval_status"] != "blocked":
            raise RuntimeError(f"Pending original modified from blocked: {key}")
        if approved_raw["metadata"]["retrieval_status"] != "enabled":
            raise RuntimeError(f"Approved copy is not enabled: {key}")

        # Verify ONLY metadata.retrieval_status changed between pending and approved copy
        pending_copy = deepcopy(pending_raw)
        pending_copy["metadata"]["retrieval_status"] = "enabled"
        if pending_copy != approved_raw:
            raise RuntimeError(f"Approved copy differs from pending original beyond retrieval_status: {key}")

        pkg_sha = _sha256_bytes(approved_file)
        mrow = manifest_by_key[key]
        if (
            mrow.get("package_sha256") != pkg_sha
            or mrow.get("chunk_count") != expected_chunks
            or mrow.get("timeliness_verification_status") != expected_timeliness
            or mrow.get("retrieval_status") != "enabled"
            or mrow.get("human_approved") is not True
        ):
            raise RuntimeError(f"Manifest entry mismatch for {key}")

        meta = retriever.get_document_metadata(idx_res.version_id)
        if meta is None or meta.retrieval_status != RetrievalStatus.ENABLED:
            raise RuntimeError(f"Metadata lookup failed for enabled package {key}")
        if meta.timeliness_verification_status.value != expected_timeliness:
            raise RuntimeError(f"Timeliness drifted for {key}: {meta.timeliness_verification_status.value}")

        chunks = retriever.list_parsed_chunks(idx_res.version_id)
        if len(chunks) != expected_chunks:
            raise RuntimeError(f"list_parsed_chunks count mismatch for {key}: {len(chunks)}")

        version_id_by_key[key] = str(idx_res.version_id)
        package_results.append({
            "key": key,
            "domain": domain,
            "record_code": meta.record_code,
            "version_no": meta.version_no,
            "version_id": str(idx_res.version_id),
            "approved_package": approved_file.relative_to(PROJECT_ROOT).as_posix(),
            "package_sha256": pkg_sha,
            "chunks": len(chunks),
            "timeliness_verification_status": meta.timeliness_verification_status.value,
            "retrieval_status": meta.retrieval_status.value,
            "human_approved": (meta.temporal_notes or {}).get("human_approved"),
            "pending_original_blocked": True,
        })

    # 4. Verify batch enumeration on real approved retriever
    enumerated_metas = retriever.list_document_metadata()
    if len(enumerated_metas) != 7:
        raise RuntimeError(f"Expected 7 enumerated approved packages, got {len(enumerated_metas)}")
    if retriever.list_document_metadata(business_direction_code="COLLEGE_RESOURCES"):
        raise RuntimeError("COLLEGE_RESOURCES must have 0 approved packages in Batch 1")

    # 5. Real BM25 retrieval across all 4 business directions + Citation DTO validation
    retrieval_records: list[dict[str, object]] = []
    for domain, key, _, expected_timeliness, direction, query in BATCH1_SPEC:
        hits = await retriever.retrieve(
            RetrievalRequest(query=query, business_direction_code=direction, top_k=5)
        )
        expected_vid = version_id_by_key[key]
        matched_idx_hit = next(
            ((idx, h) for idx, h in enumerate(hits, 1) if str(h.version_id) == expected_vid),
            None,
        )
        if matched_idx_hit is None:
            raise RuntimeError(f"Real BM25 failed to retrieve {key} in Top-5 for query={query!r}")
        rank, hit = matched_idx_hit
        if rank != 1:
            raise RuntimeError(f"Expected Rank #1 for {key}, got Rank #{rank} for query={query!r}")

        citation = Citation(
            document_id=hit.document_id,
            version_id=hit.version_id,
            chunk_id=hit.chunk_id,
            title=hit.title,
            publisher=hit.publisher,
            source_url=hit.source_url,
            published_on=hit.published_on,
            effective_on=hit.effective_on,
            locator=hit.locator,
            original_locator=hit.original_locator,
            excerpt=hit.content[:200],
            source_verification_status=hit.source_verification_status,
            timeliness_verification_status=hit.timeliness_verification_status,
            retrieval_status=hit.retrieval_status,
        )
        parsed = retriever.get_parsed_chunk(hit.chunk_id)
        meta_lookup = retriever.get_document_metadata(hit.version_id)
        if (
            parsed is None
            or meta_lookup is None
            or not citation.locator
            or not citation.original_locator
            or not parsed.original_file_key
            or not (PROJECT_ROOT / parsed.original_file_key).is_file()
            or citation.title != meta_lookup.title
            or citation.source_url != meta_lookup.source_url
            or citation.locator != parsed.locator
            or citation.original_locator != parsed.original_locator
            or citation.excerpt != parsed.content[:200]
            or citation.timeliness_verification_status.value != expected_timeliness
            or citation.retrieval_status != RetrievalStatus.ENABLED
        ):
            raise RuntimeError(f"Citation/original_locator validation failed for {key}")

        retrieval_records.append({
            "domain": domain,
            "direction": direction,
            "key": key,
            "query": query,
            "top_k_returned": len(hits),
            "rank": rank,
            "score": round(hit.score, 4),
            "title": citation.title,
            "source_url": citation.source_url,
            "locator": citation.locator,
            "original_file_key": parsed.original_file_key,
            "original_locator": citation.original_locator,
            "timeliness": citation.timeliness_verification_status.value,
            "citation_valid": True,
        })

    # S4 (COLLEGE_RESOURCES) isolation verification on real approved retriever
    s4_queries = (
        "青禾计划 实验室 报名 联系人 EDA创新实验室",
        "青禾计划 研究方向 公开介绍 福州大学超算团队",
    )
    s4_checks = []
    for q in s4_queries:
        s4_hits = await retriever.retrieve(
            RetrievalRequest(query=q, business_direction_code="COLLEGE_RESOURCES", top_k=5)
        )
        if s4_hits:
            raise RuntimeError(f"Unreleased S4 content leaked for query {q!r}: {len(s4_hits)} hits")
        s4_checks.append({"direction": "COLLEGE_RESOURCES", "query": q, "hits": 0})

    return {
        "release_batch": "beta-batch-1",
        "verified_on": "2026-12-04",
        "loader_mode": "load_approved_alpha_retriever(allow_missing=False)",
        "approved_dir": DEFAULT_APPROVED_DIR.relative_to(PROJECT_ROOT).as_posix(),
        "loaded_packages": len(report.loaded_packages),
        "skipped_packages": len(report.skipped_packages),
        "total_indexed_chunks": report.total_indexed_chunks,
        "domain_chunks": {"S1": 310, "S2": 127, "S3": 29, "S4": 0},
        "unreleased_pending_blocked": [
            p.relative_to(PROJECT_ROOT).as_posix() for p in UNRELEASED_PENDING_FILES
        ],
        "packages": package_results,
        "four_direction_real_retrieval": retrieval_records,
        "s4_isolation_checks": s4_checks,
    }


def main() -> None:
    print(json.dumps(asyncio.run(run_batch1_release_verification()), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

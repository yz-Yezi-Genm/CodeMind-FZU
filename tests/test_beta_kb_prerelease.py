"""Regression tests for scripts/check_beta_kb_prerelease.py and Qinghe R3/R4 technical review gate."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from backend.contracts import RetrievalRequest
from backend.retrieval.alpha_corpus import PROJECT_ROOT, load_approved_alpha_retriever
from knowledge_base.processing import build_qinghe_b8 as qinghe_b8
from scripts import check_beta_kb_prerelease as prerelease


class BetaKBPrereleaseTechnicalReviewTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        # Historical prerelease tests run against the preserved Batch-1 snapshot,
        # not the live Batch-2 inventory. Candidate/source checks remain real.
        import tempfile
        import shutil
        from scripts import verify_beta_kb_batch1_release as batch1
        folder = tempfile.TemporaryDirectory(prefix="batch1-test-", dir=PROJECT_ROOT)
        self.addCleanup(folder.cleanup)
        corpus = Path(folder.name)
        manifest = PROJECT_ROOT / "tests/fixtures/beta-batch1-manifest.json"
        snapshot = json.loads(manifest.read_bytes())
        for entry in snapshot["packages"]:
            destination = corpus / Path(entry["package"]).name
            shutil.copyfile(PROJECT_ROOT / entry["package"], destination)
            # Only relocate fixture paths; preserve historical contents and hashes.
            entry["package"] = destination.relative_to(PROJECT_ROOT).as_posix()
        (corpus / "manifest.json").write_text(json.dumps(snapshot, ensure_ascii=False), encoding="utf-8")
        for target, key, value in ((prerelease, "APPROVED_DIR", corpus.relative_to(PROJECT_ROOT)),
                                   (batch1, "DEFAULT_APPROVED_DIR", corpus)):
            patcher = patch.object(target, key, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    async def test_valid_technical_review_closes_r3_r4_blocker_while_keeping_release_blocked(self):
        report = await prerelease.run_prerelease_audit()

        self.assertEqual(report["packages_selected"], 9)
        self.assertEqual(report["total_chunks"], 514)
        self.assertEqual(report["approved_dir_packages_on_disk"], 7)
        self.assertEqual(report["approved_indexed_chunks_on_disk"], 466)
        self.assertEqual(report["approved_s4_hits_on_disk"], 0)
        self.assertEqual(report["approved_s4_enumerated_on_disk"], 0)
        self.assertEqual(report["enabled_packages_on_disk"], 7)
        self.assertEqual(report["pending_enabled_packages_on_disk"], 0)
        self.assertIs(report["r3_r4_released_on_disk"], False)
        self.assertEqual(report["human_approved_packages_on_disk"], 9)
        self.assertTrue(all(v == 0 for v in report["blocked_formal_hits"].values()))
        self.assertFalse(report["manifest_and_legacy_exclusion"]["legacy_qinghe_in_selection"])
        self.assertFalse(report["dry_run_summary"]["legacy_qinghe_loaded"])
        self.assertEqual(report["dry_run_summary"]["packages_retrieved_at_rank1"], 9)
        self.assertTrue(all(row["rank"] == 1 for row in report["dry_run_citation_checks"]))

        qtr = report["qinghe_technical_review"]
        self.assertTrue(qtr["technical_review_passed"])
        self.assertIs(qtr["formal_retrieval_release"], False)
        self.assertEqual(set(qtr["packages"]), {"R3", "R4"})

        by_key = {row["key"]: row for row in report["packages"]}
        for key in prerelease.APPROVED_BATCH1_KEYS:
            row = by_key[key]
            self.assertTrue(row["approved_in_batch1"])
            self.assertEqual(row["retrieval_status_on_disk"], "blocked")
            self.assertEqual(row["remaining_blockers"], [])

        for key in ("qinghe-r3", "qinghe-r4"):
            row = by_key[key]
            self.assertFalse(row["approved_in_batch1"])
            self.assertEqual(row["technical_review_status"], "passed")
            self.assertEqual(row["retrieval_status_on_disk"], "blocked")
            # Technical review blocker must be closed; formal release authorization blocker must remain.
            self.assertEqual(len(row["remaining_blockers"]), 1)
            self.assertIn("尚未获组长最终正式放行授权", row["remaining_blockers"][0])
            self.assertFalse(
                any("technical_review_status" in b for b in row["remaining_blockers"])
            )

    async def test_pending_technical_review_still_reports_technical_blocker(self):
        r3_path = PROJECT_ROOT / prerelease.QINGHE_DIR / "qinghe-r3.json"
        raw = json.loads(r3_path.read_text(encoding="utf-8"))
        raw["metadata"]["temporal_notes"]["technical_review_status"] = prerelease.PENDING_TECHNICAL_REVIEW
        pending_bytes = (json.dumps(raw, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

        real_read_bytes = Path.read_bytes

        def altered_read_bytes(path_obj: Path) -> bytes:
            if path_obj.resolve() == r3_path.resolve():
                return pending_bytes
            return real_read_bytes(path_obj)

        with patch.object(Path, "read_bytes", autospec=True, side_effect=altered_read_bytes):
            report = await prerelease.run_prerelease_audit()

        self.assertFalse(report["qinghe_technical_review"]["technical_review_passed"])
        r3_row = next(r for r in report["packages"] if r["key"] == "qinghe-r3")
        self.assertEqual(r3_row["technical_review_status"], prerelease.PENDING_TECHNICAL_REVIEW)
        self.assertTrue(
            any("technical_review_status=" in b for b in r3_row["remaining_blockers"])
        )
        self.assertTrue(
            any("尚未获组长最终正式放行授权" in b for b in r3_row["remaining_blockers"])
        )

    def test_tampered_package_content_fails_closed(self):
        for key in ("qinghe-r3", "qinghe-r4"):
            with self.subTest(key=key):
                rel = (prerelease.QINGHE_DIR / f"{key}.json").as_posix()
                raw = json.loads((PROJECT_ROOT / rel).read_text(encoding="utf-8"))
                tampered = deepcopy(raw)
                tampered["chunks"][0]["content"] += "（篡改内容）"
                with self.assertRaisesRegex(RuntimeError, "identity/status/digest mismatch"):
                    prerelease._verify_qinghe_technical_review(
                        key=key,
                        rel_path=rel,
                        record_code=tampered["metadata"]["record_code"],
                        raw_package=tampered,
                        tech_review_status="passed",
                    )

    def test_missing_record_or_forged_status_fails_closed(self):
        rel = (prerelease.QINGHE_DIR / "qinghe-r3.json").as_posix()
        raw = json.loads((PROJECT_ROOT / rel).read_text(encoding="utf-8"))

        # 1. Forged technical_review_status on the package itself
        for forged in ("approved", "ok", True, None, ""):
            with self.subTest(forged_status=forged):
                with self.assertRaisesRegex(RuntimeError, "Unrecognized or forged technical_review_status"):
                    prerelease._verify_qinghe_technical_review(
                        key="qinghe-r3",
                        rel_path=rel,
                        record_code=raw["metadata"]["record_code"],
                        raw_package=raw,
                        tech_review_status=forged,
                    )

        # 2. Missing independent technical review record file
        with patch.object(qinghe_b8, "TECHNICAL_REVIEW", Path("knowledge_base/processing/policy-review/2026-11-23/missing-review.json")):
            with self.assertRaisesRegex(RuntimeError, "technical review verification failed"):
                prerelease._verify_qinghe_technical_review(
                    key="qinghe-r3",
                    rel_path=rel,
                    record_code=raw["metadata"]["record_code"],
                    raw_package=raw,
                    tech_review_status="passed",
                )

        # 3. Tampered reviewer / reviewed_on / formal_retrieval_release / decision / package_path / content_sha256
        valid_record = qinghe_b8.load_technical_review()
        mutations = [
            ("reviewer", lambda rec: rec.__setitem__("reviewer", "他人")),
            ("reviewed_on", lambda rec: rec.__setitem__("reviewed_on", "not-a-date")),
            ("formal_retrieval_release", lambda rec: rec.__setitem__("formal_retrieval_release", True)),
            ("decision", lambda rec: rec.__setitem__("decision", "approved")),
            ("package_path", lambda rec: rec["packages"]["R3"].__setitem__("package_path", "wrong/qinghe-r3.json")),
            ("content_sha256", lambda rec: rec["packages"]["R3"].__setitem__("content_sha256", "0" * 64)),
        ]
        for label, mutate in mutations:
            with self.subTest(tampered_field=label):
                bad_record = deepcopy(valid_record)
                mutate(bad_record)
                with patch.object(qinghe_b8, "load_technical_review", return_value=bad_record):
                    with self.assertRaisesRegex(RuntimeError, "identity/status/digest mismatch"):
                        prerelease._verify_qinghe_technical_review(
                            key="qinghe-r3",
                            rel_path=rel,
                            record_code=raw["metadata"]["record_code"],
                            raw_package=raw,
                            tech_review_status="passed",
                        )

    async def test_r3_r4_remain_blocked_from_formal_loader_after_technical_review_passed(self):
        # 1. pending-review/qinghe-b8-2026-11-23/ still loads 0 packages
        qinghe_retriever, qinghe_report = await load_approved_alpha_retriever(
            corpus_dir=PROJECT_ROOT / prerelease.QINGHE_DIR,
            file_root=PROJECT_ROOT,
            allow_missing=False,
        )
        self.assertEqual(qinghe_report.loaded_packages, ())
        self.assertEqual(qinghe_report.total_indexed_chunks, 0)
        self.assertEqual(qinghe_retriever.list_document_metadata(), [])
        self.assertEqual(
            await qinghe_retriever.retrieve(
                RetrievalRequest(
                    query="青禾计划 实验室 研究方向 报名",
                    business_direction_code="COLLEGE_RESOURCES",
                )
            ),
            [],
        )

        # 2. approved/ loads exact Batch-1 7 packages / 466 chunks, with 0 R3/R4/legacy Qinghe
        approved_retriever, approved_report = await load_approved_alpha_retriever(
            corpus_dir=PROJECT_ROOT / prerelease.APPROVED_DIR,
            file_root=PROJECT_ROOT,
            allow_missing=False,
        )
        self.assertEqual(len(approved_report.loaded_packages), 7)
        self.assertEqual(approved_report.total_indexed_chunks, 466)
        self.assertEqual(
            approved_retriever.list_document_metadata(business_direction_code="COLLEGE_RESOURCES"),
            [],
        )
        loaded_record_codes = {m.record_code for m in approved_retriever.list_document_metadata()}
        self.assertNotIn("计算机学院-2026-青禾计划-R3", loaded_record_codes)
        self.assertNotIn("计算机学院-2026-青禾计划-R4", loaded_record_codes)
        self.assertNotIn("计算机学院-2026-青禾计划", loaded_record_codes)
        self.assertEqual(
            await approved_retriever.retrieve(
                RetrievalRequest(
                    query="青禾计划 实验室 研究方向 报名",
                    business_direction_code="COLLEGE_RESOURCES",
                )
            ),
            [],
        )

    async def test_each_dry_run_package_at_rank2_is_rejected_even_when_in_top5(self):
        original = prerelease.LocalBM25Retriever.retrieve
        for _, key, _, _, _, target_query, _ in prerelease.SELECTION:
            with self.subTest(key=key):
                moved = []

                async def demote_target(store, request):
                    hits = await original(store, request)
                    # Only the 9-package in-memory exercise is changed. The
                    # 7-package real approved corpus and blocked index retain
                    # their genuine results and pass the other release gates.
                    if request.query == target_query and len(store.list_document_metadata()) == 9:
                        other = next(row for row in prerelease.SELECTION if row[1] != key)
                        alternative = await original(store, RetrievalRequest(
                            query=other[5], business_direction_code=other[6], top_k=5))
                        self.assertTrue(hits)
                        self.assertTrue(alternative)
                        first = next(hit for hit in alternative if hit.version_id != hits[0].version_id)
                        moved.append(key)
                        return [first, *hits[:4]]
                    return hits

                with patch.object(prerelease.LocalBM25Retriever, "retrieve", demote_target):
                    with self.assertRaisesRegex(RuntimeError, f"requires Rank #1 for {key}, got rank=2"):
                        await prerelease.run_prerelease_audit()
                self.assertEqual(moved, [key])

    async def test_tampered_approved_manifest_entry_fails_closed(self):
        manifest_path = PROJECT_ROOT / prerelease.APPROVED_DIR / "manifest.json"
        original_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        tampered_manifest = deepcopy(original_manifest)
        tampered_manifest["packages"][0]["package_sha256"] = "0" * 64
        tampered_bytes = (json.dumps(tampered_manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

        real_read_bytes = Path.read_bytes

        def altered_read_bytes(path_obj: Path) -> bytes:
            if path_obj.resolve() == manifest_path.resolve():
                return tampered_bytes
            return real_read_bytes(path_obj)

        with patch.object(Path, "read_bytes", autospec=True, side_effect=altered_read_bytes):
            with self.assertRaisesRegex(RuntimeError, "Manifest entry mismatch"):
                await prerelease.run_prerelease_audit()


if __name__ == "__main__":
    unittest.main()

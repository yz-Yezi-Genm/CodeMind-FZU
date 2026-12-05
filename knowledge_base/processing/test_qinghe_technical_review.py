"""Independent technical decision, baseline binding and fail-closed rebuilds."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import AsyncMock, patch

from knowledge_base.processing import build_qinghe_b8 as b8
from knowledge_base.processing import build_beta_policy_review as baseline


class QingheTechnicalReviewTests(unittest.TestCase):
    def record_text(self, text):
        original = Path.read_text

        def changed(path, *args, **kwargs):
            if path == b8.ROOT / b8.TECHNICAL_REVIEW:
                if text is None:
                    raise FileNotFoundError("review record missing")
                return text
            return original(path, *args, **kwargs)

        return patch.object(Path, "read_text", changed)

    def snapshot(self):
        files = [p for p in (b8.ROOT / b8.OUTPUT).rglob("*") if p.is_file()]
        files += [b8.ROOT / b8.MAPPING, b8.ROOT / b8.LINK_AUDIT]
        return {p.relative_to(b8.ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in files}

    def reject_record(self, text):
        before = self.snapshot()
        # This test targets the decision preflight; raw re-extraction is covered
        # by the existing B8/original-source regression suite.
        with self.record_text(text), patch.object(baseline, "check", new_callable=AsyncMock):
            with self.assertRaisesRegex(ValueError, "technical review record invalid"):
                b8.build()
        self.assertEqual(self.snapshot(), before)

    def test_record_matches_leader_date_and_exact_original_package_hashes(self):
        record = b8.load_technical_review()
        self.assertEqual(record["reviewed_on"], "2026-12-04")
        self.assertEqual(record["reviewer"], "组长")
        self.assertIs(record["formal_retrieval_release"], False)
        for category in b8.CATEGORIES:
            package = b8.read(b8.OUTPUT / f"qinghe-{category.lower()}.json")
            self.assertEqual(b8.verify_technical_content(category, package), "passed")
            self.assertEqual(b8.scoped_approval(category)["technical_review_status"], "passed")

    def test_only_technical_status_is_excluded_from_content_digest(self):
        package = b8.read(b8.OUTPUT / "qinghe-r3.json")
        original = b8.content_digest(package)
        package["metadata"]["temporal_notes"]["technical_review_status"] = b8.PENDING_TECHNICAL_REVIEW
        self.assertEqual(b8.content_digest(package), original)
        # Both the original pending baseline and its passed successor verify.
        self.assertEqual(b8.verify_technical_content("R3", package), "passed")
        package["metadata"]["temporal_notes"]["scope_caveats"].append("extra scope")
        self.assertNotEqual(b8.content_digest(package), original)

    def test_digest_canonicalization_ignores_object_key_order(self):
        package = b8.read(b8.OUTPUT / "qinghe-r4.json")
        self.assertEqual(b8.content_digest(package), b8.content_digest(dict(reversed(list(package.items())))))

    def test_missing_record_fails_without_changing_existing_artifacts(self):
        self.reject_record(None)

    def test_invalid_json_fails_without_changing_existing_artifacts(self):
        self.reject_record("{broken")

    def test_duplicate_json_keys_are_rejected(self):
        record = (b8.ROOT / b8.TECHNICAL_REVIEW).read_text(encoding="utf-8")
        self.reject_record(record.replace('"decision": "passed"', '"decision": "pending", "decision": "passed"'))

    def test_invalid_header_and_non_boolean_release_fail_closed(self):
        mutations = [("schema_version", True), ("reviewed_on", "2026-12-03"),
                     ("reviewer", "developer"), ("decision", "pending"),
                     ("baseline_commit", "wrong"), ("formal_retrieval_release", 0),
                     ("formal_retrieval_release", True), ("packages", [])]
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                record = b8.load_technical_review()
                record[field] = value
                self.reject_record(json.dumps(record, ensure_ascii=False))

    def test_missing_extra_or_malformed_package_entries_fail_closed(self):
        for mutate in [lambda r: r["packages"].pop("R4"),
                       lambda r: r["packages"].__setitem__("R5", {}),
                       lambda r: r["packages"].__setitem__("R3", None),
                       lambda r: r["packages"]["R3"].__setitem__("technical_review_status", "pending"),
                       lambda r: r["packages"]["R3"].__setitem__("content_sha256", "invalid")]:
            record = b8.load_technical_review()
            mutate(record)
            self.reject_record(json.dumps(record, ensure_ascii=False))

    def test_baseline_hash_or_package_path_mismatch_fails_closed(self):
        for field, value in [("baseline_package_sha256", "0" * 64), ("package_path", "other.json")]:
            record = b8.load_technical_review()
            record["packages"]["R3"][field] = value
            self.reject_record(json.dumps(record, ensure_ascii=False))

    def test_wrong_content_digest_rejects_build_before_any_write(self):
        record = b8.load_technical_review()
        record["packages"]["R4"]["content_sha256"] = "0" * 64
        before = self.snapshot()
        with self.record_text(json.dumps(record, ensure_ascii=False)):
            with self.assertRaisesRegex(ValueError, "content digest mismatch"):
                b8.build()
        self.assertEqual(self.snapshot(), before)

    def test_joint_content_and_digest_tampering_cannot_replace_reviewed_baseline(self):
        package = b8.read(b8.OUTPUT / "qinghe-r3.json")
        package["metadata"]["temporal_notes"]["scope_limitations"] = "current recruitment"
        record = b8.load_technical_review()
        record["packages"]["R3"]["content_sha256"] = b8.content_digest(package)
        with self.record_text(json.dumps(record, ensure_ascii=False)):
            with self.assertRaisesRegex(ValueError, "baseline SHA mismatch"):
                b8.verify_technical_content("R3", package)

    def test_changes_to_policy_files_chunks_or_scope_require_another_review(self):
        original = b8.read(b8.OUTPUT / "qinghe-r3.json")
        mutations = [lambda p: p["metadata"].__setitem__("deadline_on", "2027-10-31"),
                     lambda p: p["metadata"].__setitem__("retrieval_status", "enabled"),
                     lambda p: p["metadata"]["temporal_notes"].__setitem__("human_approved", False),
                     lambda p: p["files"][0].__setitem__("sha256", "0" * 64),
                     lambda p: p["chunks"][0].__setitem__("content", "changed")]
        for mutate in mutations:
            package = deepcopy(original)
            mutate(package)
            with self.assertRaisesRegex(ValueError, "baseline SHA mismatch"):
                b8.verify_technical_content("R3", package)

    def test_unknown_or_missing_technical_status_fails_closed(self):
        for status in [None, True, "enabled", "pending"]:
            package = b8.read(b8.OUTPUT / "qinghe-r4.json")
            package["metadata"]["temporal_notes"]["technical_review_status"] = status
            with self.assertRaisesRegex(ValueError, "technical review content invalid"):
                b8.verify_technical_content("R4", package)
        del package["metadata"]["temporal_notes"]["technical_review_status"]
        with self.assertRaisesRegex(ValueError, "technical review content invalid"):
            b8.verify_technical_content("R4", package)

    def test_changed_current_package_fails_build_before_any_write(self):
        original_read = b8.read

        def changed(path):
            value = original_read(path)
            if path == b8.OUTPUT / "qinghe-r4.json":
                value["chunks"][0]["content"] += "changed"
            return value

        before = self.snapshot()
        with patch.object(b8, "read", side_effect=changed):
            with self.assertRaisesRegex(ValueError, "baseline SHA mismatch"):
                b8.build()
        self.assertEqual(self.snapshot(), before)

    def test_original_nine_signed_ledger_sections_match_review_baseline(self):
        old = subprocess.check_output(
            ["git", "show", f"{b8.REVIEW_BASELINE}:{b8.APPROVAL_LEDGER.as_posix()}"],
            cwd=b8.ROOT).decode("utf-8-sig").replace("\r\n", "\n")
        current = (b8.ROOT / b8.APPROVAL_LEDGER).read_text(encoding="utf-8-sig")
        # Only the current summary before 01 and section 10 may be updated.
        def signed(text):
            return text.split("## 01 ", 1)[1].split("## 10 ", 1)[0]
        self.assertEqual(signed(current), signed(old))

    def test_repeated_rebuild_preserves_passed_status_and_exact_artifact_bytes(self):
        before = self.snapshot()
        b8.build()
        b8.build()
        self.assertEqual(self.snapshot(), before)
        for category in b8.CATEGORIES:
            package = b8.read(b8.OUTPUT / f"qinghe-{category.lower()}.json")
            self.assertEqual(package["metadata"]["temporal_notes"]["technical_review_status"], "passed")
        manifest = b8.read(b8.OUTPUT / "manifest.json")
        self.assertTrue(all(p["technical_review_status"] == "passed" for p in manifest["packages"]))
        self.assertEqual(manifest["enabled_packages"], 0)

    def test_signed_scope_and_legacy_package_remain_unreleased(self):
        for category in b8.CATEGORIES:
            approval = b8.scoped_approval(category)
            package = b8.read(b8.OUTPUT / f"qinghe-{category.lower()}.json")
            notes = package["metadata"]["temporal_notes"]
            for field in ["scope_limitations", "scope_caveats", "source_section_sha256"]:
                self.assertEqual(notes[field], approval[field])
            self.assertIs(notes["human_approved"], True)
            self.assertEqual(package["metadata"]["retrieval_status"], "blocked")
        legacy = b8.read(baseline.OUTPUT / "qinghe.json")
        self.assertEqual(len(legacy["chunks"]), 35)
        self.assertIs(legacy["metadata"]["temporal_notes"]["human_approved"], False)
        self.assertEqual(legacy["metadata"]["retrieval_status"], "blocked")


class QingheStagedBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prepared = b8.prepare()

    def snapshot(self):
        areas = [b8.OUTPUT, baseline.OUTPUT, baseline.REVIEW,
                 Path("knowledge_base/processed/alpha/approved")]
        return {p.relative_to(b8.ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
                for area in areas for p in (b8.ROOT / area).rglob("*") if p.is_file()}

    def assert_generation_failure_preserves_outputs(self, trigger, message):
        before = self.snapshot()
        original_text, original_bytes = Path.write_text, Path.write_bytes
        writes = []

        def guard(method):
            def write(path, *args, **kwargs):
                if path.is_relative_to(b8.ROOT):
                    writes.append(path.relative_to(b8.ROOT).as_posix())
                return method(path, *args, **kwargs)
            return write

        with patch.object(b8, "prepare", return_value=self.prepared), trigger, \
                patch.object(Path, "write_text", guard(original_text)), \
                patch.object(Path, "write_bytes", guard(original_bytes)):
            with self.assertRaisesRegex(ValueError, message):
                b8.build()
        self.assertEqual(writes, [], "generation failed after writing repository artifacts")
        self.assertEqual(self.snapshot(), before)

    def test_second_package_parser_failure_does_not_publish_first_package(self):
        original = b8.TextDocumentParser.parse_document
        parsed = []

        def fail_r4(parser, path, metadata):
            parsed.append(path.name)
            if path.name == "qinghe-r4.md":
                raise ValueError("R4 staged parser failed")
            return original(parser, path, metadata)

        self.assert_generation_failure_preserves_outputs(
            patch.object(b8.TextDocumentParser, "parse_document", fail_r4), "R4 staged parser failed")
        self.assertEqual(parsed, ["qinghe-r3.md", "qinghe-r4.md"])

    def test_second_package_digest_failure_does_not_publish_any_artifact(self):
        original = b8.verify_technical_content

        def fail_r4(category, package):
            if category == "R4":
                raise ValueError("R4 generated digest failed")
            return original(category, package)

        self.assert_generation_failure_preserves_outputs(
            patch.object(b8, "verify_technical_content", side_effect=fail_r4), "R4 generated digest failed")

    def test_manifest_generation_failure_does_not_publish_either_package(self):
        self.assert_generation_failure_preserves_outputs(
            patch.object(b8, "manifest_for", side_effect=ValueError("staged manifest failed")),
            "staged manifest failed")

    def test_final_json_serialization_failure_does_not_write_outputs(self):
        original = json.dumps

        def fail_manifest(value, *args, **kwargs):
            if isinstance(value, dict) and value.get("stage") == "pending-review":
                raise ValueError("manifest serialization failed")
            return original(value, *args, **kwargs)

        self.assert_generation_failure_preserves_outputs(
            patch.object(b8.json, "dumps", side_effect=fail_manifest), "manifest serialization failed")

    def test_missing_second_generation_is_rejected_without_partial_publication(self):
        before = self.snapshot()
        with patch.object(b8, "prepare", return_value={"R3": self.prepared["R3"]}):
            with self.assertRaisesRegex(ValueError, "both packages"):
                b8.build()
        self.assertEqual(self.snapshot(), before)

    def test_staged_generation_preserves_storage_keys_and_all_published_bytes(self):
        before = self.snapshot()
        original = b8.TextDocumentParser.parse_document
        roots = []

        def capture(parser, path, metadata):
            roots.append(parser.storage_root)
            self.assertFalse(parser.storage_root.is_relative_to(b8.ROOT))
            self.assertEqual(path, b8.OUTPUT / "texts" / path.name)
            return original(parser, path, metadata)

        with patch.object(b8, "prepare", return_value=self.prepared), \
                patch.object(b8.TextDocumentParser, "parse_document", capture):
            b8.build()
        self.assertEqual(len(roots), 2)
        self.assertTrue(all(not path.exists() for path in roots))
        self.assertEqual(self.snapshot(), before)

    def test_main_batch1_ledger_section_11_is_preserved_exactly(self):
        path = b8.APPROVAL_LEDGER.as_posix()
        baseline_text = subprocess.check_output(
            ["git", "show", f"809d5c8:{path}"], cwd=b8.ROOT).decode("utf-8-sig").replace("\r\n", "\n")
        current = (b8.ROOT / b8.APPROVAL_LEDGER).read_text(encoding="utf-8-sig")
        # Compare the historical section itself, excluding the separately appended Batch-2 record.
        section_11 = current.split("## 11 ", 1)[1].split("\n\n## 12 ", 1)[0]
        self.assertEqual(section_11, baseline_text.split("## 11 ", 1)[1])


if __name__ == "__main__":
    unittest.main()

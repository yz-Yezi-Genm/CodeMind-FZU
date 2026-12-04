"""Run the Stage 3 backend HTTP and real-Qwen integration checks."""
from __future__ import annotations

import argparse
import asyncio
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import time
from uuid import uuid4

import httpx

from backend.app.config import AppSettings
from backend.contracts.models import LLMGenerateRequest, LLMResult
from backend.services.qwen_client import create_qwen_client_from_env
from scripts.check_beta_qwen_e2e import (
    FORMAL_CORPUS,
    SYNTHETIC_CORPUS,
    _post,
    _runtime_builder,
    _serve,
)


ROOT = Path(__file__).resolve().parents[1]
NORMAL_QUERY = "2026年优秀学生综合奖学金申请需要提交什么材料？"
FOLLOW_UP_QUERY = "那还需要成绩单吗？"
INSUFFICIENT_QUERY = "2026年优秀学生综合奖学金金额是多少？"


def _git_revision(ref: str) -> str:
    return subprocess.check_output(
        ["git", "rev-parse", ref],
        cwd=ROOT,
        text=True,
    ).strip()


def _git_metadata() -> dict:
    try:
        return {
            "git_metadata_available": True,
            "repository_head": _git_revision("HEAD"),
            "main_commit": _git_revision("origin/main"),
            "git_metadata_error": None,
        }
    except (OSError, subprocess.CalledProcessError) as exc:
        return {
            "git_metadata_available": False,
            "repository_head": None,
            "main_commit": None,
            "git_metadata_error": type(exc).__name__,
        }


class RecordingLLM:
    """Delegate to the real adapter and retain response metadata."""

    def __init__(self) -> None:
        self.client = create_qwen_client_from_env()
        self.results: list[LLMResult] = []
        self.call_details: list[dict] = []

    async def generate(self, request: LLMGenerateRequest) -> LLMResult:
        started = time.monotonic()
        result = await self.client.generate(request)
        self.results.append(result)
        self.call_details.append(
            {
                "model": result.model,
                "usage": result.usage,
                "duration_ms": round((time.monotonic() - started) * 1000),
                "content": result.content,
            }
        )
        return result

    async def aclose(self) -> None:
        await self.client.aclose()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _json_response(
    client: httpx.Client,
    make_request,
) -> tuple[int, dict, dict[str, str]]:
    response = make_request()
    return response.status_code, response.json(), dict(response.headers)


def _request_context_checks(
    conversation_a: str,
    conversation_b: str,
    *,
    normal: dict,
    follow_up: dict,
    isolated: dict,
    model_results: list[LLMResult],
) -> dict:
    _require(normal.get("status") == "answered", "Normal request did not answer")
    _require(follow_up.get("status") == "answered", "Follow-up request did not answer")
    _require(
        normal.get("answer_mode") == "current_policy",
        "Normal request returned the wrong answer_mode",
    )
    _require(
        follow_up.get("answer_mode") == "current_policy",
        "Follow-up request returned the wrong answer_mode",
    )
    _require(
        isolated.get("status") != "answered",
        "New conversation inherited another conversation's context",
    )
    _require(
        isolated.get("citations") == [],
        "New conversation returned citations without inherited evidence",
    )
    _require(
        normal.get("conversation_id") == conversation_a,
        "Normal request lost conversation_id",
    )
    _require(
        follow_up.get("conversation_id") == conversation_a,
        "Follow-up request lost conversation_id",
    )
    _require(
        isolated.get("conversation_id") == conversation_b,
        "Isolated request lost conversation_id",
    )
    _require(
        len(model_results) == 2,
        "Expected exactly two real model calls for normal and follow-up requests",
    )

    evidence_ids = []
    for result in model_results:
        payload = json.loads(result.content)
        evidence_ids.append(payload["used_evidence_ids"])
    _require(
        len({tuple(ids) for ids in evidence_ids}) == len(evidence_ids),
        "Evidence IDs were reused across model calls",
    )
    follow_citations = follow_up.get("citations")
    _require(
        isinstance(follow_citations, list) and bool(follow_citations),
        "Follow-up request returned no citation",
    )
    _require(
        all(
            isinstance(citation, dict)
            and isinstance(citation.get("excerpt"), str)
            and citation["excerpt"]
            for citation in follow_citations
        ),
        "Follow-up citation is empty",
    )
    return {
        "normal_model_calls": len(model_results),
        "model_evidence_id_sets": evidence_ids,
        "conversation_a": conversation_a,
        "conversation_b": conversation_b,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help="Explicitly allow paid Qwen requests",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        help="Optional local environment file; existing process values win",
    )
    args = parser.parse_args(argv)
    if not args.live:
        parser.error(
            "Add --live to explicitly run the paid Stage 3 check; "
            "no request was sent"
        )
    git_metadata = _git_metadata()

    if args.env_file is not None:
        from dotenv import load_dotenv

        _require(args.env_file.is_file(), "Environment file does not exist")
        load_dotenv(args.env_file, override=False)
    _require(bool(os.getenv("QWEN_API_KEY")), "QWEN_API_KEY is not configured")

    from backend.app.alpha import create_alpha_app

    settings = AppSettings(alpha_package_dir=SYNTHETIC_CORPUS)
    llm = RecordingLLM()
    app = create_alpha_app(
        settings=settings,
        runtime_builder=_runtime_builder(settings, llm),
    )
    conversation_a = str(uuid4())
    conversation_b = str(uuid4())
    conversation_c = str(uuid4())
    started = time.monotonic()
    with _serve(app) as base_url:
        with httpx.Client(base_url=base_url, timeout=90) as client:
            health_status, health, health_headers = _json_response(
                client,
                lambda: client.get("/api/v1/health"),
            )
            invalid_status, invalid, invalid_headers = _json_response(
                client,
                lambda: client.post("/api/v1/ask", json={"query": ""}),
            )
            clarification_status, clarification, clarification_headers = _json_response(
                client,
                lambda: client.post(
                    "/api/v1/ask",
                    json={"query": "我想了解奖学金", "conversation_id": str(uuid4())},
                ),
            )
            normal_status, normal, normal_headers = _json_response(
                client,
                lambda: client.post(
                    "/api/v1/ask",
                    json={"query": NORMAL_QUERY, "conversation_id": conversation_a},
                ),
            )
            follow_status, follow_up, follow_headers = _json_response(
                client,
                lambda: client.post(
                    "/api/v1/ask",
                    json={"query": FOLLOW_UP_QUERY, "conversation_id": conversation_a},
                ),
            )
            isolated_status, isolated, isolated_headers = _json_response(
                client,
                lambda: client.post(
                    "/api/v1/ask",
                    json={"query": FOLLOW_UP_QUERY, "conversation_id": conversation_b},
                ),
            )
            insufficient_status, insufficient, insufficient_headers = _json_response(
                client,
                lambda: client.post(
                    "/api/v1/ask",
                    json={
                        "query": INSUFFICIENT_QUERY,
                        "conversation_id": conversation_c,
                    },
                ),
            )

    elapsed_ms = round((time.monotonic() - started) * 1000)
    _require(health_status == 200 and health.get("status") == "ok", "Health check failed")
    _require(
        invalid_status == 400
        and invalid.get("error", {}).get("code") == "INVALID_REQUEST",
        "Invalid request did not return 400 INVALID_REQUEST",
    )
    _require(
        clarification_status == 200
        and clarification.get("status") == "needs_clarification"
        and clarification.get("citations") == [],
        "Clarification path failed",
    )
    _require(normal_status == 200, "Normal request returned a non-200 status")
    _require(
        len(normal.get("citations", [])) == 1
        and normal["citations"][0]["excerpt"]
        == "2026年优秀学生综合奖学金申请需提交申请表和成绩单。",
        "Normal citation does not match the synthetic corpus",
    )
    _require(follow_status == 200, "Follow-up request returned a non-200 status")
    _require(insufficient_status == 200, "Evidence-insufficient request returned non-200")
    for label, body, headers in (
        ("invalid", invalid, invalid_headers),
        ("clarification", clarification, clarification_headers),
        ("normal", normal, normal_headers),
        ("follow-up", follow_up, follow_headers),
        ("isolated", isolated, isolated_headers),
        ("insufficient", insufficient, insufficient_headers),
    ):
        _require("request_id" in body, f"{label} response has no request_id")
        _require(
            headers.get("x-request-id") == body["request_id"],
            f"{label} response X-Request-ID does not match request_id",
        )
    _require(
        insufficient.get("status") == "insufficient_evidence"
        and insufficient.get("answer_mode") == "insufficient_data"
        and insufficient.get("citations") == [],
        "Evidence-insufficient request was not a safe refusal",
    )
    _require(
        sum(
            1
            for response in (invalid, clarification, insufficient, isolated)
            if response.get("citations", []) == []
        )
        == 4,
        "A non-answer response unexpectedly contains citations",
    )
    context_result = _request_context_checks(
        conversation_a,
        conversation_b,
        normal=normal,
        follow_up=follow_up,
        isolated=isolated,
        model_results=llm.results,
    )
    _require(
        len(llm.call_details) == 2,
        "Expected exactly two model call detail records",
    )
    ask_request_ids = (normal["request_id"], follow_up["request_id"])
    model_call_records = [
        {"ask_request_id": ask_request_ids[index], **detail}
        for index, detail in enumerate(llm.call_details)
    ]

    print(
        json.dumps(
            {
                "time_asia_shanghai": datetime.now(
                    timezone(timedelta(hours=8))
                ).isoformat(),
                "scope": (
                    "Stage 3 real FastAPI uvicorn TCP HTTP with real Qwen and "
                    "isolated synthetic corpus; no formal policy acceptance"
                ),
                **git_metadata,
                "data": str(SYNTHETIC_CORPUS.relative_to(ROOT)),
                "model": os.getenv("QWEN_MODEL", "qwen-flash"),
                "elapsed_ms": elapsed_ms,
                "health": {
                    "http_status": health_status,
                    "x_request_id": health_headers.get("x-request-id"),
                    "body": health,
                },
                "invalid_request": {
                    "http_status": invalid_status,
                    "x_request_id": invalid_headers.get("x-request-id"),
                    "body": invalid,
                },
                "clarification": {
                    "http_status": clarification_status,
                    "x_request_id": clarification_headers.get("x-request-id"),
                    "body": clarification,
                },
                "normal": {
                    "http_status": normal_status,
                    "x_request_id": normal_headers.get("x-request-id"),
                    "body": normal,
                },
                "follow_up": {
                    "http_status": follow_status,
                    "x_request_id": follow_headers.get("x-request-id"),
                    "body": follow_up,
                },
                "isolated_conversation": {
                    "http_status": isolated_status,
                    "x_request_id": isolated_headers.get("x-request-id"),
                    "body": isolated,
                },
                "insufficient_evidence": {
                    "http_status": insufficient_status,
                    "x_request_id": insufficient_headers.get("x-request-id"),
                    "body": insufficient,
                },
                "context": context_result,
                "model_call_records": model_call_records,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

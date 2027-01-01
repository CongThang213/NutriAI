#!/usr/bin/env python3
"""
Evaluate the current vision module on a tiny curated sample set.

Default manifest:
  ai_services/tests/vision_eval_manifest.json

Metrics:
- exact food-name accuracy on positive cases
- safe retry rate on hard/ambiguous cases
- database-match rate on positive cases
- average processing latency from response payload
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List


def normalize_text(value: str | None) -> str:
    normalized = unicodedata.normalize("NFD", value or "")
    stripped = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    return stripped.replace("đ", "d").replace("Đ", "D").strip().lower()


def run_vision_request(ai_url: str, image_path: Path, user_hint: str, api_token: str = "") -> Dict[str, Any]:
    cmd = [
        "curl",
        "-sS",
        "-w",
        "\n%{http_code}",
        "-X",
        "POST",
        f"{ai_url.rstrip('/')}/vision/analyze",
    ]
    if api_token:
        cmd.extend(["-H", f"Authorization: Bearer {api_token}"])
    cmd.extend(["-F", f"image=@{image_path}"])
    if user_hint:
        cmd.extend(["-F", f"user_hint={user_hint}"])

    completed = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if completed.returncode != 0:
        raise RuntimeError(f"curl failed for {image_path}: {completed.stderr.strip()}")

    raw = completed.stdout
    code = int(raw.splitlines()[-1])
    body = "\n".join(raw.splitlines()[:-1]).strip()
    payload = json.loads(body) if body else {}
    return {"status_code": code, "payload": payload}


def percentage(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return round((numerator / denominator) * 100.0, 1)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--ai-url",
        default="http://localhost:8001",
        help="Base URL for AI service (default: http://localhost:8001)",
    )
    parser.add_argument(
        "--manifest",
        default="ai_services/tests/vision_eval_manifest.json",
        help="Path to JSON manifest for evaluation cases",
    )
    parser.add_argument(
        "--output-json",
        default="",
        help="Optional path to write the full evaluation result as JSON",
    )
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    cases: List[Dict[str, Any]] = json.loads(manifest_path.read_text())

    exact_name_cases = 0
    exact_name_matches = 0
    retry_cases = 0
    retry_matches = 0
    hard_retry_cases = 0
    hard_retry_matches = 0
    db_match_cases = 0
    db_match_matches = 0
    successful_cases = 0
    total_processing_ms = 0
    non_cache_cases = 0
    non_cache_processing_ms = 0
    results: List[Dict[str, Any]] = []

    repo_root = Path(__file__).resolve().parents[1]

    api_token = os.getenv("NUTRIAI_API_TOKEN", "").strip()
    if not api_token:
        print("Warning: NUTRIAI_API_TOKEN is not set; /vision/analyze will return 401.", file=sys.stderr)

    for case in cases:
        image_path = repo_root / case["image"]
        user_hint = case.get("user_hint", "")
        response = run_vision_request(args.ai_url, image_path, user_hint, api_token=api_token)
        payload = response["payload"]

        result: Dict[str, Any] = {
            "image": str(image_path),
            "user_hint": user_hint,
            "status_code": response["status_code"],
            "food_name": payload.get("food_name"),
            "database_match": (payload.get("database_match") or {}).get("name_vi"),
            "needs_retry": payload.get("needs_retry"),
            "processing_time_ms": payload.get("processing_time_ms"),
            "from_cache": payload.get("from_cache"),
        }

        if response["status_code"] == 200:
            successful_cases += 1
            total_processing_ms += int(payload.get("processing_time_ms") or 0)
            if not payload.get("from_cache"):
                non_cache_cases += 1
                non_cache_processing_ms += int(payload.get("processing_time_ms") or 0)

        expected_food_name = case.get("expected_food_name")
        if expected_food_name:
            exact_name_cases += 1
            name_match = normalize_text(payload.get("food_name")) == normalize_text(expected_food_name)
            result["expected_food_name"] = expected_food_name
            result["food_name_match"] = name_match
            if name_match:
                exact_name_matches += 1

        if "expected_needs_retry" in case:
            retry_cases += 1
            retry_match = bool(payload.get("needs_retry")) == bool(case["expected_needs_retry"])
            result["expected_needs_retry"] = case["expected_needs_retry"]
            result["needs_retry_match"] = retry_match
            if retry_match:
                retry_matches += 1
            if case["expected_needs_retry"]:
                hard_retry_cases += 1
                if retry_match:
                    hard_retry_matches += 1

        expected_db_match = case.get("expected_db_match")
        if expected_db_match:
            db_match_cases += 1
            db_match_ok = normalize_text(result["database_match"]) == normalize_text(expected_db_match)
            result["expected_db_match"] = expected_db_match
            result["db_match_ok"] = db_match_ok
            if db_match_ok:
                db_match_matches += 1

        checks = []
        for key in ("food_name_match", "needs_retry_match", "db_match_ok"):
            if key in result:
                checks.append(bool(result[key]))
        result["passed"] = all(checks) if checks else True
        results.append(result)

        label = image_path.name
        print(
            f"{label}: status={response['status_code']} "
            f"food={result['food_name']!r} retry={result['needs_retry']} "
            f"db={result['database_match']!r} time_ms={result['processing_time_ms']}"
        )

    summary = {
        "total_cases": len(cases),
        "successful_cases": successful_cases,
        "exact_name_accuracy": {
            "matches": exact_name_matches,
            "cases": exact_name_cases,
            "percent": percentage(exact_name_matches, exact_name_cases),
        },
        "safe_retry_rate": {
            "matches": hard_retry_matches,
            "cases": hard_retry_cases,
            "percent": percentage(hard_retry_matches, hard_retry_cases),
        },
        "retry_decision_accuracy": {
            "matches": retry_matches,
            "cases": retry_cases,
            "percent": percentage(retry_matches, retry_cases),
        },
        "database_match_rate": {
            "matches": db_match_matches,
            "cases": db_match_cases,
            "percent": percentage(db_match_matches, db_match_cases),
        },
        "average_processing_time_ms": round(total_processing_ms / successful_cases, 1) if successful_cases else 0.0,
        "average_non_cache_processing_time_ms": round(non_cache_processing_ms / non_cache_cases, 1) if non_cache_cases else 0.0,
        "cache_hits": successful_cases - non_cache_cases,
        "all_cases_passed": all(result.get("passed", True) for result in results),
    }

    print("")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    if args.output_json:
        output_path = Path(args.output_json)
        output_path.write_text(
            json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        print(f"\nSaved detailed report to {output_path}")

    return 0 if summary["all_cases_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

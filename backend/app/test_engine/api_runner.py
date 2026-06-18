import copy
import json
import re
from dataclasses import dataclass
from typing import Any, Optional
from urllib.parse import urljoin

import httpx

VARIABLE_PATTERN = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
JSON_PATH_PATTERN = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)(?:\[(\d+)])?")


class AssertionFailure(Exception):
    pass


@dataclass
class StepExecutionResult:
    status: str
    request_snapshot: dict[str, Any]
    response_snapshot: dict[str, Any]
    error_message: Optional[str]
    duration_ms: int


def resolve_json_path(payload: Any, path: str) -> Any:
    if path == "$":
        return payload
    if not path.startswith("$."):
        raise AssertionFailure(f"unsupported jsonpath: {path}")

    current = payload
    for raw_part in path[2:].split("."):
        match = JSON_PATH_PATTERN.fullmatch(raw_part)
        if match is None:
            raise AssertionFailure(f"unsupported jsonpath: {path}")

        key, index = match.groups()
        if not isinstance(current, dict) or key not in current:
            raise AssertionFailure(f"jsonpath not found: {path}")
        current = current[key]

        if index is not None:
            if not isinstance(current, list):
                raise AssertionFailure(f"jsonpath target is not a list: {path}")
            position = int(index)
            if position >= len(current):
                raise AssertionFailure(f"jsonpath index out of range: {path}")
            current = current[position]

    return current


def substitute_variables(value: Any, variables: dict[str, str]) -> Any:
    if isinstance(value, str):
        return VARIABLE_PATTERN.sub(
            lambda match: variables.get(match.group(1), match.group(0)),
            value,
        )
    if isinstance(value, list):
        return [substitute_variables(item, variables) for item in value]
    if isinstance(value, dict):
        return {key: substitute_variables(item, variables) for key, item in value.items()}
    return value


def build_url(base_url: str, raw_url: str) -> str:
    if raw_url.startswith(("http://", "https://")):
        return raw_url
    return urljoin(f"{base_url.rstrip('/')}/", raw_url.lstrip("/"))


def get_json_response(response: httpx.Response) -> Any:
    try:
        return response.json()
    except ValueError:
        return None


def get_request_body_snapshot(body: Any) -> Any:
    if isinstance(body, (dict, list, str, int, float, bool)) or body is None:
        return body
    return str(body)


def assert_response(response: httpx.Response, assertion: dict[str, Any]) -> None:
    expected_status = assertion.get("status_code")
    if expected_status is not None and response.status_code != int(expected_status):
        raise AssertionFailure(
            f"expected status_code {expected_status}, got {response.status_code}",
        )

    jsonpath_assertions = assertion.get("jsonpath") or {}
    if not isinstance(jsonpath_assertions, dict):
        raise AssertionFailure("jsonpath assertion must be an object")

    if jsonpath_assertions:
        response_json = get_json_response(response)
        for path, expected_value in jsonpath_assertions.items():
            actual_value = resolve_json_path(response_json, path)
            if actual_value != expected_value:
                raise AssertionFailure(
                    f"jsonpath {path} expected {expected_value!r}, got {actual_value!r}",
                )


def extract_variables(response: httpx.Response, assertion: dict[str, Any]) -> dict[str, str]:
    extract_config = assertion.get("extract") or {}
    if not isinstance(extract_config, dict):
        return {}

    response_json = get_json_response(response)
    extracted: dict[str, str] = {}
    for key, path in extract_config.items():
        if not isinstance(key, str) or not isinstance(path, str):
            continue
        value = resolve_json_path(response_json, path)
        extracted[key] = str(value)
    return extracted


async def execute_api_step(
    *,
    client: httpx.AsyncClient,
    base_url: str,
    config: dict[str, Any],
    assertion: dict[str, Any],
    variables: dict[str, str],
) -> tuple[StepExecutionResult, dict[str, str]]:
    rendered_config = substitute_variables(copy.deepcopy(config), variables)
    method = str(rendered_config.get("method", "GET")).upper()
    raw_url = str(rendered_config.get("url", ""))
    url = build_url(base_url, raw_url)
    headers = rendered_config.get("headers") or {}
    query = rendered_config.get("query") or rendered_config.get("params") or {}
    body = rendered_config.get("body")
    timeout = float(rendered_config.get("timeout", 30))

    request_snapshot = {
        "method": method,
        "url": url,
        "headers": headers,
        "query": query,
        "body": get_request_body_snapshot(body),
    }

    try:
        response = await client.request(
            method,
            url,
            headers=headers,
            params=query,
            json=body if isinstance(body, (dict, list)) else None,
            content=body if isinstance(body, str) else None,
            timeout=timeout,
        )
        response_json = get_json_response(response)
        response_snapshot = {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "body": response_json if response_json is not None else response.text,
        }
        assert_response(response, assertion)
        extracted = extract_variables(response, assertion)
        try:
            duration_ms = int(response.elapsed.total_seconds() * 1000)
        except RuntimeError:
            duration_ms = 0

        return (
            StepExecutionResult(
                status="passed",
                request_snapshot=request_snapshot,
                response_snapshot=response_snapshot,
                error_message=None,
                duration_ms=duration_ms,
            ),
            extracted,
        )
    except Exception as exc:
        response_snapshot: dict[str, Any] = {}
        if isinstance(exc, httpx.HTTPStatusError):
            response_snapshot["status_code"] = exc.response.status_code
            response_snapshot["body"] = exc.response.text
        elif isinstance(exc, httpx.RequestError):
            response_snapshot["error"] = str(exc)

        return (
            StepExecutionResult(
                status="failed",
                request_snapshot=request_snapshot,
                response_snapshot=response_snapshot,
                error_message=str(exc),
                duration_ms=0,
            ),
            {},
        )


def normalize_variable_value(value: str) -> str:
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return value
    if isinstance(parsed, (dict, list)):
        return json.dumps(parsed)
    return str(parsed)

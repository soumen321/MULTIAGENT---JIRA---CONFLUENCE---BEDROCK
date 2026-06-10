"""Bedrock LLM client — Converse API (Nova, Claude, etc.) with Titan fallback."""

import json
import re
from functools import lru_cache

import boto3
from botocore.exceptions import ClientError

from jira_confluence_agent.settings import get_settings


@lru_cache
def _client():
    settings = get_settings()
    return boto3.client("bedrock-runtime", region_name=settings.aws_region)


def _use_titan_invoke(model_id: str) -> bool:
    return model_id.startswith("amazon.titan-text")


def ask(prompt: str, *, system: str = "", max_tokens: int = 2048) -> str:
    settings = get_settings()
    model_id = settings.bedrock_model_id
    user_text = f"{system}\n\n{prompt}".strip() if system else prompt

    if _use_titan_invoke(model_id):
        return _ask_titan(user_text, model_id, max_tokens)

    return _ask_converse(user_text, model_id, max_tokens)


def _ask_converse(user_text: str, model_id: str, max_tokens: int) -> str:
    kwargs: dict = {
        "modelId": model_id,
        "messages": [{"role": "user", "content": [{"text": user_text}]}],
        "inferenceConfig": {"maxTokens": max_tokens, "temperature": 0.1, "topP": 0.9},
    }
    try:
        response = _client().converse(**kwargs)
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code == "ValidationException" and "inference profile" in str(exc).lower():
            raise RuntimeError(
                f"Model '{model_id}' requires a Bedrock inference profile ARN. "
                "Set BEDROCK_MODEL_ID to an on-demand model such as amazon.nova-lite-v1:0 "
                "or use an inference profile ID from the AWS Bedrock console."
            ) from exc
        raise

    content = response.get("output", {}).get("message", {}).get("content", [])
    return content[0].get("text", "").strip() if content else ""


def _ask_titan(user_text: str, model_id: str, max_tokens: int) -> str:
    body = {
        "inputText": user_text,
        "textGenerationConfig": {
            "maxTokenCount": max_tokens,
            "temperature": 0.1,
            "topP": 0.9,
        },
    }
    response = _client().invoke_model(
        modelId=model_id,
        body=json.dumps(body),
        contentType="application/json",
        accept="application/json",
    )
    payload = json.loads(response["body"].read())
    return payload.get("results", [{}])[0].get("outputText", "").strip()


def ask_json(prompt: str, *, system: str = "") -> dict:
    raw = ask(prompt, system=system, max_tokens=1024)
    raw = re.sub(r"^```(?:json)?\s*", "", raw.strip())
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)

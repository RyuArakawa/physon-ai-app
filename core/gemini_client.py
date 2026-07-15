from __future__ import annotations

import os
from collections.abc import Iterator

import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import APIError

DEFAULT_MODEL = "gemini-flash-lite-latest"
AVAILABLE_MODELS = ["gemini-flash-lite-latest", "gemini-flash-latest", "gemini-pro-latest"]


class GeminiConfigError(Exception):
    pass


class GeminiGenerationError(Exception):
    pass


def _load_api_key() -> str | None:
    key = st.session_state.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY")
    return key if key else None


def is_configured() -> bool:
    return _load_api_key() is not None


def set_session_api_key(api_key: str) -> None:
    st.session_state["gemini_api_key"] = api_key.strip()


def clear_session_api_key() -> None:
    st.session_state.pop("gemini_api_key", None)


def has_session_api_key() -> bool:
    return bool(st.session_state.get("gemini_api_key"))


@st.cache_resource
def _build_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


def get_client() -> genai.Client:
    api_key = _load_api_key()
    if not api_key:
        raise GeminiConfigError(
            "GEMINI_API_KEYが設定されていません。画面上部からAPIキーを入力するか、"
            ".envファイルを確認してください。"
        )
    return _build_client(api_key)


def _build_config(
    system_instruction: str | None,
    temperature: float,
    max_output_tokens: int | None,
) -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )


def generate(
    prompt: str,
    *,
    system_instruction: str | None = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_output_tokens: int | None = None,
) -> str:
    try:
        client = get_client()
        config = _build_config(system_instruction, temperature, max_output_tokens)
        response = client.models.generate_content(model=model, contents=prompt, config=config)
        return response.text or ""
    except GeminiConfigError:
        raise
    except APIError as e:
        raise GeminiGenerationError(f"Gemini APIエラーが発生しました: {e.message}") from e
    except Exception as e:
        raise GeminiGenerationError(f"生成中にエラーが発生しました: {e}") from e


def generate_stream(
    prompt: str,
    *,
    system_instruction: str | None = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_output_tokens: int | None = None,
) -> Iterator[str]:
    try:
        client = get_client()
        config = _build_config(system_instruction, temperature, max_output_tokens)
        stream = client.models.generate_content_stream(model=model, contents=prompt, config=config)
        for chunk in stream:
            if chunk.text:
                yield chunk.text
    except GeminiConfigError:
        raise
    except APIError as e:
        raise GeminiGenerationError(f"Gemini APIエラーが発生しました: {e.message}") from e
    except Exception as e:
        raise GeminiGenerationError(f"生成中にエラーが発生しました: {e}") from e

import importlib
from pathlib import Path
from unittest.mock import MagicMock

import pytest


@pytest.fixture
def provider_module(monkeypatch):
    source_dir = Path(__file__).resolve().parents[1] / "src" / "tiny_code_agent"
    monkeypatch.syspath_prepend(str(source_dir))
    return importlib.import_module("provider")


def test_chat_converts_and_preserves_messages(provider_module, monkeypatch):
    client = MagicMock()
    client.chat.completions.create.return_value.choices[0].message.content = "answer"
    monkeypatch.setattr(provider_module, "OpenAI", lambda **kwargs: client)
    config = provider_module.ProviderConfig("OpenAI", "https://example.com", "model")
    provider = provider_module.OpenAIProvider(config)
    messages = [
        {"role": "system", "content": "instructions", "name": "system-name"},
        {"role": "developer", "content": "instructions"},
        {"role": "user", "content": "question", "extension": "value"},
        {"role": "assistant", "content": "response", "refusal": ""},
        {"role": "tool", "content": "result", "tool_call_id": "call-1"},
        {"role": "function", "content": "result", "name": "function-name"},
    ]

    assert provider.chat(messages) == "answer"
    sent = client.chat.completions.create.call_args.kwargs
    assert sent == {"model": "model", "messages": messages}
    assert all(
        sent_message is not original
        for sent_message, original in zip(sent["messages"], messages, strict=True)
    )


@pytest.mark.parametrize(
    "message",
    [
        {},
        {"role": "unknown", "content": "text"},
        {"role": "user"},
        {"role": "tool", "content": "text"},
        {"role": "function", "content": "text"},
        {"role": "assistant", "content": "text", "tool_calls": "invalid"},
        {"role": "user", "content": 123},
    ],
)
def test_chat_rejects_invalid_messages_before_call(provider_module, monkeypatch, message):
    client = MagicMock()
    monkeypatch.setattr(provider_module, "OpenAI", lambda **kwargs: client)
    config = provider_module.ProviderConfig("OpenAI", "https://example.com", "model")
    provider = provider_module.OpenAIProvider(config)

    with pytest.raises(ValueError):
        provider.chat([message])
    client.chat.completions.create.assert_not_called()

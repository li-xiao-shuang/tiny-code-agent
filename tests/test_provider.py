from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest


@pytest.fixture
def provider_module():
    from tiny_code_agent import provider

    return provider


def _chunk(content: str | None = None, finish_reason: str | None = None):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                delta=SimpleNamespace(content=content),
                finish_reason=finish_reason,
            )
        ]
    )


def test_chat_streams_and_preserves_messages(provider_module, monkeypatch):
    client = MagicMock()
    client.chat.completions.create.return_value = iter(
        [
            _chunk("ans"),
            _chunk("wer"),
            _chunk(None, finish_reason="stop"),
        ]
    )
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

    assert list(provider.chat(messages)) == ["ans", "wer"]
    sent = client.chat.completions.create.call_args.kwargs
    assert sent == {"model": "model", "messages": messages, "stream": True}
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
        list(provider.chat([message]))
    client.chat.completions.create.assert_not_called()

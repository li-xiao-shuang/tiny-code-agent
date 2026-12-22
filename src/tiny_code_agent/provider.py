import os
from collections.abc import Callable, Iterator
from enum import Enum
from typing import Protocol, cast

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

from .config import AgentConfig, ProviderConfig


# 定义一个消息类，表示聊天消息
class Message:
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content


class MessageRole(Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


# 定义一个枚举类，表示提供者的类型
class ProviderType(Enum):
    OPENAI = "OpenAI"


# 定义一个协议类，表示提供者的接口
class Provider(Protocol):
    def get_type(self) -> str:
        """返回提供者的类型。"""
        ...

    def chat(self, messages: list[dict[str, str]]) -> Iterator[str]:
        """根据给定的消息生成响应。"""
        ...


def _to_openai_message(message: dict[str, str]) -> ChatCompletionMessageParam:
    """校验通用消息并转换为 OpenAI SDK 的消息类型。"""
    if not all(isinstance(key, str) and isinstance(value, str) for key, value in message.items()):
        raise ValueError("Message keys and values must be strings")

    role = message.get("role")
    if role not in {"user", "assistant", "system", "developer", "tool", "function"}:
        raise ValueError(f"Unsupported message role: {role!r}")
    if role != "assistant" and "content" not in message:
        raise ValueError(f"Message with role {role!r} requires content")
    if role == "tool" and "tool_call_id" not in message:
        raise ValueError("Tool message requires tool_call_id")
    if role == "function" and "name" not in message:
        raise ValueError("Function message requires name")
    if role == "assistant" and any(
        key in message for key in ("audio", "function_call", "tool_calls")
    ):
        raise ValueError(
            "Assistant audio, function_call and tool_calls require structured values",
        )

    # The SDK uses a union of TypedDicts; the role and required fields are checked
    # above.
    return cast(ChatCompletionMessageParam, message.copy())


# 定义一个 OpenAI 提供者类，实现 Provider 协议
class OpenAIProvider(Provider):
    def __init__(self, provider_config: ProviderConfig) -> None:
        self.provider_config = provider_config
        self.client = OpenAI(
            api_key=os.environ.get("OPENAI_API_KEY"),
            base_url=self.provider_config.base_url,
        )

    def get_type(self) -> str:
        return ProviderType.OPENAI.name

    def chat(self, messages: list[dict[str, str]]) -> Iterator[str]:
        # 调用 OpenAI 的 chat.completions.create 方法进行对话
        stream = self.client.chat.completions.create(
            model=self.provider_config.model_name,
            messages=[_to_openai_message(message) for message in messages],
            stream=True,
        )
        for chunk in stream:
            if not chunk.choices:
                continue
            content = chunk.choices[0].delta.content
            if content:
                yield content


# 定义一个字典，将提供者类型映射到对应的提供者类
_PROVIDER_CLASSES: dict[str, Callable[[ProviderConfig], Provider]] = {
    ProviderType.OPENAI.value: OpenAIProvider,
}


# 定义一个函数，根据提供者配置创建对应的提供者实例
def create_provider(config: AgentConfig) -> Provider:
    """根据提供者配置创建对应的提供者实例。"""
    provider_config = config.provider_config
    provider_class = _PROVIDER_CLASSES.get(provider_config.provider_name)
    if provider_class is None:
        raise ValueError(f"Unsupported provider: {provider_config.provider_name}")
    return provider_class(provider_config)

import os
from collections.abc import Callable
from enum import Enum
from typing import Protocol, cast

from config import AgentConfig, ProviderConfig
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam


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

    def chat(self, messages: list[Message]) -> str:
        """根据给定的消息生成响应。"""
        ...


# 定义一个 OpenAI 提供者类，实现 Provider 协议
class OpenAIProvider(Provider):
    def __init__(self, provider_config: ProviderConfig) -> None:
        self.provider_config = provider_config

    def get_type(self) -> str:
        return ProviderType.OPENAI.name

    def chat(self, messages: list[Message]) -> str:
        # 创建 OpenAI 客户端
        client = OpenAI(
            api_key=os.environ.get("OPENAI_API_KEY"),
            base_url=self.provider_config.base_url,
        )

        # 调用 OpenAI 的 chat.completions.create 方法进行对话
        completion = client.chat.completions.create(
            model=self.provider_config.model_name,
            messages=cast(
                list[ChatCompletionMessageParam],
                [{"role": msg.role, "content": msg.content} for msg in messages],
            ),
        )

        return completion.choices[0].message.content or ""


# 定义一个字典，将提供者类型映射到对应的提供者类
_PROVIDER_CLASSES: dict[str, Callable[[ProviderConfig], Provider]] = {
    ProviderType.OPENAI.name: OpenAIProvider,
    ProviderType.OPENAI.value: OpenAIProvider,
}


# 定义一个函数，根据提供者配置创建对应的提供者实例
def create_provider(config: AgentConfig) -> Provider:
    """根据提供者配置创建对应的提供者实例。"""
    provider_config = config.provider_config
    provider_class = _PROVIDER_CLASSES.get(provider_config.provider_name)
    if provider_class is None:
        provider_class = _PROVIDER_CLASSES.get(provider_config.provider_name.upper())
    if provider_class is None:
        raise ValueError(f"Unsupported provider: {provider_config.provider_name}")
    return provider_class(provider_config)

from .provider import Message, MessageRole

_MESSAGE_HISTORY: list[Message] = []


def init_system_message(system_prompt: str) -> None:
    """初始化系统消息。"""
    _MESSAGE_HISTORY.append(
        Message(role=MessageRole.SYSTEM.value, content=system_prompt),
    )


def add_user_message(content: str) -> None:
    """添加用户消息到历史记录。"""
    _MESSAGE_HISTORY.append(Message(role=MessageRole.USER.value, content=content))


def add_assistant_message(content: str) -> None:
    """添加助手消息到历史记录。"""
    _MESSAGE_HISTORY.append(Message(role=MessageRole.ASSISTANT.value, content=content))


def get_message_history() -> list[dict[str, str]]:
    """获取消息历史记录。"""
    return [{"role": msg.role, "content": msg.content} for msg in _MESSAGE_HISTORY]

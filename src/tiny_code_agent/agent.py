from collections.abc import Iterator

from dotenv import load_dotenv

from .config import AgentConfig
from .conversation import (
    add_assistant_message,
    add_user_message,
    get_message_history,
    init_system_message,
)
from .provider import create_provider


class CodingAgent:
    def __init__(self, agent_config: AgentConfig):
        load_dotenv()
        self.agent_config = agent_config
        self.turns = agent_config.max_turns
        init_system_message(self.agent_config.system_prompt)
        self.provider = create_provider(self.agent_config)

    def chat(self, message: str) -> Iterator[str]:
        # 定义一个消息列表，类型是Message
        add_user_message(content=message)
        messages = get_message_history()

        # 创建提供者实例并进行对话
        full_response = ""
        for chunk in self.provider.chat(messages):
            full_response += chunk
            yield chunk

        add_assistant_message(content=full_response)

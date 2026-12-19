from config import AgentConfig
from dotenv import load_dotenv
from provider import Message, MessageRole, create_provider


class CodingAgent:
    def __init__(self, agent_config: AgentConfig):
        self.agent_config = agent_config
        self.turns = agent_config.max_turns
        load_dotenv()

    def chat(self, message: str) -> str:
        # 定义一个消息列表，类型是Message
        messages = [
            Message(
                role=MessageRole.SYSTEM.value,
                content=self.agent_config.system_prompt,
            ),
            Message(role=MessageRole.USER.value, content=message),
        ]

        # 创建提供者实例并进行对话
        provider = create_provider(self.agent_config)
        return provider.chat(messages)

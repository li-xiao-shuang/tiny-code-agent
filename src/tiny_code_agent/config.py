# 定义一个 ProviderConfig 类，用于存储提供者的配置
class ProviderConfig:
    def __init__(self, provider_name: str, base_url: str, model_name: str):
        self.provider_name = provider_name
        self.base_url = base_url
        self.model_name = model_name


# 最大对话轮数
MAX_TURNS = 5


# 定义一个 AgentConfig 类，用于存储代理的配置
class AgentConfig:
    provider_config: ProviderConfig
    max_turns: int = MAX_TURNS
    system_prompt: str = (
        "You are a helpful coding assistant. Please provide accurate and concise code solutions."
    )

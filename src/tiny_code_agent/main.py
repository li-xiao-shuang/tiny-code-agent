from agent import CodingAgent
from config import AgentConfig, ProviderConfig
from provider import ProviderType


def main() -> None:
    # 定义提供者配置
    provider = ProviderConfig(
        provider_name=ProviderType.OPENAI.value,
        base_url="https://api.deepseek.com",
        model_name="deepseek-flash",
    )
    # 定义代理配置
    agent_config = AgentConfig()
    agent_config.provider_config = provider

    # 创建 CodingAgent 实例并进行对话
    coding_agent = CodingAgent(agent_config)
    response = coding_agent.chat("请你介绍下自己")
    print(response)


if __name__ == "__main__":
    main()

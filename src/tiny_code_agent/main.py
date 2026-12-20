from agent import CodingAgent
from cli import Cli
from config import AgentConfig, ProviderConfig
from provider import ProviderType

coding_agent = None
cli = None

if __name__ == "__main__":
    if not coding_agent:
        # 定义提供者配置
        provider = ProviderConfig(
            provider_name=ProviderType.OPENAI.value,
            base_url="https://api.deepseek.com",
            model_name="deepseek-flash",
        )
        # 定义代理配置
        agent_config = AgentConfig()
        agent_config.provider_config = provider

        # 创建 CodingAgent 实例
        coding_agent = CodingAgent(agent_config)
    if not cli:
        cli = Cli()

    while True:
        user_input = input("用户: ")
        if user_input.lower() in ["exit"]:
            break
        response = coding_agent.chat(user_input)
        cli.print_assistant_message(response)

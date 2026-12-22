from .agent import CodingAgent
from .cli import Cli, prompt_user
from .config import AgentConfig, ProviderConfig
from .provider import ProviderType


def main() -> None:
    provider = ProviderConfig(
        provider_name=ProviderType.OPENAI.value,
        base_url="https://api.deepseek.com",
        model_name="deepseek-flash",
    )
    agent_config = AgentConfig()
    agent_config.provider_config = provider

    coding_agent = CodingAgent(agent_config)
    cli = Cli()

    while True:
        user_input = prompt_user("User")
        if user_input.lower() in ["exit"]:
            break
        cli.stream_assistant_message(coding_agent.chat(user_input))
        cli.print_separator()


if __name__ == "__main__":
    main()

from rich.console import Console
from rich.markdown import Markdown
from rich.prompt import Prompt


class Cli:
    def __init__(self):
        self.console = Console()

    def print_assistant_message(self, message: str):
        self.console.print(
            Markdown("Assistant: " + message),
        )

    # 消息分隔符
    def print_separator(self):
        self.console.rule(style="dim")

    def prompt_user(self, prompt_message: str) -> str:
        return Prompt.ask(prompt_message)

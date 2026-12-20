from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel


class Cli:
    def __init__(self):
        self.console = Console()

    def print_user_message(self, message: str):
        self.console.print(Panel(message, title="用户"))

    def print_assistant_message(self, message: str):
        self.console.print(
            Panel(
                Markdown(message),
                title="Assistant",
            ),
        )

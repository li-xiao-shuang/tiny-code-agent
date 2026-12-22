from collections.abc import Iterable

from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.prompt import Prompt

USER_STYLE = "bold cyan"
ASSISTANT_STYLE = "bold green"


def prompt_user(prompt_message: str) -> str:
    return Prompt.ask(f"[{USER_STYLE}]{prompt_message}[/]")


class Cli:
    def __init__(self):
        self.console = Console()

    # 打印助手消息
    def print_assistant_message(self, message: str):
        self.console.print(f"[{ASSISTANT_STYLE}]Assistant[/]:")
        self.console.print(Markdown(message))

    # 消息分隔符
    def print_separator(self):
        self.console.rule(style="dim")

    # 流式打印助手消息（使用 Markdown 实时渲染）
    def stream_assistant_message(self, chunks: Iterable[str]) -> str:
        self.console.print(f"[{ASSISTANT_STYLE}]Assistant[/]:")
        full_content = ""
        with Live(
            Markdown(""),
            console=self.console,
            refresh_per_second=15,
            transient=False,
        ) as live:
            for chunk in chunks:
                full_content += chunk
                live.update(Markdown(full_content))
        return full_content

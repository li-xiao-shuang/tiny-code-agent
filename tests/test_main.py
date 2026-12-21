from importlib.metadata import entry_points
from unittest.mock import MagicMock

from tiny_code_agent import main as main_module


def test_console_scripts_point_to_main():
    scripts = {entry.name: entry for entry in entry_points(group="console_scripts")}
    for name in ["tiny-code-agent"]:
        assert scripts[name].load() is main_module.main


def test_main_handles_messages_and_exit(monkeypatch):
    agent = MagicMock()
    agent.chat.return_value = "answer"
    cli = MagicMock()
    inputs = iter(["question", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(inputs))
    monkeypatch.setattr(main_module, "CodingAgent", lambda config: agent)
    monkeypatch.setattr(main_module, "Cli", lambda: cli)

    main_module.main()

    agent.chat.assert_called_once_with("question")
    cli.print_assistant_message.assert_called_once_with("answer")

from importlib.metadata import entry_points
from unittest.mock import MagicMock

from tiny_code_agent import main as main_module


def test_console_scripts_point_to_main():
    scripts = {entry.name: entry for entry in entry_points(group="console_scripts")}
    for name in ["tinycode"]:
        assert scripts[name].load() is main_module.main


def test_main_handles_messages_and_exit(monkeypatch):
    agent = MagicMock()
    agent.chat.return_value = iter(["an", "swer"])
    cli = MagicMock()
    monkeypatch.setattr(main_module, "CodingAgent", lambda config: agent)
    monkeypatch.setattr(main_module, "Cli", lambda: cli)
    monkeypatch.setattr(main_module, "prompt_user", MagicMock(side_effect=["question", "exit"]))

    main_module.main()

    main_module.prompt_user.assert_called_with("User")
    assert main_module.prompt_user.call_count == 2
    agent.chat.assert_called_once_with("question")
    cli.stream_assistant_message.assert_called_once()
    assert "".join(cli.stream_assistant_message.call_args.args[0]) == "answer"
    cli.print_separator.assert_called_once_with()

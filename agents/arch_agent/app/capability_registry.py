from __future__ import annotations

from shared.models.agent_models import AgentActionResult

from app.implementations.files_linux import LinuxFilesHandler
from app.implementations.commands_linux import LinuxCommandsHandler
from app.implementations.apps_linux import LinuxAppsHandler
from app.implementations.settings_linux import LinuxSettingsHandler
from app.implementations.voice_linux import LinuxVoiceHandler


class LinuxCapabilityRegistry:
    def __init__(self):
        self.files = LinuxFilesHandler()
        self.commands = LinuxCommandsHandler()
        self.apps = LinuxAppsHandler()
        self.settings = LinuxSettingsHandler()
        self.voice = LinuxVoiceHandler()

    def execute(self, action_name: str, parameters: dict, lang: str) -> AgentActionResult:
        if action_name == "create_folder":
            return self.files.create_folder(parameters.get("path", ""), lang)

        if action_name == "create_file":
            return self.files.create_file(parameters.get("path", ""), lang)

        if action_name == "write_file":
            return self.files.write_file(parameters.get("path", ""), parameters.get("content", ""), lang)

        if action_name == "append_file":
            return self.files.append_file(parameters.get("path", ""), parameters.get("content", ""), lang)

        if action_name == "clear_file":
            return self.files.clear_file(parameters.get("path", ""), parameters.get("confirmed", False), lang)

        if action_name == "delete_file":
            return self.files.delete_file(parameters.get("path", ""), parameters.get("confirmed", False), lang)

        if action_name == "delete_folder":
            return self.files.delete_folder(parameters.get("path", ""), parameters.get("confirmed", False), lang)

        if action_name == "list_folder":
            return self.files.list_folder(parameters.get("path", ""), lang)

        if action_name == "run_shell_command":
            return self.commands.run_shell_command(
                parameters.get("command", ""),
                parameters.get("working_dir"),
                parameters.get("confirmed", False),
                lang
            )

        if action_name == "run_python_script":
            return self.commands.run_python_script(
                parameters.get("code", ""),
                parameters.get("working_dir"),
                parameters.get("python_bin", "python"),
                parameters.get("confirmed", False),
                lang
            )

        if action_name == "open_path" or action_name == "open_file" or action_name == "open_folder":
            return self.apps.open_path(parameters.get("path", ""), lang)

        if action_name == "change_os_setting":
            return self.settings.change_setting(
                parameters.get("setting_name", ""),
                parameters.get("value"),
                parameters.get("confirmed", False),
                lang
            )

        if action_name == "tts_speak":
            return self.voice.tts_speak(
                parameters.get("text", ""),
                lang,
                parameters.get("voice")
            )

        return AgentActionResult(
            success=False,
            message="Action inconnue." if lang == "fr" else "Unknown action."
        )
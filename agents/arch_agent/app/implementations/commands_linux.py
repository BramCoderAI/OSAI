from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from shared.models.agent_models import AgentActionResult


class LinuxCommandsHandler:
    def run_shell_command(self, command: str, working_dir: str | None, confirmed: bool, lang: str) -> AgentActionResult:
        if not confirmed:
            return AgentActionResult(
                success=False,
                requires_confirmation=True,
                pending_action_parameters={
                    "command": command,
                    "working_dir": working_dir
                },
                message="Cette action nécessite une confirmation : exécuter une commande shell" if lang == "fr"
                else "This action requires confirmation: execute a shell command"
            )

        try:
            cwd = str(Path(working_dir).expanduser().resolve()) if working_dir else None
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=120
            )
            return AgentActionResult(
                success=True,
                message="La commande a été exécutée." if lang == "fr" else "The command has been executed.",
                data={
                    "returncode": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr
                }
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))

    def run_python_script(self, code: str, working_dir: str | None, python_bin: str, confirmed: bool, lang: str) -> AgentActionResult:
        if not confirmed:
            return AgentActionResult(
                success=False,
                requires_confirmation=True,
                pending_action_parameters={
                    "code": code,
                    "working_dir": working_dir,
                    "python_bin": python_bin
                },
                message="Cette action nécessite une confirmation : exécuter un script Python" if lang == "fr"
                else "This action requires confirmation: execute a Python script"
            )

        temp_file = None

        try:
            cwd = str(Path(working_dir).expanduser().resolve()) if working_dir else None

            with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
                f.write(code)
                temp_file = Path(f.name)

            result = subprocess.run(
                [python_bin, str(temp_file)],
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=120
            )

            return AgentActionResult(
                success=True,
                message="Le script Python a été exécuté." if lang == "fr" else "The Python script has been executed.",
                data={
                    "returncode": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr
                }
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))
        finally:
            if temp_file and temp_file.exists():
                try:
                    temp_file.unlink()
                except Exception:
                    pass
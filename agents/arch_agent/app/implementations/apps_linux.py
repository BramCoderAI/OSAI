from __future__ import annotations

import os
import platform
import shlex
import subprocess
from pathlib import Path

from shared.models.agent_models import AgentActionResult


class LinuxAppsHandler:
    def open_application(self, command: str, app_name: str, lang: str) -> AgentActionResult:
        try:
            args = shlex.split(command)
            subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                start_new_session=True,
            )
            return AgentActionResult(
                success=True,
                message=f'J\'ai lancé "{app_name}".' if lang == "fr" else f'I launched "{app_name}".'
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))

    def open_path(self, path: str, lang: str) -> AgentActionResult:
        try:
            target = str(Path(path).expanduser().resolve())
            subprocess.Popen(
                ["xdg-open", target],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                start_new_session=True,
            )
            return AgentActionResult(
                success=True,
                message=f'J\'ai ouvert "{target}".' if lang == "fr" else f'I opened "{target}".'
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))
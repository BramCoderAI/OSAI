from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from shared.models.agent_models import AgentActionResult


class LinuxVoiceHandler:
    def tts_speak(self, text: str, lang: str, voice: str | None = None) -> AgentActionResult:
        if not text.strip():
            return AgentActionResult(
                success=False,
                message="Texte vide." if lang == "fr" else "Empty text."
            )

        try:
            if shutil.which("spd-say"):
                subprocess.Popen(
                    ["spd-say", text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    start_new_session=True,
                )
                return AgentActionResult(
                    success=True,
                    message="Lecture vocale lancée." if lang == "fr" else "Speech playback started."
                )

            return AgentActionResult(
                success=False,
                message="Aucun moteur TTS Linux disponible pour le moment." if lang == "fr"
                else "No Linux TTS engine is currently available."
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))
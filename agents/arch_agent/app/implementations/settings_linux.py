from __future__ import annotations

import shutil
import subprocess

from shared.models.agent_models import AgentActionResult


class LinuxSettingsHandler:
    def change_setting(self, setting_name: str, value, confirmed: bool, lang: str) -> AgentActionResult:
        if not confirmed:
            return AgentActionResult(
                success=False,
                requires_confirmation=True,
                pending_action_parameters={
                    "setting_name": setting_name,
                    "value": value
                },
                message=(
                    f'Cette action nécessite une confirmation : modifier le paramètre système "{setting_name}"'
                    if lang == "fr" else f'This action requires confirmation: change the OS setting "{setting_name}"'
                )
            )

        handler = {
            "volume": self._set_volume,
            "mute": self._set_mute,
            "wifi": self._set_wifi,
            "bluetooth": self._set_bluetooth,
            "dark_mode": self._set_dark_mode,
        }.get(setting_name)

        if handler is None:
            return AgentActionResult(
                success=False,
                message=f'Le paramètre "{setting_name}" n\'est pas supporté sur cet OS ou dans cet environnement.'
                if lang == "fr" else f'The setting "{setting_name}" is not supported on this OS or in this environment.'
            )

        success = handler(value)
        if success:
            return AgentActionResult(
                success=True,
                message=f'Le paramètre "{setting_name}" a été modifié.' if lang == "fr" else f'The setting "{setting_name}" has been changed.'
            )

        return AgentActionResult(
            success=False,
            message=f'Le paramètre "{setting_name}" n\'est pas supporté sur cet OS ou dans cet environnement.'
            if lang == "fr" else f'The setting "{setting_name}" is not supported on this OS or in this environment.'
        )

    def _run(self, args: list[str]) -> bool:
        try:
            result = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
            return result.returncode == 0
        except Exception:
            return False

    def _set_volume(self, value) -> bool:
        try:
            percent = max(0, min(100, int(value)))
        except Exception:
            return False

        if shutil.which("wpctl") and self._run(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{percent}%"]):
            return True
        if shutil.which("pactl") and self._run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{percent}%"]):
            return True
        if shutil.which("amixer") and self._run(["amixer", "sset", "Master", f"{percent}%"]):
            return True
        return False

    def _set_mute(self, value) -> bool:
        enabled = self._to_bool(value)
        if enabled is None:
            return False

        if shutil.which("wpctl") and self._run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "1" if enabled else "0"]):
            return True
        if shutil.which("pactl") and self._run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "yes" if enabled else "no"]):
            return True
        if shutil.which("amixer") and self._run(["amixer", "sset", "Master", "mute" if enabled else "unmute"]):
            return True
        return False

    def _set_wifi(self, value) -> bool:
        enabled = self._to_bool(value)
        if enabled is None:
            return False
        if shutil.which("nmcli"):
            return self._run(["nmcli", "radio", "wifi", "on" if enabled else "off"])
        return False

    def _set_bluetooth(self, value) -> bool:
        enabled = self._to_bool(value)
        if enabled is None:
            return False
        if shutil.which("rfkill") and self._run(["rfkill", "unblock" if enabled else "block", "bluetooth"]):
            return True
        if shutil.which("bluetoothctl") and self._run(["bluetoothctl", "power", "on" if enabled else "off"]):
            return True
        return False

    def _set_dark_mode(self, value) -> bool:
        enabled = self._to_bool(value)
        if enabled is None:
            return False
        if shutil.which("gsettings"):
            return self._run(["gsettings", "set", "org.gnome.desktop.interface", "color-scheme", "prefer-dark" if enabled else "default"])
        return False

    def _to_bool(self, value):
        if isinstance(value, bool):
            return value
        if isinstance(value, int):
            return value != 0
        if isinstance(value, str):
            normalized = value.lower().strip()
            if normalized in {"true", "1", "on", "yes", "enable", "enabled", "active", "activate"}:
                return True
            if normalized in {"false", "0", "off", "no", "disable", "disabled", "inactive", "deactivate"}:
                return False
        return None
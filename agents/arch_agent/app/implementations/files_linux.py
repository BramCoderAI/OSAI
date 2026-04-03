from __future__ import annotations

import shutil
from pathlib import Path

from shared.models.agent_models import AgentActionResult


class LinuxFilesHandler:
    def create_folder(self, path: str, lang: str) -> AgentActionResult:
        try:
            target = Path(path).expanduser().resolve()
            target.mkdir(parents=True, exist_ok=True)
            return AgentActionResult(
                success=True,
                message=f'Le dossier "{target}" a été créé.' if lang == "fr" else f'Folder "{target}" has been created.'
            )
        except Exception as e:
            return AgentActionResult(
                success=False,
                message=str(e)
            )

    def create_file(self, path: str, lang: str) -> AgentActionResult:
        try:
            target = Path(path).expanduser().resolve()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.touch(exist_ok=True)
            return AgentActionResult(
                success=True,
                message=f'Le fichier "{target}" a été créé.' if lang == "fr" else f'File "{target}" has been created.'
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))

    def write_file(self, path: str, content: str, lang: str) -> AgentActionResult:
        try:
            target = Path(path).expanduser().resolve()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            return AgentActionResult(
                success=True,
                message=f'Le fichier "{target}" a été rempli.' if lang == "fr" else f'File "{target}" has been written.'
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))

    def append_file(self, path: str, content: str, lang: str) -> AgentActionResult:
        try:
            target = Path(path).expanduser().resolve()
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "a", encoding="utf-8") as f:
                f.write(content)
            return AgentActionResult(
                success=True,
                message=f'Du contenu a été ajouté dans "{target}".' if lang == "fr" else f'Content has been appended to "{target}".'
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))

    def clear_file(self, path: str, confirmed: bool, lang: str) -> AgentActionResult:
        target = Path(path).expanduser().resolve()

        if not confirmed:
            return AgentActionResult(
                success=False,
                requires_confirmation=True,
                pending_action_parameters={"path": path},
                message="Cette action nécessite une confirmation : vider le contenu du fichier" if lang == "fr"
                else "This action requires confirmation: clear the file content"
            )

        try:
            target.write_text("", encoding="utf-8")
            return AgentActionResult(
                success=True,
                message=f'Le contenu du fichier "{target}" a été vidé.' if lang == "fr" else f'The content of file "{target}" has been cleared.'
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))

    def delete_file(self, path: str, confirmed: bool, lang: str) -> AgentActionResult:
        target = Path(path).expanduser().resolve()

        if not confirmed:
            return AgentActionResult(
                success=False,
                requires_confirmation=True,
                pending_action_parameters={"path": path},
                message="Cette action nécessite une confirmation : supprimer le fichier" if lang == "fr"
                else "This action requires confirmation: delete the file"
            )

        try:
            if target.exists() and target.is_file():
                target.unlink()
                return AgentActionResult(
                    success=True,
                    message=f'Le fichier "{target}" a été supprimé.' if lang == "fr" else f'File "{target}" has been deleted.'
                )
            return AgentActionResult(
                success=False,
                message=f'Le chemin "{target}" est introuvable.' if lang == "fr" else f'Path "{target}" was not found.'
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))

    def delete_folder(self, path: str, confirmed: bool, lang: str) -> AgentActionResult:
        target = Path(path).expanduser().resolve()

        if not confirmed:
            return AgentActionResult(
                success=False,
                requires_confirmation=True,
                pending_action_parameters={"path": path},
                message="Cette action nécessite une confirmation : supprimer le dossier" if lang == "fr"
                else "This action requires confirmation: delete the folder"
            )

        try:
            if target.exists() and target.is_dir():
                shutil.rmtree(target)
                return AgentActionResult(
                    success=True,
                    message=f'Le dossier "{target}" a été supprimé.' if lang == "fr" else f'Folder "{target}" has been deleted.'
                )
            return AgentActionResult(
                success=False,
                message=f'Le chemin "{target}" est introuvable.' if lang == "fr" else f'Path "{target}" was not found.'
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))

    def list_folder(self, path: str, lang: str) -> AgentActionResult:
        try:
            target = Path(path).expanduser().resolve()
            if not target.exists() or not target.is_dir():
                return AgentActionResult(
                    success=False,
                    message=f'Le chemin "{target}" est introuvable.' if lang == "fr" else f'Path "{target}" was not found.'
                )

            items = []
            for entry in sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
                items.append({
                    "name": entry.name,
                    "type": "folder" if entry.is_dir() else "file",
                    "path": str(entry)
                })

            return AgentActionResult(
                success=True,
                message=f'Contenu du dossier "{target}" récupéré.' if lang == "fr" else f'Folder content for "{target}" retrieved.',
                data=items
            )
        except Exception as e:
            return AgentActionResult(success=False, message=str(e))
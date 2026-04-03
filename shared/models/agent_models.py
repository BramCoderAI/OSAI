from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


AgentOS = Literal["linux", "windows"]
ActionName = Literal[
    "open_application",
    "open_file",
    "open_folder",
    "open_path",
    "create_folder",
    "create_file",
    "write_file",
    "append_file",
    "clear_file",
    "delete_file",
    "delete_folder",
    "list_folder",
    "run_shell_command",
    "run_python_script",
    "change_os_setting",
    "tts_speak"
]


class AgentActionRequest(BaseModel):
    action_name: ActionName
    action_parameters: dict[str, Any] = Field(default_factory=dict)


class AgentBatchRequest(BaseModel):
    actions: list[AgentActionRequest] = Field(default_factory=list)


class AgentActionResult(BaseModel):
    success: bool
    message: str
    data: dict[str, Any] | list[dict[str, Any]] | None = None
    requires_confirmation: bool = False
    pending_action_parameters: dict[str, Any] | None = None


class AgentBatchItemResult(BaseModel):
    index: int
    action_name: str | None
    result: AgentActionResult


class AgentBatchResult(BaseModel):
    success: bool
    results: list[AgentBatchItemResult] = Field(default_factory=list)


class AgentCapabilityInfo(BaseModel):
    name: str
    supported: bool
    description: str


class AgentInfo(BaseModel):
    agent_name: str
    os_name: AgentOS | str
    capabilities: list[AgentCapabilityInfo] = Field(default_factory=list)
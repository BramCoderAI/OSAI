from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.config import AGENT_NAME
from app.capability_registry import LinuxCapabilityRegistry
from shared.models.agent_models import AgentBatchRequest, AgentBatchResult, AgentBatchItemResult, AgentInfo, AgentCapabilityInfo


app = FastAPI(title="Arch Agent")
registry = LinuxCapabilityRegistry()


class ExecuteRequest(BaseModel):
    action_name: str
    action_parameters: dict = {}
    lang: str = "fr"


class ExecuteBatchRequest(BaseModel):
    actions: list[dict]
    lang: str = "fr"


@app.get("/")
def root():
    return {"message": "Arch agent OK"}


@app.get("/info", response_model=AgentInfo)
def info():
    return AgentInfo(
        agent_name=AGENT_NAME,
        os_name="linux",
        capabilities=[
            AgentCapabilityInfo(name="files", supported=True, description="File and folder operations"),
            AgentCapabilityInfo(name="commands", supported=True, description="Shell and Python execution"),
            AgentCapabilityInfo(name="settings", supported=True, description="OS settings"),
            AgentCapabilityInfo(name="voice", supported=True, description="Text to speech"),
        ]
    )


@app.post("/execute")
def execute(request: ExecuteRequest):
    result = registry.execute(request.action_name, request.action_parameters, request.lang)
    return result.model_dump()


@app.post("/execute_batch")
def execute_batch(request: ExecuteBatchRequest):
    results = []
    overall_success = True

    for index, action in enumerate(request.actions, start=1):
        result = registry.execute(
            action.get("action_name"),
            action.get("action_parameters", {}),
            request.lang
        )

        if not result.success:
            overall_success = False

        results.append(
            AgentBatchItemResult(
                index=index,
                action_name=action.get("action_name"),
                result=result
            )
        )

        if result.requires_confirmation:
            break

    return AgentBatchResult(success=overall_success, results=results).model_dump()
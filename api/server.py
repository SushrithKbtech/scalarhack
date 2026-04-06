from __future__ import annotations

from threading import Lock
from typing import Any, Literal

import uvicorn
from fastapi import Body, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from bugfix_env.env import BugFixEnv
from bugfix_env.models import BugFixAction, BugFixObservation, BugFixState, StepResult


class ResetRequestPayload(BaseModel):
    task_id: Literal["easy", "medium", "hard"] = "easy"


class MetadataResponse(BaseModel):
    name: str
    description: str
    version: str
    author: str = ""


app = FastAPI(
    title="bugfix-env",
    version="1.0.0",
    description="OpenEnv environment where AI agents localize and fix bugs in Python code",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

env = BugFixEnv()
env_lock = Lock()


@app.get("/", response_model=MetadataResponse)
def root() -> MetadataResponse:
    return metadata()


@app.post("/reset", response_model=BugFixObservation)
def reset(payload: ResetRequestPayload = Body(default=ResetRequestPayload())) -> BugFixObservation:
    try:
        with env_lock:
            return env.reset(task_id=payload.task_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/step", response_model=StepResult)
def step(action: BugFixAction) -> StepResult:
    try:
        with env_lock:
            return env.step(action)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/state")
def state() -> dict[str, Any]:
    try:
        with env_lock:
            return env.state()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/close")
def close() -> dict[str, str]:
    try:
        with env_lock:
            env.close()
        return {"status": "closed"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/metadata", response_model=MetadataResponse)
def metadata() -> MetadataResponse:
    return MetadataResponse(
        name="bugfix-env",
        description="OpenEnv environment where AI agents localize and fix bugs in Python code",
        version="1.0.0",
        author="",
    )


@app.get("/schema")
def schema() -> dict[str, Any]:
    return {
        "action": BugFixAction.model_json_schema(),
        "observation": BugFixObservation.model_json_schema(),
        "state": BugFixState.model_json_schema(),
    }


@app.post("/mcp")
def mcp(payload: dict[str, Any] | None = Body(default=None)) -> dict[str, Any]:
    request_payload = payload or {}
    return {
        "jsonrpc": "2.0",
        "id": request_payload.get("id"),
        "error": {
            "code": -32601,
            "message": "MCP tools are not implemented for bugfix-env",
        },
    }


def main(host: str = "0.0.0.0", port: int = 7860):
    uvicorn.run("api.server:app", host=host, port=port)


if __name__ == "__main__":
    main()

"""FastAPI + WebSocket OpenEnv server for Hugging Face Spaces."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from . import ENVIRONMENT_ID
from .env import ManimVisualOpenEnv
from .models import ManimVisualAction
from .tracing import HFTraceSink, TrackioLogger


class ResetRequest(BaseModel):
    task_id: str | None = None
    split: str = "train"
    seed: int | None = None
    max_turns: int = 3
    scope: str = "spec_and_code"


def create_app(
    *,
    dataset_path: Path | None = None,
    trace_dir: Path | None = None,
    enable_trackio: bool = False,
) -> FastAPI:
    app = FastAPI(title="Math-To-Manim Visual RL OpenEnv", version="0.1.0")
    default_trace = Path(os.getenv("M2M_HF_TRACE_DIR", str(Path(tempfile.gettempdir()) / "hf_openenv_traces")))
    sink = HFTraceSink(trace_dir or default_trace)
    tracker = TrackioLogger(enabled=enable_trackio)
    env = ManimVisualOpenEnv(dataset_path=dataset_path, trace_sink=sink, trackio_logger=tracker)

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "environment_id": ENVIRONMENT_ID, "tasks": len(env.tasks)}

    @app.get("/schema")
    def schema() -> dict[str, Any]:
        return {
            "action": ManimVisualAction.model_json_schema(),
            "environment_id": ENVIRONMENT_ID,
        }

    @app.get("/tasks")
    def tasks(split: str | None = None) -> dict[str, Any]:
        ids = env.available_task_ids(split=split)
        return {"count": len(ids), "task_ids": ids}

    @app.post("/reset")
    def reset(req: ResetRequest) -> dict[str, Any]:
        try:
            obs = env.reset(
                task_id=req.task_id,
                split=req.split,
                seed=req.seed,
                max_turns=req.max_turns,
                scope=req.scope,
            )
            return obs.model_dump(mode="json")
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/step")
    def step(action: ManimVisualAction) -> dict[str, Any]:
        try:
            res = env.step(action)
            return res.model_dump(mode="json")
        except RuntimeError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/state")
    def state() -> dict[str, Any]:
        st = env.state()
        if st is None:
            return {"active": False}
        return {"active": True, **st.model_dump(mode="json")}

    @app.websocket("/ws")
    async def websocket_loop(ws: WebSocket) -> None:
        await ws.accept()
        try:
            while True:
                msg = await ws.receive_json()
                op = msg.get("op")
                if op == "reset":
                    req = ResetRequest.model_validate(msg.get("params") or {})
                    obs = env.reset(
                        task_id=req.task_id,
                        split=req.split,
                        seed=req.seed,
                        max_turns=req.max_turns,
                        scope=req.scope,
                    )
                    await ws.send_json({"type": "observation", "data": obs.model_dump(mode="json")})
                elif op == "step":
                    res = env.step(msg.get("action") or {})
                    await ws.send_json({"type": "step_result", "data": res.model_dump(mode="json")})
                elif op == "state":
                    st = env.state()
                    await ws.send_json({"type": "state", "data": st.model_dump(mode="json") if st else None})
                else:
                    await ws.send_json({"type": "error", "detail": f"unknown op: {op!r}"})
        except WebSocketDisconnect:
            return

    return app


app = create_app()

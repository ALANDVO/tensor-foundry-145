"""
Tensor Foundry-145 API Server
FastAPI backend for the terminal window manager
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uvicorn
from datetime import datetime

app = FastAPI(
    title="Tensor Foundry-145 API",
    description="Terminal window manager API for agent orchestration",
    version="0.1.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory data store (persists across requests within the same process)
panes_store: Dict[str, dict] = {}
workspaces_store: Dict[str, dict] = {}
sessions_store: Dict[str, dict] = {}


# ── Data models ──────────────────────────────────────────────────────────

class PaneData(BaseModel):
    id: str = Field(..., description="Unique pane identifier")
    title: str = Field(..., description="Pane title/name")
    content: Optional[str] = Field(None, description="Pane content/output")
    x: int = Field(0, ge=0, description="Pane x position")
    y: int = Field(0, ge=0, description="Pane y position")
    width: int = Field(80, ge=1, le=500, description="Pane width in cells")
    height: int = Field(24, ge=1, le=200, description="Pane height in cells")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "pane-1",
                "title": "Terminal Pane",
                "content": "Terminal output",
                "x": 0,
                "y": 0,
                "width": 80,
                "height": 24
            }
        }
    }


class WorkspaceData(BaseModel):
    id: str = Field(..., description="Unique workspace identifier")
    name: str = Field(..., description="Workspace name")
    panes: List[PaneData] = Field(default_factory=list, description="Panes in this workspace")
    active_pane: Optional[str] = Field(None, description="Currently active pane ID")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "workspace-1",
                "name": "Main Workspace",
                "panes": [],
                "active_pane": "pane-1"
            }
        }
    }


class SessionData(BaseModel):
    id: str = Field(..., description="Unique session identifier")
    name: str = Field(..., description="Session name")
    workspaces: List[WorkspaceData] = Field(default_factory=list, description="Workspaces in this session")
    current_workspace: Optional[str] = Field(None, description="Currently active workspace ID")
    created_at: datetime = Field(default_factory=datetime.now, description="Session creation timestamp")
    last_updated: datetime = Field(default_factory=datetime.now, description="Last update timestamp")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "session-1",
                "name": "Development Session",
                "workspaces": [],
                "current_workspace": "workspace-1"
            }
        }
    }

# ── API Routes ───────────────────────────────────────────────────────────

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Tensor Foundry-145 API",
        "version": "0.1.0",
        "description": "Terminal window manager for agent orchestration"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now()}


@app.get("/api/v1/panes")
async def get_panes():
    """Get all panes"""
    pane_list = list(panes_store.values())
    return {"panes": pane_list, "count": len(pane_list)}


@app.get("/api/v1/panes/{pane_id}")
async def get_pane(pane_id: str):
    """Get specific pane by ID"""
    pane = panes_store.get(pane_id)
    if pane is None:
        raise HTTPException(status_code=404, detail=f"Pane {pane_id} not found")
    return {"pane_id": pane_id, "data": pane}


@app.post("/api/v1/panes")
async def create_pane(pane: PaneData):
    """Create new pane"""
    pane_id = pane.id
    if pane_id in panes_store:
        raise HTTPException(status_code=409, detail=f"Pane {pane_id} already exists")
    panes_store[pane_id] = pane.model_dump()
    return {"status": "created", "pane_id": pane_id}


@app.delete("/api/v1/panes/{pane_id}")
async def delete_pane(pane_id: str):
    """Delete pane"""
    panes_store.pop(pane_id, None)
    return {"status": "deleted", "pane_id": pane_id}
@app.patch("/api/v1/panes/{pane_id}")
async def update_pane(pane_id: str, pane: PaneData):
    """Update an existing pane"""
    if pane_id not in panes_store:
        raise HTTPException(status_code=404, detail=f"Pane {pane_id} not found")
    if pane.id != pane_id:
        raise HTTPException(status_code=409, detail=f"Pane ID mismatch: {pane.id} vs {pane_id}")
    panes_store[pane_id] = pane.model_dump()
    return {"status": "updated", "pane_id": pane_id}


@app.get("/api/v1/workspaces")
async def get_workspaces():
    """Get all workspaces"""
    ws_list = list(workspaces_store.values())
    return {"workspaces": ws_list, "count": len(ws_list)}


@app.get("/api/v1/workspaces/{workspace_id}")
async def get_workspace(workspace_id: str):
    """Get specific workspace by ID"""
    ws = workspaces_store.get(workspace_id)
    if ws is None:
        raise HTTPException(status_code=404, detail=f"Workspace {workspace_id} not found")
    return {"workspace_id": workspace_id, "data": ws}


@app.post("/api/v1/workspaces")
async def create_workspace(workspace: WorkspaceData):
    """Create new workspace"""
    ws_id = workspace.id
    if ws_id in workspaces_store:
        raise HTTPException(status_code=409, detail=f"Workspace {ws_id} already exists")
    workspaces_store[ws_id] = workspace.model_dump()
    return {"status": "created", "workspace_id": ws_id}

@app.delete("/api/v1/workspaces/{workspace_id}")
async def delete_workspace(workspace_id: str):
    """Delete workspace by ID"""
    ws = workspaces_store.get(workspace_id)
    if ws is None:
        raise HTTPException(status_code=404, detail=f"Workspace {workspace_id} not found")
    workspaces_store.pop(workspace_id, None)
    return {"status": "deleted", "workspace_id": workspace_id}
@app.patch("/api/v1/workspaces/{workspace_id}")
async def update_workspace(workspace_id: str, workspace: WorkspaceData):
    """Update an existing workspace"""
    if workspace_id not in workspaces_store:
        raise HTTPException(status_code=404, detail=f"Workspace {workspace_id} not found")
    if workspace.id != workspace_id:
        raise HTTPException(status_code=409, detail=f"Workspace ID mismatch: {workspace.id} vs {workspace_id}")
    workspaces_store[workspace_id] = workspace.model_dump()
    return {"status": "updated", "workspace_id": workspace_id}



@app.get("/api/v1/sessions")
async def get_sessions():
    """Get all sessions"""
    sess_list = list(sessions_store.values())
    return {"sessions": sess_list, "count": len(sess_list)}


@app.post("/api/v1/sessions")
async def create_session(session: SessionData):
    """Create new session"""
    sess_id = session.id
    if sess_id in sessions_store:
        raise HTTPException(status_code=409, detail=f"Session {sess_id} already exists")
    sessions_store[sess_id] = session.model_dump()
    return {"status": "created", "session_id": sess_id}
@app.patch("/api/v1/sessions/{session_id}")
async def update_session(session_id: str, session: SessionData):
    """Update an existing session"""
    if session_id not in sessions_store:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    if session.id != session_id:
        raise HTTPException(status_code=409, detail=f"Session ID mismatch: {session.id} vs {session_id}")
    sessions_store[session_id] = session.model_dump()
    return {"status": "updated", "session_id": session_id}

# ── Runtime ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

import json
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from api.schemas.sessions import SessionResponse, SessionDeleteResponse
from memory.session import get_messages, clear, _store
from core.auth import verify_api_key

router = APIRouter(dependencies=[Depends(verify_api_key)])


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    if session_id not in _store:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")
    messages = get_messages(session_id)
    return SessionResponse(session_id=session_id, messages=messages, message_count=len(messages))


@router.delete("/sessions/{session_id}", response_model=SessionDeleteResponse)
async def delete_session(session_id: str):
    if session_id not in _store:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")
    clear(session_id)
    return SessionDeleteResponse(session_id=session_id, cleared=True)


@router.get("/sessions/{session_id}/export")
async def export_session(
    session_id: str,
    format: str = Query(default="markdown"),
):
    if session_id not in _store:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")

    if format not in ("markdown", "json"):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid format '{format}'. Accepted values: 'markdown', 'json'.",
        )

    messages = get_messages(session_id)

    if format == "markdown":
        lines = [f"# Conversación {session_id}", ""]
        for msg in messages:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            lines.append(f"**{role}**: {content}")
            lines.append("")
        content = "\n".join(lines)
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": f"attachment; filename={session_id}.md"},
        )

    # format == "json"
    payload = json.dumps(
        {"session_id": session_id, "messages": messages, "total": len(messages)},
        indent=2,
    )
    return Response(
        content=payload,
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={session_id}.json"},
    )

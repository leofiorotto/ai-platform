from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from api.schemas.chat import ChatRequest, ChatResponse
from llm.registry import get_provider
from core.config import settings
from core.auth import verify_api_key
import memory.session as session_store
import agents.loop as agent_loop
import rag.pipeline as rag_pipeline

router = APIRouter(dependencies=[Depends(verify_api_key)])


@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        provider = get_provider(request.provider)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    sid = session_store.get_or_create(request.session_id)
    session_store.append_message(sid, "user", request.prompt)
    messages = session_store.get_messages(sid)
    target_model = request.model or settings.default_model

    if request.system_prompt:
        messages = [{"role": "system", "content": request.system_prompt}] + messages

    if request.rag_enabled:
        try:
            context = await rag_pipeline.build_context(request.prompt)
            if context:
                messages = [{"role": "system", "content": context}] + messages
        except Exception:
            pass  # RAG failure is non-fatal; continue without context

    if request.stream:
        return StreamingResponse(
            _stream_and_save(sid, messages, target_model, provider),
            media_type="text/event-stream",
        )

    try:
        if request.tools_enabled:
            reply = await agent_loop.run(provider, messages, target_model)
        else:
            reply = await provider.generate(messages, target_model)
    except Exception as e:
        session_store.clear(sid)
        raise HTTPException(status_code=502, detail=f"LLM provider error: {str(e)}")

    session_store.append_message(sid, "assistant", reply)
    return ChatResponse(response=reply, model=target_model, session_id=sid)


async def _stream_and_save(sid: str, messages: list[dict], model: str, provider):
    yield f"event: session_id\ndata: {sid}\n\n"
    chunks: list[str] = []
    try:
        async for chunk in provider.stream(messages, model):
            chunks.append(chunk)
            yield f"data: {chunk}\n\n"
        session_store.append_message(sid, "assistant", "".join(chunks))
        yield "event: done\ndata: [DONE]\n\n"
    except Exception as e:
        yield f"event: error\ndata: {str(e)}\n\n"

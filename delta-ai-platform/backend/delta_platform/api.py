"""Versioned API and optional static PWA host for local Delta AI."""
from contextlib import asynccontextmanager
from pathlib import Path
import json
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.staticfiles import StaticFiles
from . import __version__
from .settings import settings
from .store import KnowledgeStore
from .intent_model import CommandIntentModel
from .command_approvals import CommandProposalRegistry
from .terminal import router as terminal_router
from .terminal_sessions import router as terminal_sessions_router, terminal_sessions, _require_http_token

knowledge_store = KnowledgeStore(settings.database_path)
command_intent_model = CommandIntentModel.from_file()
command_proposals = CommandProposalRegistry()
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SEED_FILE = Path(__file__).resolve().parent.parent / "knowledge" / "seed.json"

def seed_knowledge():
    if knowledge_store.count_documents() or not SEED_FILE.exists():
        return
    records = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    for record in records:
        knowledge_store.add_document(record["title"], record["content"],
            record.get("source", "Delta AI starter knowledge"), document_id=record["id"])

@asynccontextmanager
async def lifespan(_: FastAPI):
    knowledge_store.initialize()
    seed_knowledge()
    yield
    terminal_sessions.close_all()

app = FastAPI(title="Delta AI Local API", version=__version__,
    description="Local-first cybersecurity knowledge and application services.",
    lifespan=lifespan)
app.include_router(terminal_router)
app.include_router(terminal_sessions_router)

class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=500)
    limit: int = Field(default=6, ge=1, le=20)

class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)

class IntentRequest(BaseModel):
    text: str = Field(min_length=2, max_length=500)

class CommandApprovalRequest(BaseModel):
    proposal_id: str = Field(min_length=20, max_length=128)
    session_id: str = Field(min_length=32, max_length=64)

class CommandProposalActionRequest(BaseModel):
    proposal_id: str = Field(min_length=20, max_length=128)

@app.get("/api/v1/health")
def health():
    return {"status": "ok", "application": "Delta AI", "version": __version__,
        "mode": "local-first", "storage": "sqlite",
        "knowledge_search": knowledge_store.search_engine,
        "knowledge_documents": knowledge_store.count_documents(),
        "language_engine": "not-configured",
        "command_model": "multinomial-naive-bayes-v0.1"}


@app.get("/api/v1/agent/model")
def command_model_info():
    return command_intent_model.model_info()

@app.post("/api/v1/agent/interpret")
def interpret_command(request: IntentRequest):
    """Classify a natural-language request and propose a fixed command only.

    This endpoint only classifies text. The chat route creates a one-time
    proposal, and the approval endpoint writes a fixed catalogue command to
    an attached PTY only after explicit user approval.
    """
    return command_intent_model.classify(request.text)

@app.post("/api/v1/knowledge/search")
def search_knowledge(request: SearchRequest):
    results = knowledge_store.search(request.query, request.limit)
    return {"query": request.query, "mode": "local-retrieval",
        "result_count": len(results), "results": results,
        "notice": "Retrieved from local knowledge; no generative model is connected."}

@app.post("/api/v1/chat")
def local_chat(request: ChatRequest):
    """Route known system requests to approval; keep other chat on local RAG."""
    classification = command_intent_model.classify(request.message[:500])
    if classification.get("recognized"):
        proposal = command_proposals.create(classification)
        return {
            "reply": "فهمت أنك تريد تنفيذ مهمة على النظام. راجع الأمر المقترح، ولن يُنفذ إلا بعد موافقتك الصريحة.",
            "mode": "command-proposal",
            "model": classification.get("model"),
            "sources": [],
            "command_proposal": proposal,
        }

    results = knowledge_store.search(request.message, limit=5)
    if results:
        reply = (f"وجدت {len(results)} مادة ذات صلة في قاعدة المعرفة المحلية. "
                 "هذه نتائج استرجاع وليست إجابة مولّدة بواسطة نموذج لغوي:")
    else:
        reply = ("لم أجد معلومات مطابقة في قاعدة المعرفة المحلية بعد. "
                 "جرّب كلمات أكثر تحديداً.")
    return {"reply": reply, "mode": "local-retrieval", "model": None,
        "sources": results,
        "notice": "Retrieved from the local knowledge base; no generative model is connected."}


@app.post("/api/v1/agent/approve")
def approve_command(payload: CommandApprovalRequest, _: None = Depends(_require_http_token)):
    """Write one fixed model command to the authenticated, attached PTY after approval."""
    try:
        session = terminal_sessions.get(payload.session_id)
    except (KeyError, RuntimeError) as exc:
        raise HTTPException(status_code=404, detail="Terminal session is unavailable.") from exc

    with session.lock:
        if not session.attached:
            raise HTTPException(status_code=409, detail="Connect the terminal before approving this command.")
        proposal = command_proposals.consume(payload.proposal_id)
        if proposal is None:
            raise HTTPException(status_code=410, detail="This command proposal expired or was already used.")
        allowed_commands = {item["command"] for item in command_intent_model.intents.values()}
        if proposal["command"] not in allowed_commands:
            raise HTTPException(status_code=403, detail="The proposed command is not in the trained command catalogue.")
        try:
            terminal_sessions.write(session, proposal["command"] + "\n")
        except (ValueError, RuntimeError) as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    return {
        "accepted": True,
        "status": "sent-to-terminal",
        "proposal_id": payload.proposal_id,
        "session_id": payload.session_id,
        "command": proposal["command"],
        "intent": proposal["intent"],
    }


@app.post("/api/v1/agent/reject")
def reject_command(payload: CommandProposalActionRequest, _: None = Depends(_require_http_token)):
    """Discard a pending command proposal without executing it."""
    return {"rejected": command_proposals.discard(payload.proposal_id)}

FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"
if FRONTEND_DIST.is_dir() and (FRONTEND_DIST / "index.html").is_file():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")

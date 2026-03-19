from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import logging

# 💡 Load sensitive keys FIRST
load_dotenv()

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AI-SOC-BACKEND")

from typing import List, Optional, Any
import time
import json
import asyncio
from fastapi.responses import StreamingResponse

# Internal Imports
from .orchestrator import orchestrator
from .core.config import settings

app = FastAPI(title="AI SOC DEBUG V5", version=settings.VERSION)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from .services.adaptive import adaptive_service
from .services.metrics import metrics_service
from .services.llm_service import llm_service

class ThreatInquiry(BaseModel):
    content: str
    mode: str = "analyst"
    session_id: str = "default_user"

class FeedbackEntry(BaseModel):
    text: str
    predicted: str
    correct: str
    confidence: float

class AdminAction(BaseModel):
    id: int

@app.get("/api/health")
async def health_check():
    return {"status": "operational", "timestamp": time.time()}

@app.post("/api/analyze")
async def analyze_threat(inquiry: ThreatInquiry):
    """
    Analyzes a threat artifact with real-time streaming explanation.
    """
    try:
        def event_generator():
            # Use the orchestrator's streaming engine
            for signal in orchestrator.handle_query_stream(inquiry.content, inquiry.mode, inquiry.session_id):
                if signal["type"] == "metadata":
                    yield f"data: {json.dumps({'metadata': signal['metadata'], 'confidence': signal['confidence']})}\n\n"
                elif signal["type"] == "chunk":
                    yield f"data: {json.dumps({'chunk': signal['chunk']})}\n\n"
                elif signal["type"] == "full":
                    data = signal["data"]
                    yield f"data: {json.dumps({'metadata': data['metadata'], 'confidence': data['confidence']})}\n\n"
                    yield f"data: {json.dumps({'chunk': data['response']})}\n\n"
                    break

            yield "data: [DONE]\n\n"

        return StreamingResponse(event_generator(), media_type="text/event-stream")
        
    except Exception as e:
        logger.error(f"Analysis Failure: {e}")
        raise HTTPException(status_code=500, detail="Internal analysis failure.")

@app.post("/api/feedback")
async def store_feedback(fb: FeedbackEntry):
    adaptive_service.add_feedback(
        text=fb.text,
        predicted=fb.predicted,
        correct=fb.correct,
        confidence=fb.confidence
    )
    return {"status": "feedback_received", "adaptive_mode": "Level 2"}

@app.get("/api/adaptive/samples")
async def get_feedback_samples():
    return adaptive_service.get_training_samples()

@app.get("/api/metrics")
async def get_system_metrics():
    return metrics_service.get_summary()

@app.get("/api/metrics/confusion")
async def get_confusion_matrix():
    return metrics_service.get_confusion_matrix()

@app.get("/api/metrics/confidence")
async def get_confidence_stats():
    return metrics_service.get_confidence_stats()

@app.get("/api/metrics/insights")
async def get_metrics_insights():
    """
    LLM-powered dashboard summary:
    Explains the current performance trends.
    """
    summary = metrics_service.get_summary()
    cm = metrics_service.get_confusion_matrix()
    
    prompt = f"""
[DATA CONTEXT]
Summary metrics: {json.dumps(summary)}
Confusion Matrix: {json.dumps(cm)}

[REASONING TASK]
Review these SOC metrics.
- Identify the most frequent threat category.
- Explain the overall model confidence trend.
- Identify any potential biases based on the distribution.
- Provide 3 actionable tuning suggestions for the ML model.

Format output as a concise, expert SOC report.
    """
    insights = llm_service.generate(prompt, system_message="You are an AI Optimization & SOC Performance Specialist.")
    return {"insights": insights}

# Admin Feedback Review
@app.get("/api/admin/feedback")
async def get_all_feedback():
    return adaptive_service.get_feedback_for_admin()

@app.post("/api/admin/approve")
async def approve_feedback(action: AdminAction):
    success = adaptive_service.approve_feedback(action.id)
    return {"status": "success" if success else "not_found"}

@app.post("/api/admin/reject")
async def reject_feedback(action: AdminAction):
    success = adaptive_service.reject_feedback(action.id)
    return {"status": "success" if success else "not_found"}

@app.get("/api/debug/code")
async def debug_code():
    with open(__file__, "r") as f:
        return {"code": f.read()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

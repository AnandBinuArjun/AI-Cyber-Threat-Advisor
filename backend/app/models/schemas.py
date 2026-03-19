from pydantic import BaseModel
from typing import List, Optional

class ThreatInquiry(BaseModel):
    content: str
    mode: str = "analyst"  # analyst, tutor, simulator, quiz, qna
    metadata: Optional[dict] = None

class Indicator(BaseModel):
    term: str
    score: float
    description: str

class CodeVulnerability(BaseModel):
    title: str
    description: str
    vulnerable_code: str
    secure_code: str
    risk_level: str

class QuizItem(BaseModel):
    question: str
    options: List[str]
    correct_idx: int
    explanation: str

class AnalysisResult(BaseModel):
    # Existing fields
    threat_type: str
    confidence: float
    risk_level: str
    indicators: List[Indicator]
    explanation: str
    remediation_steps: List[str]
    mitre_attack_id: Optional[str] = None
    mitre_attack_phase: Optional[str] = None
    # Platform additions
    code_vulns: Optional[List[CodeVulnerability]] = None
    quiz: Optional[List[QuizItem]] = None
    simulation_steps: Optional[List[str]] = None

class PredictionResponse(BaseModel):
    status: str
    result: AnalysisResult

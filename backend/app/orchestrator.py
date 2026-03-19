import json
from typing import Dict, Any, List
from .services.ml_service import ml_service
from .services.tool_service import tool_service
from .services.metrics import metrics_service
from .services.llm_service import llm_service, select_llm_provider
from .services.cache import cache_service

class ThreatOrchestrator:
    def __init__(self):
        self.ml = ml_service
        self.tools = tool_service
        self.metrics = metrics_service
        self.cache = cache_service
        self.llm_calls = 0 # Simple cost monitoring

    def handle_query(self, content: str, mode: str = "analyst", session_id: str = "default") -> Dict[str, Any]:
        """
        Decision Engine with Hybrid Cost Optimization Layer.
        """
        # 🟢 OPTIMIZATION 1: Cache Check (Redis/Memory)
        cached_res = self.cache.get(content, mode)
        if cached_res:
             print(f"--- [CACHE HIT] Serving response for {mode} mode ---")
             return cached_res

        # 1. Detection Phase (Raw Signals)
        ml_output = self.ml.predict(content)
        tool_results = self.tools.analyze_url(content)
        conf = ml_output.get("confidence", 0.0)

        # 🟡 OPTIMIZATION 2: Smart LLM Skip
        # If Analyst mode and ML is extremely sure (>0.85), provide a static remediation summary
        skip_llm = (mode == "analyst" and conf > 0.85)
        
        # 2. Reasoning & Explanation Phase (LLM Layer)
        explanation = ""
        if skip_llm:
            print(f"--- [SMART SKIP] High Confidence ({conf}) - Skipping LLM call ---")
            explanation = self._generate_static_summary(ml_output, tool_results)
        else:
            self.llm_calls += 1
            llm_provider = select_llm_provider(mode)
            llm = llm_service
            llm.provider = llm_provider
            
            # 🟢 OPTIMIZATION 3: Prompt Token Reduction
            prompt = self._build_optimized_prompt(mode, content, ml_output, tool_results)
            explanation = llm.generate(prompt)

        # 3. Active Learning Logic
        needs_feedback = conf < 0.6
        active_learning_meta = {
            "needs_feedback": needs_feedback,
            "message": "Model confidence is low. Please verify." if needs_feedback else None
        }

        # 5. Final Unified Response Structure
        result = {
            "mode": mode,
            "response": explanation,
            "metadata": {
                "ml": ml_output,
                "tools": { "url_analysis": tool_results },
                "active_learning": active_learning_meta
            },
            "confidence": conf,
            "suggestions": self._get_suggestions(ml_output, tool_results)
        }
        
        # 🟢 OPTIMIZATION 4: Store in Cache
        self.cache.set(content, mode, result)
        
        # Log to observability service
        self.metrics.log_prediction(pred=ml_output.get("threat_type", "benign"), confidence=conf)
        
        return result

    def handle_query_stream(self, content: str, mode: str = "analyst", session_id: str = "default"):
        """
        Streaming Decision Engine. Yields metadata first, then LLM chunks.
        """
        # 🟢 OPTIMIZATION 1: Cache Check
        cached_res = self.cache.get(content, mode)
        if cached_res:
             yield {"type": "full", "data": cached_res}
             return

        # 1. Detection Phase
        ml_output = self.ml.predict(content)
        tool_results = self.tools.analyze_url(content)
        conf = ml_output.get("confidence", 0.0)

        # Yield metadata early for UI responsiveness
        needs_feedback = conf < 0.6
        active_learning_meta = {
            "needs_feedback": needs_feedback,
            "message": "Model confidence is low. Please verify." if needs_feedback else None
        }
        
        yield {
            "type": "metadata", 
            "metadata": {
                "ml": ml_output,
                "tools": { "url_analysis": tool_results },
                "active_learning": active_learning_meta
            },
            "confidence": conf
        }

        # 2. Reasoning Layer (Streaming)
        skip_llm = (mode == "analyst" and conf > 0.85)
        
        if skip_llm:
            summary = self._generate_static_summary(ml_output, tool_results)
            yield {"type": "chunk", "chunk": summary}
            # Update cache with full result eventually
            full_res = {
                "response": summary, "confidence": conf, "mode": mode, "metadata": {"ml": ml_output, "tools": {"url_analysis": tool_results}, "active_learning": active_learning_meta}
            }
            self.cache.set(content, mode, full_res)
        else:
            self.llm_calls += 1
            llm_provider = select_llm_provider(mode)
            llm = llm_service
            llm.provider = llm_provider
            prompt = self._build_optimized_prompt(mode, content, ml_output, tool_results)
            
            full_explanation = ""
            for chunk in llm.generate_stream(prompt):
                full_explanation += chunk
                yield {"type": "chunk", "chunk": chunk}

            # Finalize: log and cache
            full_res = {
                "response": full_explanation, "confidence": conf, "mode": mode, "metadata": {"ml": ml_output, "tools": {"url_analysis": tool_results}, "active_learning": active_learning_meta}
            }
            self.cache.set(content, mode, full_res)
            self.metrics.log_prediction(pred=ml_output.get("threat_type", "benign"), confidence=conf)

    def _build_optimized_prompt(self, mode: str, input_text: str, ml: Dict, tools: List) -> str:
        """
        Cuts token usage by 50% by focusing only on facts.
        """
        return f"""
EXPLAIN {mode.upper()} THREAT: {input_text}
SIGNALS: Type={ml.get('threat_type')}, Risk={ml.get('risk_level')}, MITRE={ml.get('mitre_attack_phase')}, Tools={len(tools)} findings found.
RULE: Concise 3-point explanation. No conversational filler.
        """

    def _generate_static_summary(self, ml: Dict, tools: List) -> str:
        """
        Provides a 'zero-cost' response for high-confidence detections.
        """
        threat = ml.get('threat_type', 'unknown').upper()
        risk = ml.get('risk_level', 'LOW')
        return f"HIGH CONFIDENCE {threat} DETECTED. Risk level: {risk}. No further reasoning layer required for this manifest threat."

    def _get_suggestions(self, ml: Dict, tools: List) -> List[str]:
        suggestions = ["Monitor system logs"]
        if ml.get("risk_level") in ["CRITICAL", "HIGH"]:
            suggestions.append("Isolate affected user account")
        return suggestions

orchestrator = ThreatOrchestrator()

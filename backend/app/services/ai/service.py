from __future__ import annotations
from typing import Any, Dict, List
from datetime import datetime
import httpx
from app.core.config import settings
from app.services.matching.engine import compute_match


class AIService:
    """AI abstraction with safe fallback. Never invents match scores."""

    def __init__(self):
        self.provider = (settings.AI_PROVIDER or "fallback").lower()

    def _fallback_chat(self, message: str, context: Dict[str, Any] | None = None) -> str:
        msg = message.lower()
        ctx = context or {}
        role = ctx.get("role", "user")
        if "recommend" in msg or "opportunit" in msg:
            if role == "volunteer":
                return (
                    "Based on your profile, I recommend focusing on opportunities that match your top skills and availability. "
                    "Open the Opportunities page and sort by compatibility score to see your best fits. "
                    "If you'd like, tell me your preferred cause and time commitment and I can narrow it down."
                )
            return (
                "You can improve volunteer matches by clearly listing required skills, schedule, and location. "
                "Use the AI candidate ranking on each opportunity to review the best-fit applicants first."
            )
        if "profile" in msg or "improve" in msg:
            return (
                "To strengthen your profile, add 5-8 concrete skills, set your weekly availability, and write a short bio "
                "about causes you care about. This helps the matching engine compute more accurate recommendations."
            )
        if "description" in msg or "write" in msg:
            return (
                "Suggested structure: start with the impact of the role, list responsibilities, specify required skills, "
                "time commitment, and location. Keep it clear and welcoming to encourage applications."
            )
        if "application" in msg or "draft" in msg:
            return (
                "Hello, I'm excited to apply for this opportunity. My skills and interests align well with the role, "
                "and I'm available during the stated schedule. I would love to contribute and support your mission."
            )
        return (
            "I'm VolunteerMate AI. I can help you find suitable opportunities, improve your profile, "
            "explain match scores, and draft messages. What would you like to do next?"
        )

    def chat(self, message: str, context: Dict[str, Any] | None = None) -> Dict[str, str]:
        # External providers can be wired here; fallback is always safe.
        if self.provider == "openai" and settings.OPENAI_API_KEY:
            try:
                # Minimal safe call; if it fails we fallback.
                headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}", "Content-Type": "application/json"}
                payload = {
                    "model": settings.OPENAI_MODEL,
                    "messages": [
                        {"role": "system", "content": "You are VolunteerMate AI, a helpful assistant for a volunteer matching platform. Be concise, practical, and safe. Do not invent private data."},
                        {"role": "user", "content": f"Context: {context or {}}\n\nUser: {message}"},
                    ],
                    "temperature": 0.4,
                }
                with httpx.Client(timeout=15) as client:
                    r = client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
                    r.raise_for_status()
                    data = r.json()
                reply = data["choices"][0]["message"]["content"].strip()
                return {"reply": reply, "provider": "openai"}
            except Exception:
                pass
        if self.provider == "gemini" and settings.GEMINI_API_KEY:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
                payload = {
                    "contents": [{"parts": [{"text": f"You are VolunteerMate AI. Context: {context or {}}. User: {message}"}]}]
                }
                with httpx.Client(timeout=15) as client:
                    r = client.post(url, json=payload)
                    r.raise_for_status()
                    data = r.json()
                reply = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                return {"reply": reply, "provider": "gemini"}
            except Exception:
                pass
        return {"reply": self._fallback_chat(message, context), "provider": "fallback"}

    def explain_match(self, volunteer: Dict[str, Any], opportunity: Dict[str, Any], match: Dict[str, Any]) -> str:
        # Use deterministic explanation as the source of truth.
        base = match.get("explanation", "")
        score = match.get("score", 0)
        top = []
        breakdown = match.get("breakdown", {})
        for k in ["skills", "interests", "availability", "location", "experience"]:
            top.append((k, breakdown.get(k, 0)))
        top.sort(key=lambda x: x[1], reverse=True)
        strengths = ", ".join([k for k, v in top[:2] if v >= 60])
        prefix = f"Compatibility score: {score}%. "
        if strengths:
            prefix += f"Strongest areas: {strengths}. "
        # Optional AI rephrase when configured; but keep facts.
        if self.provider in ("openai", "gemini") and ((self.provider == "openai" and settings.OPENAI_API_KEY) or (self.provider == "gemini" and settings.GEMINI_API_KEY)):
            prompt = (
                "Rewrite this volunteer-opportunity match explanation in a friendly, clear way. "
                "Do NOT add or change any scores or facts. Keep it under 80 words.\n\n"
                f"Score: {score}. Facts: {base}"
            )
            res = self.chat(prompt, {"role": "system"})
            if res.get("provider") != "fallback":
                # ensure score remains present
                text = res["reply"]
                if str(int(score)) not in text and str(score) not in text:
                    text = f"{score}% match. {text}"
                return text
        return prefix + base

    def generate_opportunity_description(self, brief: Dict[str, Any]) -> str:
        title = brief.get("title", "Volunteer Opportunity")
        cause = brief.get("cause_category", "Community")
        skills = ", ".join(brief.get("required_skills", [])) or "relevant skills"
        location = brief.get("location") or brief.get("city") or "the community"
        responsibilities = brief.get("responsibilities") or "Support the team with planned activities and assist beneficiaries."
        return (
            f"{title} ({cause})\n\n"
            f"Join us to make a meaningful impact in {location}. In this role, you will help advance our {cause.lower()} initiatives "
            f"by contributing your time and talents.\n\n"
            f"Responsibilities:\n- {responsibilities}\n\n"
            f"Helpful skills: {skills}.\n\n"
            f"This is a great opportunity to support the community, collaborate with a mission-driven team, and create real impact."
        )

    def rank_and_explain(self, volunteer: Dict[str, Any], opportunity: Dict[str, Any]) -> Dict[str, Any]:
        match = compute_match(volunteer, opportunity)
        match["explanation"] = self.explain_match(volunteer, opportunity, match)
        return match


ai_service = AIService()

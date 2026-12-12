import logging
from typing import Optional

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from ports.llm_port import LLMPort, PulseContext
from domain.models import EditEvent, VandalismVerdict, HeuristicResult, VerdictType

logger = logging.getLogger(__name__)

VANDALISM_PROMPT = """You are a Wikipedia vandalism detector. Analyze the edit and heuristic flags to determine if this is vandalism.

Edit details:
- Title: {title}
- Wiki: {wiki}
- User: {user} (bot: {is_bot})
- Comment: {comment}
- Type: {type}
- Length change: {length_delta}

Heuristic analysis:
- Flags: {heuristic_flags}
- Confidence: {heuristic_confidence}

Respond with JSON only:
{{
  "verdict": "clean" | "suspicious" | "vandalism",
  "confidence": 0.0-1.0,
  "reason": "one sentence explanation"
}}"""

PULSE_PROMPT = """You are a Wikipedia trend analyst. Summarize what's trending on Wikipedia right now in 2-3 plain English sentences.

Context:
- Time window: {window_minutes} minutes
- Total edits: {total_edits}
- Top edited pages:
{top_pages}

Recent edit samples:
{recent_edits}

Write a concise 2-3 sentence summary for a general audience. Focus on topics, not individual edits."""


class OpenAILLMAdapter(LLMPort):
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o-mini",
        timeout: float = 10.0,
        max_retries: int = 2,
    ):
        self.client = AsyncOpenAI(
            api_key=api_key,
            timeout=timeout,
            max_retries=max_retries,
        )
        self.model = model

    @retry(
        wait=wait_exponential(multiplier=1, min=1, max=4),
        stop=stop_after_attempt(3),
    )
    async def summarize(self, context: PulseContext) -> str:
        if not self.client.api_key:
            return "AI summary unavailable (no API key configured)."

        top_pages_str = "\n".join(
            f"  - {title} ({wiki}): {count} edits"
            for title, wiki, count in context.top_pages[:10]
        )

        recent_edits_str = "\n".join(
            f"  - {edit.get('title', 'Unknown')} ({edit.get('wiki', 'Unknown')}): {edit.get('comment', 'No comment')[:100]}"
            for edit in context.recent_edits[:5]
        )

        prompt = PULSE_PROMPT.format(
            window_minutes=context.window_minutes,
            total_edits=context.total_edits,
            top_pages=top_pages_str,
            recent_edits=recent_edits_str,
        )

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=150,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"LLM summarize error: {e}")
            return "Unable to generate summary at this time."

    @retry(
        wait=wait_exponential(multiplier=1, min=1, max=4),
        stop=stop_after_attempt(3),
    )
    async def flag_vandalism(
        self, edit: EditEvent, heuristics: HeuristicResult
    ) -> VandalismVerdict:
        if not self.client.api_key:
            return VandalismVerdict(
                verdict=VerdictType.CLEAN,
                confidence=0.0,
                reason="LLM not configured",
                heuristic_flags=heuristics.flags,
            )

        length_delta = edit.length.delta if edit.length else None

        prompt = VANDALISM_PROMPT.format(
            title=edit.title,
            wiki=edit.wiki.value,
            user=edit.user.name,
            is_bot=edit.user.is_bot,
            comment=edit.comment or "(no comment)",
            type=edit.type.value,
            length_delta=length_delta if length_delta is not None else "N/A",
            heuristic_flags=", ".join(heuristics.flags) if heuristics.flags else "none",
            heuristic_confidence=heuristics.confidence,
        )

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=100,
                response_format={"type": "json_object"},
            )
            import json
            result = json.loads(response.choices[0].message.content)

            verdict_map = {
                "clean": VerdictType.CLEAN,
                "suspicious": VerdictType.SUSPICIOUS,
                "vandalism": VerdictType.VANDALISM,
            }

            return VandalismVerdict(
                verdict=verdict_map.get(result.get("verdict", "clean"), VerdictType.CLEAN),
                confidence=float(result.get("confidence", 0.0)),
                reason=result.get("reason", "LLM analysis"),
                heuristic_flags=heuristics.flags,
                llm_reason=result.get("reason"),
                revision_id=edit.revision.new if edit.revision else None,
            )
        except Exception as e:
            logger.error(f"LLM vandalism error: {e}")
            return VandalismVerdict(
                verdict=VerdictType.CLEAN,
                confidence=0.0,
                reason="LLM error",
                heuristic_flags=heuristics.flags,
            )
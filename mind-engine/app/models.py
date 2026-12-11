# ============================================================================
# Shared generation/prompt envelopes
# ----------------------------------------------------------------------------
# The stateless batch narrator is gone (#224) — what remains here are the
# envelopes the Mind's scene narration and prompt-inspection endpoints
# still return.
# ============================================================================
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict



class PromptResponse(BaseModel):
    system: str
    user: str


class GenerationResponse(BaseModel):
    # ADR 0003: `text` is the reader-facing rendering; `inner_text` the
    # inner-language (English) original it was translated from — equal to
    # `text` when no translation was needed. `language` names `text`.
    text: Optional[str]
    inner_text: Optional[str] = None
    language: Optional[str] = None
    ia_provider: Optional[str]
    temperature: float
    frequency_penalty: float
    presence_penalty: float
    top_p: float



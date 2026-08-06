"""
Utilities for cleaning model output and formatting conversation history
to prevent context bleed, meta-commentary leakage, and turn confusion.
"""
import re
from typing import Generator, Iterable

CHAT_HISTORY_MAXLEN = 10

# Leading preamble phrases the model sometimes emits before the real answer.
_META_PREAMBLE_RE = re.compile(
    r"^(?:"
    r"(?:To address (?:the )?user(?:'s)? (?:query|question) (?:about|regarding)[^.\n]{0,200}[.:]\s*)|"
    r"(?:Let me (?:explain|address|answer|clarify|walk you through)[^.\n]{0,200}[.:]\s*)|"
    r"(?:Sure[,!]?\s*)|"
    r"(?:Certainly[,!]?\s*)|"
    r"(?:Of course[,!]?\s*)|"
    r"(?:Here(?:'s| is) (?:the )?(?:corrected|revised|updated|final|polished) (?:answer|response)[.:]?\s*)|"
    r"(?:Based on (?:the )?(?:provided )?context[^.\n]{0,120}[.:]\s*)|"
    r"(?:Looking at (?:the )?(?:user(?:'s)? )?(?:query|question)[^.\n]{0,120}[.:]\s*)|"
    r"(?:The user (?:is )?ask(?:ing|ed) about[^.\n]{0,200}[.:]\s*)|"
    r"(?:In response to (?:the )?(?:user(?:'s)? )?(?:query|question)[^.\n]{0,120}[.:]\s*)|"
    r"(?:As (?:a )?(?:rigorous )?(?:Computer Science )?Professor[^.\n]{0,120}[.:]\s*)|"
    r"(?:I'll (?:now )?(?:explain|address|answer)[^.\n]{0,120}[.:]\s*)|"
    r"(?:First[, ]+let me[^.\n]{0,120}[.:]\s*)"
    r")+",
    re.IGNORECASE | re.DOTALL,
)

# Whole lines that are purely meta / validator commentary.
_META_LINE_RE = re.compile(
    r"^(?:"
    r"(?:Note|Correction|Important|Disclaimer|Reminder|Validator note|Meta)[:\s].*|"
    r"(?:I (?:have )?(?:corrected|revised|updated|fixed|verified|checked) (?:the )?(?:draft|answer|response)[^.]*\.?\s*)|"
    r"(?:The (?:initial )?draft (?:answer )?(?:was|is|has been) (?:incorrect|corrected|revised)[^.]*\.?\s*)|"
    r"(?:This (?:answer|response) (?:has been|is) (?:grounded|based) (?:in|on)[^.]*\.?\s*)|"
    r"(?:Output(?:ting)? ONLY the final[^.]*\.?\s*)"
    r")$",
    re.IGNORECASE | re.MULTILINE,
)

# Reasoning / chain-of-thought blocks occasionally leaked by models.
_REASONING_BLOCK_RE = re.compile(
    r"(?:"
    r"<think>[\s\S]*?</think>|"
    r"<thought>[\s\S]*?</thought>|"
    r"<thinking>[\s\S]*?</thinking>|"
    r"<reasoning>[\s\S]*?</reasoning>"
    r")",
    re.IGNORECASE,
)


def clean_response(text: str) -> str:
    """Strip meta-commentary, reasoning blocks, and validator preambles from model output."""
    if not text:
        return text

    cleaned = text.strip()
    cleaned = _REASONING_BLOCK_RE.sub("", cleaned)

    # If the response contains explicit final answer demarcation, extract only the final answer
    final_answer_match = re.search(
        r"(?:^|\n)(?:The final answer is|Final Answer|Polished Answer)[:\s]*\n*",
        cleaned,
        re.IGNORECASE
    )
    if final_answer_match:
        cleaned = cleaned[final_answer_match.end():].strip()

    # Strip leading validator step headers (e.g. ## Step 1: Understand the Problem...)
    cleaned = re.sub(
        r"^(?:##?\s*Step\s*\d+[\s\S]*?(?=\n\n|\Z))+",
        "",
        cleaned,
        flags=re.IGNORECASE
    ).strip()

    # Iteratively peel leading meta preambles (models may stack several).
    for _ in range(5):
        next_cleaned = _META_PREAMBLE_RE.sub("", cleaned, count=1).lstrip()
        if next_cleaned == cleaned:
            break
        cleaned = next_cleaned

    cleaned = _META_LINE_RE.sub("", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def sanitize_history_content(content: str, role: str) -> str:
    """Clean stored assistant turns so polluted output does not bleed into future prompts."""
    if role != "assistant" or not content:
        return content
    return clean_response(content)


def format_conversation_history(history: Iterable[dict], current_query: str) -> str:
    """
    Format prior turns with explicit boundaries so the model treats only
    `current_query` as the active question to answer.
    """
    history_list = list(history)
    if not history_list:
        return (
            "--- Current Active Question (answer ONLY this; no prior turns) ---\n"
            f"User: {current_query}"
        )

    sections: list[str] = [
        "[Prior Conversation — background only; do NOT re-answer these topics unless the current question explicitly asks about them]"
    ]

    turn = 1
    idx = 0
    while idx < len(history_list):
        item = history_list[idx]
        if item.get("role") != "user":
            idx += 1
            continue

        user_content = item.get("content", "")
        assistant_content = ""
        if idx + 1 < len(history_list) and history_list[idx + 1].get("role") == "assistant":
            assistant_content = sanitize_history_content(
                history_list[idx + 1].get("content", ""),
                "assistant",
            )
            idx += 2
        else:
            idx += 1

        sections.append(f"--- Turn {turn} (completed; NOT the current question) ---")
        sections.append(f"User asked: {user_content}")
        if assistant_content:
            sections.append(f"Assistant answered: {assistant_content}")
        turn += 1

    sections.append("--- Current Active Question (answer ONLY this) ---")
    sections.append(f"User: {current_query}")
    return "\n".join(sections)


def build_draft_messages(
    history: Iterable[dict],
    user_query: str,
    context_text: str,
) -> list[dict]:
    """Structured chat messages for the local draft model with clean turn separation."""
    system_content = (
        "You are a rigorous Computer Science Professor. "
        "Answer ONLY the current active question marked below — not prior completed turns. "
        "Use conversation history solely to resolve pronouns or follow-up references in the current question. "
        "If the current question introduces a new topic or algorithm, ignore unrelated prior topics entirely. "
        "Do not confuse algorithms or data structures from earlier turns (e.g., do not mistake Knapsack for Coin Change). "
        "Use the provided context text for factual grounding. "
        "Output the direct answer only — no preambles, no meta-commentary, no notes about formatting or validation."
    )

    messages: list[dict] = [{"role": "system", "content": system_content}]

    history_list = list(history)
    if history_list:
        messages.append({
            "role": "system",
            "content": (
                "[Prior completed turns follow. They are background only — do NOT answer them again.]"
            ),
        })
        turn = 1
        idx = 0
        while idx < len(history_list):
            item = history_list[idx]
            if item.get("role") != "user":
                idx += 1
                continue

            messages.append({
                "role": "user",
                "content": f"[Turn {turn} — prior question, already answered] {item.get('content', '')}",
            })
            if idx + 1 < len(history_list) and history_list[idx + 1].get("role") == "assistant":
                messages.append({
                    "role": "assistant",
                    "content": sanitize_history_content(
                        history_list[idx + 1].get("content", ""),
                        "assistant",
                    ),
                })
                idx += 2
            else:
                idx += 1
            turn += 1

    messages.append({
        "role": "user",
        "content": (
            f"[CURRENT ACTIVE QUESTION — answer ONLY this]\n"
            f"Context:\n{context_text}\n\n"
            f"Question: {user_query}"
        ),
    })
    return messages


def build_validation_instructions() -> str:
    return """[Instructions]
1. Answer ONLY the question in [Current Active Question]. Prior turns are background for pronoun resolution only.
2. If the current question is about a different algorithm, data structure, or topic than earlier turns, do NOT carry over or mix in content from those earlier topics.
3. Verify the Initial Draft Answer is factually accurate, mathematically sound, and strictly grounded in [Provided Context].
4. If the draft is correct, output it cleanly. If it contains errors, hallucinations, or context bleed from prior turns, rewrite it completely.
5. Output ONLY the final polished answer. No preambles, no meta-commentary, no notes about what you fixed, no references to "the user" or "the query"."""


class MetaCommentaryStreamFilter:
    """
    Buffers the start of a streamed response so leading meta-commentary can be
    stripped before tokens are forwarded to the client.
    """

    def __init__(self, prefix_threshold: int = 120):
        self._buffer = ""
        self._released = False
        self._prefix_threshold = prefix_threshold

    def _maybe_release_prefix(self) -> str | None:
        if self._released:
            return None

        has_paragraph_break = "\n\n" in self._buffer
        long_enough = len(self._buffer) >= self._prefix_threshold
        if not has_paragraph_break and not long_enough:
            return None

        cleaned = clean_response(self._buffer)
        self._released = True
        self._buffer = ""
        return cleaned if cleaned else ""

    def process(self, token: str) -> Generator[str, None, None]:
        if self._released:
            yield token
            return

        self._buffer += token

        # If we have a complete word, check if it can match any preamble
        first_word_match = re.match(r"^\s*([a-zA-Z']+)\b", self._buffer)
        if first_word_match:
            first_word = first_word_match.group(1).lower()
            preamble_starts = {"to", "let", "sure", "certainly", "of", "here", "based", "looking", "the", "in", "as", "i'll", "first"}
            if first_word not in preamble_starts:
                self._released = True
                yield self._buffer
                self._buffer = ""
                return

        released = self._maybe_release_prefix()
        if released is not None:
            if released:
                yield released

    def flush(self) -> Generator[str, None, None]:
        if self._released or not self._buffer:
            return

        cleaned = clean_response(self._buffer)
        self._buffer = ""
        self._released = True
        if cleaned:
            yield cleaned


def stream_with_meta_filter(token_source: Iterable[str]) -> Generator[str, None, None]:
    """Wrap a token stream, stripping leading meta-commentary before forwarding."""
    filt = MetaCommentaryStreamFilter()
    for token in token_source:
        yield from filt.process(token)
    yield from filt.flush()

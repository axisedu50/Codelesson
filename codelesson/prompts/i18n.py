"""Centralized language directive helpers for Codelesson prompts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LanguageDirectives:
    """Language-specific prompt instructions and field hints."""

    language: str
    is_english: bool
    abstraction_instruction: str = ""
    name_hint: str = ""
    desc_hint: str = ""
    relationship_instruction: str = ""
    label_hint: str = ""
    list_note: str = ""
    summary_note: str = ""
    chapter_instruction: str = ""
    inline_lang_note: str = ""
    mermaid_note: str = ""
    code_comment_note: str = ""
    link_note: str = ""
    tone_note: str = ""


def build_language_directives(language: str = "english") -> LanguageDirectives:
    """Construct LanguageDirectives for English or a target language."""
    clean = (language or "english").strip()
    if clean.lower() == "english":
        return LanguageDirectives(language="English", is_english=True)

    cap = clean.capitalize()
    return LanguageDirectives(
        language=cap,
        is_english=False,
        abstraction_instruction=(
            f"IMPORTANT: Generate `name` and `description` in **{cap}** language. "
            "Do NOT use English for these fields.\n\n"
        ),
        name_hint=f" (value in {cap})",
        desc_hint=f" (value in {cap})",
        relationship_instruction=(
            f"IMPORTANT: Generate `summary` and relationship `label` in **{cap}** "
            "language. Do NOT use English for these fields.\n\n"
        ),
        label_hint=f" (in {cap})",
        list_note=f" (Names might be in {cap})",
        summary_note=f" (Note: Project Summary might be in {cap})",
        chapter_instruction=(
            f"IMPORTANT: Write this ENTIRE tutorial chapter in **{cap}**. "
            f"Translate all explanations, examples, and technical prose into {cap}. "
            "Keep code syntax unchanged.\n\n"
        ),
        inline_lang_note=f" (in {cap})",
        mermaid_note=f" (Use {cap} for labels/text where appropriate)",
        code_comment_note=f" (Translate comments to {cap} where helpful)",
        link_note=f" (Use the {cap} chapter title from the structure above)",
        tone_note=f" (appropriate for {cap} readers)",
    )

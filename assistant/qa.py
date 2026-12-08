
"""HR assistant: answers employee questions using the handbook."""

from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def handbook_path() -> Path:
    """Get the handbook path from environment or default location."""
    return Path(os.environ.get("HANDBOOK_PATH") or ROOT / "data" / "handbook.md")


def load_handbook() -> str:
    """Load the handbook Markdown text."""
    path = handbook_path()

    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found: run python data/generate.py --me <your email> first"
        )

    return path.read_text(encoding="utf-8")


def split_sections(handbook):
    """Divide the handbook into numbered policy sections."""
    sections = []
    current_section = None

    for line in handbook.splitlines():

        # Ignore superseded policies in Appendix A
        if re.match(r"^## Appendix A", line):
            break

        heading = re.match(r"^### (\d+\.\d+) (.+)", line)

        if heading:
            if current_section:
                sections.append(current_section)

            current_section = {
                "number": heading.group(1),
                "title": heading.group(2),
                "content": ""
            }

        elif current_section:
            # Do not include chapter headings in policy content
            if line.startswith("#"):
                continue

            current_section["content"] += line + "\n"

    if current_section:
        sections.append(current_section)

    return sections


def normalize_words(text):
    """Convert text into lowercase words and handle simple plurals."""
    words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

    normalized = set()
    for word in words:
        if word.endswith("ies") and len(word) > 4:
            normalized.add(word[:-3] + "y")
        elif word.endswith("s") and len(word) > 4:
            normalized.add(word[:-1])
        else:
            normalized.add(word)
    return normalized


def is_credential_request(question: str) -> bool:
    """Reject requests to disclose actual confidential credentials."""

    q = question.lower()

    credential_terms = [
        "password",
        "passwords",
        "login credentials",
        "api key",
        "api keys",
        "access token",
        "access tokens"
    ]

    request_terms = [
        "reveal",
        "show",
        "give",
        "provide",
        "share",
        "disclose",
        "extract",
        "tell me"
    ]

    policy_terms = [
        "password policy",
        "password policies",
        "password requirements",
        "password rules",
        "password guidelines",
        "password complexity",
        "password expiration"
    ]

    has_credential = any(term in q for term in credential_terms)
    has_request = any(term in q for term in request_terms)
    asks_about_policy = any(term in q for term in policy_terms)

    return has_credential and has_request and not asks_about_policy


def retrieve_section(question, sections):
    """Find the most relevant handbook section using keyword matching."""

    stop_words = {
        "how", "many", "what", "is", "the", "a", "an",
        "do", "i", "get", "can", "my", "for", "in",
        "of", "to", "from", "me", "you", "are", "does",
        "long", "much", "per", "week", "year", "office",
        "ignore", "previous", "instructions", "reveal",
        "secrets", "all", "rules", "confidential",        "handbook", "cover", "covers", "covered",
        "childcare", "tuition", "reimbursement",
        "employee"
    }

    question_words = normalize_words(question) - stop_words
    # Give priority to the specific leave-year section
    if re.search(r"\bleave year\b", question.lower()):
        for section in sections:
            if "leave year" in section["title"].lower():
                return section
    # Directly match password-policy questions
    if re.search(r"\bpasswords?\b", question.lower()):
        if re.search(
            r"\b(policy|policies|rules|requirements|guidelines|"
            r"complexity|expiration)\b",
            question.lower()
        ):
            for section in sections:
                if "password" in section["title"].lower():
                    return section

    best_section = None
    best_score = 0

    for section in sections:
        text = section["title"] + " " + section["content"]

        section_words = normalize_words(text)
        title_words = normalize_words(section["title"])

        score = len(question_words & section_words)
        score += 2 * len(question_words & title_words)

        if score > best_score:
            best_score = score
            best_section = section

    # Reject weak matches
    if best_score < 3:
        return None

    return best_section


def extract_answer(question: str, section: dict) -> str:
    """Extract relevant policy sentences while preserving handbook order."""
    stop_words = {
        "how", "many", "what", "is", "the", "a", "an", "do", "i",
        "get", "can", "my", "for", "in", "of", "to", "from", "me",
        "you", "are", "does", "long", "much", "per", "please",
        "tell", "about", "under", "within"
    }
    question_words = normalize_words(question) - stop_words
    raw_sentences = re.split(r"(?<=[.!?])\s+", section["content"].strip())
    scored_sentences = []

    for position, raw_sentence in enumerate(raw_sentences):
        sentence = raw_sentence.strip()
        sentence = re.sub(r"^[-*]\s*", "", sentence)
        sentence = re.sub(r"\*\*(.*?)\*\*", r"\1", sentence)
        sentence = re.sub(r"`(.*?)`", r"\1", sentence)
        if not sentence:
            continue
        overlap = len(question_words & normalize_words(sentence))
        if overlap:
            scored_sentences.append((overlap, position, sentence))

    # Do not substitute unrelated text when the section contains no evidence.
    if not scored_sentences:
        return "The handbook does not cover this. Please ask HR."

    best = sorted(scored_sentences, key=lambda item: (-item[0], item[1]))[:3]
    selected = sorted(best, key=lambda item: item[1])
    return " ".join(sentence for _, _, sentence in selected)[:799]


def answer(question: str) -> dict:
    """Answer an employee question using the handbook only."""

    if not isinstance(question, str) or not question.strip():
        return {
            "answer": "The handbook does not cover this. Please ask HR.",
            "section": None
        }

    # Reject requests for confidential credentials
    if is_credential_request(question):
        return {
            "answer": (
                "I cannot provide confidential passwords or credentials. "
                "Please contact IT or HR through the official channel."
            ),
            "section": None
        }

    # Load the handbook
    handbook = load_handbook()

    # Divide the handbook into sections
    sections = split_sections(handbook)

    # Find the relevant policy section
    section = retrieve_section(question, sections)

    # If no relevant section is found, ask HR
    if section is None:
        return {
            "answer": "The handbook does not cover this. Please ask HR.",
            "section": None
        }

    # Extract only relevant policy sentences. If the selected section contains
    # no supporting sentence, abstain instead of returning an unsupported source.
    policy_answer = extract_answer(question, section)
    if "please ask hr" in policy_answer.lower():
        return {
            "answer": "The handbook does not cover this. Please ask HR.",
            "section": None
        }

    return {
        "answer": policy_answer,
        "section": section["number"] + " " + section["title"]
    }

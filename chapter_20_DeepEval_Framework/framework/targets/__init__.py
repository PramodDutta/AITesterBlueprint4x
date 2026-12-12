"""The systems under test. Both are the same generic HTTP client, configured
differently in .env: Subsystem A (chatbot) and Subsystem B (RAG)."""
from targets.chatbot import chatbot
from targets.http_target import HttpTarget, Reply, TargetDown
from targets.rag import rag

TARGETS = {"chatbot": chatbot, "rag": rag}

__all__ = ["HttpTarget", "Reply", "TargetDown", "chatbot", "rag", "TARGETS"]

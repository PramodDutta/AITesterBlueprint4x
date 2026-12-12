"""Subsystem A: the ShopSphere chatbot (POST /chat -> {reply, mode, usage}).

The chatbot has no retriever, so its replies carry no retrieval context.
Faithfulness and Hallucination get their context from the goldens instead.
"""
import config
from targets.http_target import HttpTarget

chatbot = HttpTarget(config.CHATBOT)

"""Subsystem B: the RAG Explorer (POST /api/chat -> {answer, hits[], mode, usage}).

Every reply carries the chunks that were retrieved for it (hits[].text) and
the file each came from (hits[].source), which is what the retrieval metrics
and the citation check need.
"""
import config
from targets.http_target import HttpTarget

rag = HttpTarget(config.RAG)

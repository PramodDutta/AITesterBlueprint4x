"""Test a dummy voice agent on macOS with Groq transcription and the chapter judge."""

import os
from pathlib import Path
import shutil
import subprocess
import wave

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, HallucinationMetric
from deepeval.test_case import LLMTestCase
from openai import OpenAI


def speak(text: str, path: Path) -> None:
    subprocess.run(
        ["say", "-v", "Samantha", "--file-format=WAVE", "--data-format=LEI16@16000",
         "-o", str(path), text],
        check=True,
        timeout=30,
    )


def transcribe(client: OpenAI, path: Path) -> str:
    with path.open("rb") as audio:
        result = client.audio.transcriptions.create(
            model="whisper-large-v3-turbo", file=audio, language="en", temperature=0,
        )
    transcript = result.text.strip()
    if not transcript:
        raise ValueError(f"Empty transcript for {path.name}")
    return transcript


def dummy_voice_reply(question: str, directory: Path):
    """Yield the native caption and its audio together, one utterance at a time."""
    if "open" in question.lower() or "hours" in question.lower():
        sentences = ["We open at nine in the morning.", "We close at five in the afternoon."]
    else:
        sentences = ["I can answer questions about our opening hours."]

    for index, caption in enumerate(sentences):
        audio = directory / f"utterance-{index}.wav"
        speak(caption, audio)
        yield caption, audio


@pytest.mark.skipif(shutil.which("say") is None, reason="This demo uses macOS speech synthesis.")
def test_voice_agent_hours(tmp_path):
    question = "What time do you open and close?"
    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=os.environ["GROQ_API_KEY"],
        timeout=30,
    )

    question_audio = tmp_path / "question.wav"
    speak(question, question_audio)
    heard_question = transcribe(client, question_audio)
    print(f"\n[Caller transcript] {heard_question}", flush=True)

    transcript_parts = []
    reply_path = tmp_path / "reply.wav"
    with wave.open(str(reply_path), "wb") as reply:
        for caption, audio in dummy_voice_reply(heard_question, tmp_path):
            with wave.open(str(audio), "rb") as segment:
                if not transcript_parts:
                    reply.setparams(segment.getparams())
                reply.writeframes(segment.readframes(segment.getnframes()))
            print(f"[Agent caption] {caption}", flush=True)
            heard_reply = transcribe(client, audio)
            print(f"[Audio transcript] {heard_reply}", flush=True)
            transcript_parts.append(heard_reply)

    transcript = " ".join(transcript_parts)
    reply_path.with_suffix(".txt").write_text(transcript + "\n", encoding="utf-8")
    print(f"[Reply recording and transcript] {tmp_path}", flush=True)

    case = LLMTestCase(
        input=question,
        actual_output=transcript,
        context=["The dummy help desk's opening hours are 9 AM to 5 PM."],
    )
    assert_test(case, [
        AnswerRelevancyMetric(threshold=0.8),
        HallucinationMetric(threshold=1.0),
    ])

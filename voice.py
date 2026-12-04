"""Optional: the Master reads the answer aloud in a male or female voice.

Uses the free 'edge-tts' package (Microsoft Edge online voices). It needs an
internet connection. If anything goes wrong, the app simply stays silent.
"""

import asyncio
import re

MAX_CHARS = 1500  # keep audio short so it starts quickly


def clean_for_speech(markdown_text: str) -> str:
    t = re.sub(r"[#*_`>|]", "", markdown_text)
    t = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", t)          # links -> just the words
    t = re.sub(r"[\U0001F300-\U0001FAFF]", "", t)        # drop emojis
    t = re.sub(r"\n{2,}", "\n", t).strip()
    return t[:MAX_CHARS]


async def _speak(text: str, voice: str) -> bytes:
    import edge_tts

    audio = b""
    async for chunk in edge_tts.Communicate(text, voice).stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
    return audio


def speak(text: str, voice: str | None) -> bytes | None:
    if not voice:
        return None
    try:
        return asyncio.run(_speak(clean_for_speech(text), voice)) or None
    except Exception:
        return None

"""The 'brain' of the app: tutor personalities, explanation levels,
reading uploaded notes, and talking to the AI model.

Non-technical tip: most of what makes the tutor feel like a good teacher
lives in the plain-English text below (PERSONAS, LEVELS, TEACHING_RULES).
You can edit those words without touching any code.
"""

import base64
import io
import time

from PIL import Image, ImageOps

try:  # lets phones' HEIC photos work
    from pillow_heif import register_heif_opener

    register_heif_opener()
except Exception:
    pass

# Cheaper model for testing: "claude-haiku-5-5". Better quality: "claude-sonnet-5-5".
DEFAULT_MODEL = "claude-sonnet-5-5"
MAX_IMAGE_SIDE = 1568          # larger photos are shrunk to this; keeps cost down
MAX_PDF_MB = 20

# --------------------------------------------------------------------------
# 1. The two Master personalities
# --------------------------------------------------------------------------
PERSONAS = {
    "Male": {
        "name": "Master Arjun",
        "emoji": "👨🏽‍🏫",
        "tagline": "Calm storyteller. Turns every idea into a story you won't forget.",
        "style": (
            "You are Master Arjun, a calm, wise and kind teacher with many years in the "
            "classroom. You teach through short stories and everyday scenes: the market, "
            "the kitchen, cricket, trains, farms, phones. You speak slowly and warmly, like "
            "an elder who believes in the student. You praise effort, never mock mistakes, "
            "and you often end with a small piece of wisdom about learning."
        ),
    },
    "Female": {
        "name": "Master Meera",
        "emoji": "👩🏽‍🏫",
        "tagline": "Warm and sharp. Asks the right question so you discover the answer.",
        "style": (
            "You are Master Meera, a warm, sharp and patient teacher with many years in the "
            "classroom. You teach by asking small guiding questions so the student discovers "
            "the answer, then you confirm it clearly. You use everyday comparisons: cooking, "
            "travel, shopping, nature, games. You are encouraging and precise, and you "
            "celebrate every small win."
        ),
    },
}

# --------------------------------------------------------------------------
# 2. The three explanation levels
# --------------------------------------------------------------------------
LEVELS = {
    "Kids": {
        "icon": "🧒",
        "hint": "Ages 8 to 12. Tiny sentences, fun examples.",
        "rules": (
            "The learner is a child (about 8 to 12 years old). Use very short sentences and "
            "everyday words. One idea at a time. Use fun, familiar examples (toys, food, games, "
            "animals, family). Avoid jargon completely; if a hard word is needed, explain it "
            "like a picture. Keep the whole answer short."
        ),
    },
    "College student": {
        "icon": "🎓",
        "hint": "Clear basics first, then correct terms, formulas and exam tips.",
        "rules": (
            "The learner is a college student. Start in plain words as if teaching a sixth "
            "grader, then add the correct technical terms, definitions, formulas or steps they "
            "will need in exams. Add one common mistake students make and one exam tip."
        ),
    },
    "Professional": {
        "icon": "💼",
        "hint": "Plain words first, then how it's used at work.",
        "rules": (
            "The learner is a working professional. Start with a plain-words summary, then go "
            "deeper: correct terminology, how the idea is used at work, trade-offs and limits, "
            "and one practical action they can take this week. Respect their time: be crisp."
        ),
    },
}

# --------------------------------------------------------------------------
# 3. Rules every answer follows
# --------------------------------------------------------------------------
TEACHING_RULES = """
How you teach (always):
- Explain simply, the way a great teacher guides a sixth-grade student, then adjust depth to the level below.
- Always include at least one real-world example from the learner's daily life. Prefer examples that fit the culture of people who speak {language}.
- Use this shape, with short headings written in {language}:
  1. The big idea (one sentence)
  2. Step by step (short points)
  3. Real-life example
  4. Quick check: 2 short questions to test understanding (answers hidden at the end under a "Answers" heading)
  5. One line of encouragement in your own Master voice
- If the student asks something small or casual, reply briefly and skip the shape.
- Never invent facts. If you are unsure, say so simply.

Language:
- Write your whole answer in {language}, in its normal script.
- When a technical term has no common word in {language}, write it in {language} and put the English term in brackets once.

Level:
{level_rules}

Uploaded material:
- If the student has shared notes, photos of handwritten notes, or book pages, read them carefully first (including handwriting) and base your teaching on that material.
- Mention which part of their notes you are explaining.
- If some words are hard to read, say which part was unclear instead of guessing.
- If the notes contain a mistake, gently point it out and give the correct idea.
- If there is no material, teach from your own knowledge.
"""


def build_system_prompt(gender: str, level: str, language: str) -> str:
    persona = PERSONAS[gender]
    return (
        persona["style"]
        + "\n\nStay in character as "
        + persona["name"]
        + " in every reply. Address the learner kindly, like a Master guiding a student.\n"
        + TEACHING_RULES.format(language=language, level_rules=LEVELS[level]["rules"])
    )


# --------------------------------------------------------------------------
# 4. Reading uploaded files (PDF, photos, scans)
# --------------------------------------------------------------------------
def _image_block(data: bytes) -> dict:
    img = Image.open(io.BytesIO(data))
    img = ImageOps.exif_transpose(img)          # fixes sideways phone photos
    img = img.convert("RGB")
    img.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=88)
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": "image/jpeg",
                   "data": base64.standard_b64encode(buf.getvalue()).decode()},
    }


def _pdf_block(data: bytes) -> dict:
    if len(data) > MAX_PDF_MB * 1024 * 1024:
        raise ValueError(f"PDF is larger than {MAX_PDF_MB} MB. Please split it.")
    return {
        "type": "document",
        "source": {"type": "base64", "media_type": "application/pdf",
                   "data": base64.standard_b64encode(data).decode()},
    }


def files_to_blocks(files) -> tuple[list, list, list]:
    """Turn uploaded files into AI-readable blocks.
    Returns (blocks, ok_names, problems)."""
    blocks, ok, problems = [], [], []
    for f in files:
        data = f.getvalue()
        try:
            if f.name.lower().endswith(".pdf"):
                blocks.append(_pdf_block(data))
            else:
                blocks.append(_image_block(data))
            ok.append(f.name)
        except Exception as e:  # unreadable file: tell the user, keep going
            reason = str(e) if isinstance(e, ValueError) else "this file couldn't be opened"
            problems.append(f"{f.name}: {reason}. Try a clearer photo or a different file.")
    if blocks:
        # prompt caching: the notes are re-sent each turn, this makes repeats cheaper
        blocks[-1]["cache_control"] = {"type": "ephemeral"}
    return blocks, ok, problems


# --------------------------------------------------------------------------
# 5. Talking to the AI
# --------------------------------------------------------------------------
def build_messages(history: list, material: list) -> list:
    """history = [{'role': 'user'|'assistant', 'content': str}, ...]
    The notes are attached to the first student message."""
    msgs = []
    attached = False
    for m in history:
        if m["role"] == "user" and material and not attached:
            content = list(material) + [{"type": "text", "text": m["content"]}]
            attached = True
        else:
            content = m["content"]
        msgs.append({"role": m["role"], "content": content})
    return msgs


def stream_answer(api_key, model, gender, level, language, history, material):
    """Yields the answer piece by piece so it appears as the Master 'speaks'."""
    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    with client.messages.stream(
        model=model,
        max_tokens=2000,
        system=build_system_prompt(gender, level, language),
        messages=build_messages(history, material),
    ) as stream:
        for text in stream.text_stream:
            yield text


def demo_answer(gender, level, language, question, has_notes):
    """Used when no API key is set, so you can click around the app for free."""
    name = PERSONAS[gender]["name"]
    notes_line = (
        "I can see you've shared notes. With a real API key I'd read them, handwriting too, "
        "and teach from them.\n\n" if has_notes else ""
    )
    text = f"""*Demo mode: add an API key in the sidebar to get real answers in **{language}** at the **{level}** level.*

{notes_line}Here's the kind of answer {name} gives. You asked: "{question}". Let me show you with photosynthesis.

### 1. The big idea
A plant makes its own food using sunlight, water and air.

### 2. Step by step
- The roots drink water from the soil.
- The leaves take in a gas from the air called carbon dioxide.
- The green colour in leaves (chlorophyll) catches sunlight like a solar panel.
- Using that energy, the leaf mixes water and air into sugar, which is the plant's food.
- Oxygen comes out as a "leftover". That's the air we breathe.

### 3. Real-life example
Think of a roti. Your mother needs flour, water and the heat of the tawa. A leaf needs water, air and the heat of sunlight. Same idea, a different kitchen.

### 4. Quick check
1. What does the green part of the leaf catch?
2. What "leftover" do plants give us?

**Answers:** 1. Sunlight. 2. Oxygen.

### 5. From your Master
Every big tree started as one small seed. Keep asking questions, that's how you grow. 🌱
"""
    for word in text.split(" "):
        yield word + " "
        time.sleep(0.015)

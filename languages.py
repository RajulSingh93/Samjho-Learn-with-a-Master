"""Languages the tutor can teach in.

Each entry has:
  native      - the language name written in its own script (shown in the menu)
  male_voice  - Microsoft Edge neural voice used for Master Arjun (None = no voice)
  female_voice- Microsoft Edge neural voice used for Master Meera (None = no voice)

To add a language, copy one line and change the values. If you don't know a
voice name, put None and the app will still teach in text.
"""

LANGUAGES = {
    "English": {"native": "English", "male_voice": "en-IN-PrabhatNeural", "female_voice": "en-IN-NeerjaNeural"},
    "Hindi": {"native": "हिन्दी", "male_voice": "hi-IN-MadhurNeural", "female_voice": "hi-IN-SwaraNeural"},
    "Bengali": {"native": "বাংলা", "male_voice": "bn-IN-BashkarNeural", "female_voice": "bn-IN-TanishaaNeural"},
    "Marathi": {"native": "मराठी", "male_voice": "mr-IN-ManoharNeural", "female_voice": "mr-IN-AarohiNeural"},
    "Tamil": {"native": "தமிழ்", "male_voice": "ta-IN-ValluvarNeural", "female_voice": "ta-IN-PallaviNeural"},
    "Telugu": {"native": "తెలుగు", "male_voice": "te-IN-MohanNeural", "female_voice": "te-IN-ShrutiNeural"},
    "Kannada": {"native": "ಕನ್ನಡ", "male_voice": "kn-IN-GaganNeural", "female_voice": "kn-IN-SapnaNeural"},
    "Malayalam": {"native": "മലയാളം", "male_voice": "ml-IN-MidhunNeural", "female_voice": "ml-IN-SobhanaNeural"},
    "Gujarati": {"native": "ગુજરાતી", "male_voice": "gu-IN-NiranjanNeural", "female_voice": "gu-IN-DhwaniNeural"},
    "Punjabi": {"native": "ਪੰਜਾਬੀ", "male_voice": None, "female_voice": None},
    "Urdu": {"native": "اردو", "male_voice": "ur-IN-SalmanNeural", "female_voice": "ur-IN-GulNeural"},
    "Odia": {"native": "ଓଡ଼ିଆ", "male_voice": None, "female_voice": None},
    "Spanish": {"native": "Español", "male_voice": "es-ES-AlvaroNeural", "female_voice": "es-ES-ElviraNeural"},
    "French": {"native": "Français", "male_voice": "fr-FR-HenriNeural", "female_voice": "fr-FR-DeniseNeural"},
    "German": {"native": "Deutsch", "male_voice": "de-DE-ConradNeural", "female_voice": "de-DE-KatjaNeural"},
    "Portuguese": {"native": "Português", "male_voice": "pt-BR-AntonioNeural", "female_voice": "pt-BR-FranciscaNeural"},
    "Arabic": {"native": "العربية", "male_voice": "ar-SA-HamedNeural", "female_voice": "ar-SA-ZariyahNeural"},
    "Chinese (Mandarin)": {"native": "中文", "male_voice": "zh-CN-YunxiNeural", "female_voice": "zh-CN-XiaoxiaoNeural"},
    "Japanese": {"native": "日本語", "male_voice": "ja-JP-KeitaNeural", "female_voice": "ja-JP-NanamiNeural"},
    "Swahili": {"native": "Kiswahili", "male_voice": "sw-KE-RafikiNeural", "female_voice": "sw-KE-ZuriNeural"},
}


def label(name: str) -> str:
    """Menu label like 'Hindi · हिन्दी'."""
    native = LANGUAGES[name]["native"]
    return name if native == name else f"{name} · {native}"

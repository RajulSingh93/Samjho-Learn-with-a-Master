# Samjho: learn anything in your own language

Samjho ("understand" in Hindi) is an AI learning platform. A student picks a
Master (Master Arjun or Master Meera), picks a language and a level (Kids,
College student, Professional), uploads notes if they have them, and asks
questions. The Master explains simply, like a good teacher guiding a
sixth-grade student, with real-life examples and a quick quiz.

## What it can do

- Teach in 20 languages, including Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada, Malayalam, Urdu, Punjabi and Odia
- Read PDFs, photos of handwritten notes and photos of book pages (phone photos, including iPhone HEIC, are rotated and resized automatically)
- Three explanation levels: Kids, College student, Professional
- Two animated Masters with their own teaching personalities (blinking, breathing, glowing aura; they talk and nod while answering)
- Optional: read the answer aloud in a male or female voice
- Demo mode, so you can try the whole app without an API key

## Run it on your computer (about 15 minutes, first time)

1. **Install Python.** Download it from python.org (version 3.10 or newer). On Windows, tick "Add Python to PATH" during install.
2. **Open a terminal in this folder.**
   - Windows: open the folder, click the address bar, type `cmd`, press Enter.
   - Mac: right-click the folder → Services → New Terminal at Folder.
3. **Install the tools the app needs** (one time only):
   ```
   pip install -r requirements.txt
   ```
4. **Start the app:**
   ```
   streamlit run app.py
   ```
   Your browser opens the app. It starts in demo mode.
5. **Turn on real AI answers.** Create a key at console.anthropic.com (add a small amount of credit, $5 is plenty for testing). Then either paste it into the sidebar under "AI key and model", or rename `.streamlit/secrets.toml.example` to `secrets.toml` and paste the key there.

To stop the app, go to the terminal and press `Ctrl + C`.

## Which file does what

| File | What it holds | Safe to edit without coding? |
|---|---|---|
| `tutor.py` | Master personalities, the three levels, teaching rules, AI connection | Yes, the plain-English text at the top |
| `avatars.py` | The animated Master drawings | Colours in `THEMES` |
| `languages.py` | Language list and voices | Yes, copy a line to add a language |
| `voice.py` | Read-aloud feature | No need |
| `app.py` | The screens and buttons | Small text changes |
| `.streamlit/config.toml` | App colours | Yes |

## Put it online for free

1. Create a free GitHub account and upload this folder as a new repository (don't upload `secrets.toml`; the `.gitignore` file already blocks it).
2. Go to share.streamlit.io, sign in with GitHub, choose the repository and `app.py`.
3. In the app's Settings → Secrets, paste `ANTHROPIC_API_KEY = "your-key"`.
4. You get a public link to show your professor and recruiters.

## Cost

With the default model (Claude Sonnet 5.5, $2 per million input tokens and $10 per million output), one answer usually costs about 1 to 3 US cents, more when you upload long PDFs. To make testing cheaper, change the model in the sidebar to `claude-haiku-5-5`. Set a monthly spend limit in the Anthropic console so you're never surprised.

## Known limits

- Very messy handwriting or blurry photos may be partly unreadable; the Master will say which part it couldn't read.
- Voice needs internet and isn't available for Punjabi and Odia yet.
- Conversations reset when the page is refreshed (saving progress is in the roadmap).

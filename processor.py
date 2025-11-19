import yt_dlp
import google.generativeai as genai
import os
from docx import Document
from fpdf import FPDF
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()  # Load .env file

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


# -------------------------------
# 1. DOWNLOAD SUBTITLES (IF ANY)
# -------------------------------
def download_subtitles(url):
    ydl_opts = {
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": ["en"],
        "skip_download": True,
        "outtmpl": "subtitle",
        "quiet": True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            if "subtitles" in info and info["subtitles"]:
                return info["requested_subtitles"]["en"]["url"]

            if "automatic_captions" in info and info["automatic_captions"]:
                return list(info["automatic_captions"]["en"])[0]["url"]

            return None
    except:
        return None


# -------------------------------
# 2. DOWNLOAD AUDIO (fallback)
# -------------------------------
def download_audio(url):
    output = "audio.mp3"
    opts = {
        "format": "bestaudio/best",
        "outtmpl": "audio.%(ext)s",
        "quiet": True
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])
    return "audio.webm"


# -------------------------------
# 3. TRANSCRIBE USING GEMINI
# -------------------------------
def transcribe_audio(audio_path):
    model = genai.GenerativeModel("gemini-1.5-flash")

    with open(audio_path, "rb") as f:
        audio_data = f.read()

    response = model.generate_content([
        {"mime_type": "audio/webm", "data": audio_data},
        "Transcribe this audio clearly."
    ])

    return response.text


# -------------------------------
# 4. GET SUMMARY
# -------------------------------
def summarize_text(text):
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
    Create a clean structured summary:

    1. 🔑 Key Points
    2. 🎯 Action Items
    3. 📝 Highlights
    4. 💡 Final Takeaway

    Text:
    {text}
    """

    response = model.generate_content(prompt)
    return response.text


# -------------------------------
# 5. EXPORT TO PDF
# -------------------------------
def export_pdf(text, filename="summary.pdf"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for line in text.split("\n"):
        pdf.multi_cell(0, 10, line)

    pdf.output(filename)
    return filename


# -------------------------------
# 6. EXPORT TO DOCX
# -------------------------------
def export_doc(text, filename="summary.docx"):
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    doc.save(filename)
    return filename

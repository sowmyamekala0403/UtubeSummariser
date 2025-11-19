import streamlit as st
from processor import (
    download_subtitles,
    download_audio,
    transcribe_audio,
    summarize_text,
    export_pdf,
    export_doc
)
import requests


st.title("🎥 YouTube Video → Summary Generator (Gemini Powered)")


url = st.text_input("Enter YouTube URL:")

if st.button("Generate Summary") and url:

    with st.spinner("Checking for subtitles..."):
        subtitle_url = download_subtitles(url)

    if subtitle_url:
        st.success("Subtitles found! Extracting text...")

        text = requests.get(subtitle_url).text

    else:
        st.warning("No subtitles found — using audio transcription instead.")

        with st.spinner("Downloading audio..."):
            audio_path = download_audio(url)

        with st.spinner("Transcribing using Gemini..."):
            text = transcribe_audio(audio_path)

    st.subheader("Transcript")
    st.write(text)

    with st.spinner("Summarizing using Gemini..."):
        summary = summarize_text(text)

    st.subheader("📌 Summary")
    st.write(summary)

    # Export buttons
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Export as PDF"):
            file = export_pdf(summary)
            st.success("PDF created!")
            st.download_button("Download PDF", open(file, "rb"), file_name=file)

    with col2:
        if st.button("Export as DOCX"):
            file = export_doc(summary)
            st.success("DOCX created!")
            st.download_button("Download DOCX", open(file, "rb"), file_name=file)

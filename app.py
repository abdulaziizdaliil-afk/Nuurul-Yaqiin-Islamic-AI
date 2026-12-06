import streamlit as st
from google import genai

st.set_page_config(
    page_title="Nuurul-Yaqiin Islamic AI",
    page_icon="🕌",
    layout="centered"
)

st.title("🕌 Nuurul-Yaqiin Islamic AI")
st.caption("الذكاء الاصطناعي للتعليم الإسلامي")

st.write("Baga gara Nuurul-Yaqiin Islamic AI dhuftan!")

language = st.selectbox(
    "Afaan filadhu / اختر اللغة",
    ["Afaan Oromoo", "العربية"]
)

st.divider()

question = st.text_area(
    "Gaaffii kee barreessi / اكتب سؤالك"
)

if st.button("Deebii argadhu / احصل على الإجابة"):
    if question.strip():

        try:
            client = genai.Client(
                api_key=st.secrets["GEMINI_API_KEY"]
            )

            prompt = f"""
            You are Nuurul-Yaqiin Islamic AI.
            Answer in {language}.

            Give accurate and respectful answers.
            For Islamic questions, use the Quran and authentic Hadith.
            Mention references when known.
            Never invent Quranic verses or Hadith.
            If you are unsure, say so clearly.

            User question: {question}
            """

            with st.spinner("Deebii qopheessaa jira..."):
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            st.subheader("Deebii / الإجابة")
            st.write(response.text)

        except Exception as e:
            st.error(f"Rakkoon uumame: {e}")

    else:
        st.warning("Maaloo gaaffii kee barreessi.")

st.divider()

st.caption(
    "NUURUL-YAQIIN ISLAMIC AI | Afaan Oromoo & العربية"
)
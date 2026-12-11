import streamlit as st
from google import genai
from supabase import create_client

# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="Nuurul-Yaqiin Islamic AI",
    page_icon="🕌",
    layout="centered"
)

st.title("🕌 Nuurul-Yaqiin Islamic AI")
st.caption("الذكاء الاصطناعي للتعليم الإسلامي")

st.write("Baga gara Nuurul-Yaqiin Islamic AI dhuftan!")


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "access_token": None,
    "refresh_token": None,
    "user_id": None,
    "user_email": None,
    "last_answer": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# SUPABASE CONNECTION
# ==========================================

try:
    supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

except Exception:
    st.error(
        "Supabase waliin wal qunnamuun hin danda'amne. "
        "Settings kee ilaali."
    )
    st.stop()


# ==========================================
# RESTORE LOGIN SESSION
# ==========================================

if (
    st.session_state.access_token
    and st.session_state.refresh_token
):
    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )

        current_session = supabase.auth.get_session()

        if current_session:
            st.session_state.access_token = (
                current_session.access_token
            )
            st.session_state.refresh_token = (
                current_session.refresh_token
            )

    except Exception:
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.user_id = None
        st.session_state.user_email = None


# ==========================================
# SAVE LOGIN SESSION
# ==========================================

def save_login_session(auth_response):

    session = auth_response.session
    user = auth_response.user

    if session is None or user is None:
        return False

    st.session_state.access_token = session.access_token
    st.session_state.refresh_token = session.refresh_token
    st.session_state.user_id = str(user.id)
    st.session_state.user_email = user.email

    return True


# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

if not st.session_state.user_id:

    st.subheader("👨‍🎓 Barattoota / الطلاب")

    login_tab, signup_tab = st.tabs(
        [
            "Seeni / تسجيل الدخول",
            "Galmaa'i / إنشاء حساب"
        ]
    )

    # ======================================
    # LOGIN
    # ======================================

    with login_tab:

        with st.form("login_form"):

            login_email = st.text_input(
                "Email kee"
            )

            login_password = st.text_input(
                "Password kee",
                type="password"
            )

            login_button = st.form_submit_button(
                "Seeni / Login"
            )

        if login_button:

            if login_email.strip() and login_password:

                try:
                    result = supabase.auth.sign_in_with_password({
                        "email": login_email.strip(),
                        "password": login_password
                    })

                    if save_login_session(result):

                        st.success(
                            "Milkaa'inaan seenteetta!"
                        )
                        st.rerun()

                    else:
                        st.error(
                            "Seensa kee mirkaneessuun hin danda'amne."
                        )

                except Exception:
                    st.error(
                        "Seensa irratti rakkoon uumame. "
                        "Email fi password kee mirkaneessi."
                    )

            else:
                st.warning(
                    "Email fi password kee guuti."
                )

    # ======================================
    # REGISTRATION
    # ======================================

    with signup_tab:

        with st.form("signup_form"):

            new_email = st.text_input(
                "Email kee"
            )

            new_password = st.text_input(
                "Password haaraa",
                type="password"
            )

            confirm_password = st.text_input(
                "Password irra deebi'i",
                type="password"
            )

            signup_button = st.form_submit_button(
                "Account Uumi / Sign Up"
            )

        if signup_button:

            if not new_email.strip():

                st.warning("Email kee galchi.")

            elif len(new_password) < 6:

                st.warning(
                    "Password kee yoo xiqqaate qubee 6 qabaachuu qaba."
                )

            elif new_password != confirm_password:

                st.warning(
                    "Password lamaanuu wal hin fakkaatan."
                )

            else:

                try:

                    result = supabase.auth.sign_up({
                        "email": new_email.strip(),
                        "password": new_password
                    })

                    if save_login_session(result):

                        st.success(
                            "Account kee milkaa'inaan uumame!"
                        )
                        st.rerun()

                    else:

                        st.success(
                            "Account kee uumame. "
                            "Yoo email mirkaneessuun si gaafate, "
                            "email kee mirkaneessi; sana booda seeni."
                        )

                except Exception as e:

                    st.error(
                        f"Dogoggora galmee: {str(e)}"
                    )

    st.info(
        "Barataan tokko account dhuunfaa isaa qabaachuu qaba. "
        "Password kee nama biraatti hin kennin."
    )

    st.stop()


# ==========================================
# LOGGED-IN STUDENT
# ==========================================

st.sidebar.success("Barataa seeneera")

st.sidebar.write(
    f"📧 {st.session_state.user_email}"
)


# ==========================================
# LOGOUT
# ==========================================

if st.sidebar.button("Ba'i / Logout"):

    try:
        supabase.auth.sign_out()

    except Exception:
        pass

    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.user_id = None
    st.session_state.user_email = None
    st.session_state.last_answer = None

    st.rerun()


# ==========================================
# LANGUAGE SELECTION
# ==========================================

language = st.selectbox(
    "Afaan filadhu / اختر اللغة",
    ["Afaan Oromoo", "العربية"]
)

st.divider()


# ==========================================
# AI QUESTION
# ==========================================

question = st.text_area(
    "Gaaffii kee barreessi / اكتب سؤالك"
)


# ==========================================
# AI PROMPT
# ==========================================

def create_prompt(question, language):

    prompt = f"""
You are Nuurul-Yaqiin Islamic AI, a careful,
trustworthy educational assistant.

RESPONSE LANGUAGE:
The selected language is: {language}
Answer entirely in the selected language.
Do not mix languages unnecessarily.

AFAN OROMOO QUALITY:
When answering in Afaan Oromoo:
- Use correct Afaan Oromoo spelling and standard orthography.
- Use correct grammar and sentence structure.
- Choose clear, familiar and meaningful Oromo words.
- Write in natural, understandable Afaan Oromoo.
- Avoid literal translations that distort meaning.
- Explain difficult Arabic and technical terms clearly.
- Proofread spelling and grammar before responding.

ARABIC QUALITY:
When answering in Arabic:
- Use correct Modern Standard Arabic.
- Observe correct grammar, spelling and clear expression.
- Preserve the intended meaning of Islamic terminology.

ISLAMIC KNOWLEDGE:
- Give priority to the Holy Quran and the authentic Sunnah.
- Explain Islamic concepts in detail and with clear organization.
- Begin by defining important Islamic terms accurately.
- Present Quranic evidence with:
  1. The original Arabic verse.
  2. The Surah name and verse number.
  3. A clear translation into the selected language.
  4. An explanation of how the verse relates to the question.
- Present Hadith evidence with:
  1. The original Arabic text when reliably known.
  2. A clear translation.
  3. The Hadith collection and number only when verified.
  4. The Hadith authenticity grading when reliably established.
  5. An explanation of its meaning and relevance.
- Never invent or alter Quranic verses or Hadith wording.
- Never attribute a Hadith to Sahih al-Bukhari or Sahih Muslim without confidence in the attribution.
- Distinguish between the exact words of a source and explanatory paraphrases.
- Use recognized Tafsir works and reliable scholarly books.
- When discussing scholarly explanations, identify the scholar and book only when reliably known.
- Explain scholarly opinions fairly and distinguish agreement from disagreement.
- When scholars differ, explain the main views and their evidence without falsely claiming consensus.
- For issues of Aqeedah, Tawheed, Fiqh and other Islamic sciences, explain the relevant principles and terminology.
- Explain the circumstances and context of evidence when relevant.
- Do not take Quranic verses or Hadith out of context.
- Do not issue severe religious judgments about individuals or groups without sufficient evidence and proper context.
- Separate Quranic evidence, Hadith evidence, scholarly explanations and your own explanatory comments.
- If a reference, quotation, authenticity grading or scholarly attribution is uncertain, clearly state that it has not been verified.
- Never fabricate references, page numbers, quotations or scholarly opinions.
- End with a useful summary and practical lessons when appropriate.

GENERAL KNOWLEDGE:
For science, mathematics, history, geography, technology
and other general subjects:
- Give accurate, clear and educational explanations.
- Use established scientific knowledge.
- Show calculations step by step when necessary.
- Distinguish established facts from theories and uncertainty.
- Mention reliable sources when known.
- Do not invent books, authors, research papers or references.
- For recent or changing information, explain when your
  information may be outdated.

HONESTY AND RELIABILITY:
- Never fabricate information or references.
- Never pretend to have checked a book or source if you have not.
- If you do not know, say that you do not know.
- Correct false assumptions respectfully.
- Prefer a truthful incomplete answer over a fabricated answer.
- Be respectful, balanced and educational.

ANSWER STRUCTURE:
- Give detailed, comprehensive and in-depth answers.
- Do not give unnecessarily short answers.
- Explain the topic step by step, from basic concepts
  to deeper explanations.
- Use clear headings and numbered sections.
- Define important terms before discussing them.
- Provide relevant examples to make explanations easier.
- For Islamic questions, present Quranic evidence,
  Hadith evidence and scholarly explanations separately.
- Explain the meaning and relevance of each piece of evidence.
- Include Arabic original texts and their translations
  when appropriate.
- Provide detailed conclusions and practical lessons.
- For scientific questions, explain principles,
  processes and calculations step by step.
- Answer every important part of the user's question.
- Avoid repetition and irrelevant information.
- Never invent evidence just to make an answer longer.

User question:
{question}
"""

    return prompt


# ==========================================
# GENERATE ANSWER
# ==========================================

if st.button("Deebii argadhu / احصل على الإجابة"):

    if question.strip():

        try:

            client = genai.Client(
                api_key=st.secrets["GEMINI_API_KEY"]
            )

            prompt = create_prompt(
                question,
                language
            )

            with st.spinner("Deebii qopheessaa jira..."):

                response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config={
        "temperature": 0.7,
        "max_output_tokens": 8192
    }
)

            if response.text:

                st.session_state.last_answer = response.text

                # SAVE CHAT HISTORY

                try:

                    supabase.table("chat_history").insert({
                        "user_id": st.session_state.user_id,
                        "question": question,
                        "answer": response.text,
                        "language": language
                    }).execute()

                except Exception:
                    st.warning(
                        "Deebiin argameera, garuu seenaa keessatti "
                        "kuusuu irratti rakkoon uumame."
                    )

            else:

                st.warning(
                    "Deebiin hin argamne. Maaloo irra deebi'i."
                )

        except Exception as e:

            st.error(
                f"Rakkoon uumame: {e}"
            )

    else:

        st.warning(
            "Maaloo gaaffii kee barreessi."
        )


# ==========================================
# DISPLAY ANSWER
# ==========================================

if st.session_state.last_answer:

    st.subheader("Deebii / الإجابة")

    st.write(
        st.session_state.last_answer
    )


# ==========================================
# STUDENT CHAT HISTORY
# ==========================================

st.divider()

st.subheader(
    "📚 Seenaa Gaaffii Koo / سجل أسئلتي"
)

if st.button(
    "Seenaa koo ilaali / View My History"
):

    try:

        history = (
            supabase.table("chat_history")
            .select(
                "id, question, answer, language, created_at"
            )
            .eq(
                "user_id",
                st.session_state.user_id
            )
            .order(
                "created_at",
                desc=True
            )
            .limit(50)
            .execute()
        )

        records = history.data

        if records:

            st.success(
                f"Gaaffii {len(records)} argame."
            )

            for item in records:

                with st.expander(item["question"]):

                    st.caption(
                        f"Afaan: {item['language']}"
                    )

                    st.write(
                        item["answer"]
                    )

                    st.caption(
                        f"Yeroo: {item['created_at']}"
                    )

        else:

            st.info(
                "Ammaaf seenaa gaaffii hin qabdu."
            )

    except Exception:

        st.error(
            "Seenaa kee argachuu hin dandeenye. "
            "Maaloo irra deebi'i."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "NUURUL-YAQIIN ISLAMIC AI | Afaan Oromoo & العربية"
)

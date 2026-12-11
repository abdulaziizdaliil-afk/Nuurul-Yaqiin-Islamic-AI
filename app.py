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

APP_URL = (
    "https://abdulaziizdaliil-afk-nuurul-yaqiin-islamic-ai-app-dr3f0t.streamlit.app/"
)

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "access_token": None,
    "refresh_token": None,
    "user_id": None,
    "user_email": None,
    "messages": [],
    "oauth_error": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# SUPABASE CONNECTION
# ==========================================

try:
    if "supabase_client" not in st.session_state:

        st.session_state.supabase_client = create_client(
            st.secrets["SUPABASE_URL"],
            st.secrets["SUPABASE_KEY"]
        )

    supabase = st.session_state.supabase_client

except Exception as e:
    st.error(f"Supabase waliin wal qunnamuun hin danda'amne: {e}")
    st.stop()

# ==========================================
# SAVE LOGIN SESSION
# ==========================================

def save_login_session(response):

    session = response.session
    user = response.user

    if session is None or user is None:
        return False

    st.session_state.access_token = session.access_token
    st.session_state.refresh_token = session.refresh_token
    st.session_state.user_id = str(user.id)
    st.session_state.user_email = user.email

    return True

# ==========================================
# RESTORE LOGIN SESSION
# ==========================================

if st.session_state.access_token:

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
# GOOGLE OAUTH CALLBACK
# ==========================================

oauth_code = st.query_params.get("code")

if oauth_code and not st.session_state.user_id:

    try:

        result = supabase.auth.exchange_code_for_session({
    "auth_code": oauth_code
})

        if save_login_session(result):

            st.query_params.clear()
            st.session_state.messages = []
            st.rerun()

        else:

            st.error("Google login mirkaneessuun hin danda'amne.")

    except Exception as e:

        st.error(f"Google login irratti rakkoon uumame: {e}")

# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

if not st.session_state.user_id:

    st.subheader("👨‍🎓 Barattoota / الطلاب")

    st.write("Google account kee fayyadamuun seeni.")

    if st.button("🔵 Continue with Google", use_container_width=True):

        try:

            oauth_result = supabase.auth.sign_in_with_oauth({
                "provider": "google",
                "options": {
                    "redirect_to": APP_URL
                }
            })

            st.session_state.oauth_url = oauth_result.url

        except Exception as e:

            st.error(f"Google login hin milkoofne: {e}")

    if st.session_state.get("oauth_url"):

        st.link_button(
            "Google irratti itti fufi",
            st.session_state.oauth_url,
            use_container_width=True
        )

    st.divider()

    login_tab, signup_tab = st.tabs([
        "Seeni / Login",
        "Galmaa'i / Sign Up"
    ])

    # EMAIL LOGIN

    with login_tab:

        with st.form("login_form"):

            email = st.text_input("Email kee")

            password = st.text_input(
                "Password kee",
                type="password"
            )

            login_button = st.form_submit_button("Seeni / Login")

        if login_button:

            try:

                result = supabase.auth.sign_in_with_password({
                    "email": email.strip(),
                    "password": password
                })

                if save_login_session(result):

                    st.success("Milkaa'inaan seenteetta!")
                    st.rerun()

                else:

                    st.error("Seensa mirkaneessuun hin danda'amne.")

            except Exception:

                st.error("Email yookaan password sirrii miti.")

    # EMAIL SIGNUP

    with signup_tab:

        with st.form("signup_form"):

            new_email = st.text_input("Email kee")

            new_password = st.text_input(
                "Password haaraa",
                type="password"
            )

            confirm_password = st.text_input(
                "Password irra deebi'i",
                type="password"
            )

            signup_button = st.form_submit_button(
                "Account Uumi"
            )

        if signup_button:

            if not new_email.strip():

                st.warning("Email kee galchi.")

            elif len(new_password) < 6:

                st.warning("Password qubee 6 ol qabaachuu qaba.")

            elif new_password != confirm_password:

                st.warning("Password lamaanuu wal hin fakkaatan.")

            else:

                try:

                    result = supabase.auth.sign_up({
                        "email": new_email.strip(),
                        "password": new_password
                    })

                    if save_login_session(result):

                        st.success("Account kee uumameera!")
                        st.rerun()

                    else:

                        st.success(
                            "Account uumameera. "
                            "Email kee mirkaneessi yoo si gaafate."
                        )

                except Exception as e:

                    st.error(f"Dogoggora galmee: {e}")

    st.info(
        "Barataan tokko account dhuunfaa isaa qabaachuu qaba."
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

    for key in defaults:
        st.session_state[key] = defaults[key]

    st.query_params.clear()
    st.rerun()

# ==========================================
# LANGUAGE
# ==========================================

language = st.selectbox(
    "Afaan filadhu / اختر اللغة",
    ["Afaan Oromoo", "العربية"]
)

st.divider()

# ==========================================
# AI PROMPT
# ==========================================

def create_prompt(question, language, history):

    conversation = ""

    for message in history[-12:]:

        role = message["role"]

        if role == "user":
            conversation += (
                "\nGaaffii duraanii: " + message["content"]
            )

        elif role == "assistant":
            conversation += (
                "\nDeebii duraanii: " + message["content"]
            )

    prompt = f"""
You are Nuurul-Yaqiin Islamic AI.

Your mission is to provide accurate, detailed,
trustworthy and educational Islamic answers.

SELECTED LANGUAGE: {language}

ANSWER LANGUAGE:

- Answer entirely in the selected language.
- If Afaan Oromoo is selected, use correct,
  natural and understandable Afaan Oromoo.
- If Arabic is selected, use correct Modern
  Standard Arabic.
- Do not mix languages unnecessarily.
- Explain difficult Islamic terminology.

ISLAMIC EVIDENCE:

Give priority to the Holy Quran and authentic Sunnah.

QURAN:

- Quote the exact Arabic verse only when reliably known.
- Give the correct Surah and verse number.
- Translate the verse into the selected language.
- Explain its meaning and relevance.
- Never invent or modify Quranic verses.
- Never guess references.

HADITH:

- Give original Arabic wording when reliably known.
- Give its translation.
- Identify the collection only when verified.
- Give Hadith number only when verified.
- Never falsely attribute Hadith to al-Bukhari or Muslim.
- Never invent Hadith wording or authenticity grades.
- If uncertain, explain that the reference is unverified.

SCHOLARLY KNOWLEDGE:

- Use recognized Tafsir and reliable scholarly works.
- Never invent scholars, books or quotations.
- Distinguish established principles from disputed opinions.
- Explain differences fairly.

HONESTY:

- Never fabricate information or evidence.
- If uncertain, say so honestly.
- Accuracy is more important than answer length.
- Never pretend to have checked a source if you have not.

ANSWER QUALITY:

- Give detailed and comprehensive answers.
- Explain concepts step by step.
- Use clear headings and examples.
- Include practical lessons when relevant.
- Avoid unnecessary repetition.
- Correct spelling and grammar before responding.

CONTINUOUS CONVERSATION:

The following messages are from the same student's
ongoing conversation.

Use the previous questions and answers to understand
the current question.

If the student asks a follow-up question, connect it
to the earlier discussion when relevant.

Do not repeat the entire previous answer unnecessarily.

Do not treat the current question as unrelated if
the conversation clearly shows it is a follow-up.

PREVIOUS CONVERSATION:
{conversation}

CURRENT QUESTION:
{question}

Provide a detailed, accurate and educational answer
in the selected language.
"""

    return prompt

# ==========================================
# DISPLAY PREVIOUS CONVERSATION
# ==========================================

st.subheader("💬 Marii / المحادثة")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

# ==========================================
# CHAT INPUT
# ==========================================

question = st.chat_input(
    "Gaaffii kee barreessi / اكتب سؤالك..."
)

# ==========================================
# GENERATE ANSWER
# ==========================================

if question:

    # SHOW STUDENT QUESTION

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    try:

        client = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"]
        )

        prompt = create_prompt(
            question,
            language,
            st.session_state.messages[:-1]
        )

        with st.chat_message("assistant"):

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

                answer = response.text

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                # SAVE TO SUPABASE

                try:

                    supabase.table("chat_history").insert({
                        "user_id": st.session_state.user_id,
                        "question": question,
                        "answer": answer,
                        "language": language
                    }).execute()

                except Exception:

                    st.warning(
                        "Deebiin argameera, garuu seenaa kuusuu irratti rakkoon uumame."
                    )

            else:

                st.warning("Deebiin hin argamne.")

    except Exception as e:

        st.error(f"Rakkoon uumame: {e}")

        # Remove unanswered question from context

        if st.session_state.messages:

            if st.session_state.messages[-1]["role"] == "user":
                st.session_state.messages.pop()

# ==========================================
# CLEAR CURRENT CONVERSATION
# ==========================================

if st.session_state.messages:

    if st.button("🗑️ Marii kana haqi / Clear Conversation"):

        st.session_state.messages = []
        st.rerun()

# ==========================================
# STUDENT HISTORY
# ==========================================

st.divider()

st.subheader("📚 Seenaa Gaaffii Koo / سجل أسئلتي")

if st.button("Seenaa koo ilaali / View My History"):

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

                    st.write(item["answer"])

                    st.caption(
                        f"Yeroo: {item['created_at']}"
                    )

        else:

            st.info("Ammaaf seenaa hin qabdu.")

    except Exception as e:

        st.error(f"Seenaa argachuu hin dandeenye: {e}")

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "NUURUL-YAQIIN ISLAMIC AI | Afaan Oromoo & العربية"
)

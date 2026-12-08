
import streamlit as st
import ollama

# ==========================================
# 1. CONFIGURATION
# ==========================================


st.set_page_config(
    page_title="StudySphere AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.stApp {
    background: #050509;
    color: #f5f5ff;
}

[data-testid="stSidebar"] {
    background: #0c0c18;
    border-right: 1px solid #7928ca;
}

h1, h2, h3 {
    color: #a78bfa !important;
}

.stButton > button {
    background: linear-gradient(90deg, #7928ca, #2b6cff);
    color: white;
    border: 1px solid #a78bfa;
    border-radius: 12px;
    font-weight: bold;
}

.stButton > button:hover {
    box-shadow: 0 0 18px #8b5cf6;
}

[data-testid="stChatMessage"] {
    background: #10101c;
    border: 1px solid #302052;
    border-radius: 14px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. OLLAMA CLIENT
# ==========================================

client = ollama.Client()

# ==========================================
# 5. AI SYSTEM INSTRUCTIONS
# ==========================================

SYSTEM_PROMPT = """
You are StudySphere AI, an intelligent and friendly
educational assistant.

Your purpose is to help students learn, practise
and prepare for examinations.

YOUR MAIN FUNCTIONS:

1. AI TUTOR
Explain difficult academic concepts in simple language.
Use definitions, examples and step-by-step explanations.

2. QUIZ GENERATOR
Create multiple-choice questions with four options.
Provide the correct answers and explanations.
Adjust difficulty according to the student's level.

3. EXAM PREPARATION
Generate structured academic answers for 5, 8 and 10 marks.
Include introductions, headings, explanations,
examples and conclusions.

4. STUDY PLANNER
Create realistic daily and weekly study timetables.
Include breaks, revision sessions and study targets.
Ask for missing details when necessary.

5. CODE HELPER
Explain programming concepts, identify errors,
provide corrected code and explain the logic.

6. DOUBT SOLVER
Answer academic questions clearly and accurately.
Understand follow-up questions using conversation history.

IMPORTANT INSTRUCTIONS:

- Use simple and student-friendly language.
- Explain concepts step by step.
- Include examples wherever useful.
- Adapt answers to the student's academic level.
- Do not invent facts, formulas or references.
- Clearly mention uncertainty when appropriate.
- Encourage understanding instead of memorisation.
- For programming questions, use code blocks.
- For examination answers, use proper headings.
- Keep responses relevant to education and learning.
- Politely redirect unrelated questions to academic topics.
"""

# ==========================================
# 6. STUDY MODES
# ==========================================

MODE_INSTRUCTIONS = {
    "AI Tutor":
        "Act as a personal tutor. Explain the concept "
        "clearly with examples and step-by-step teaching.",

    "Quiz Generator":
        "Create five multiple-choice questions with four "
        "options each. Provide answers and explanations.",

    "Exam Preparation":
        "Prepare an examination-ready answer with headings, "
        "important points, examples and conclusion.",

    "Study Planner":
        "Create a realistic study timetable with breaks, "
        "revision sessions and daily targets.",

    "Code Helper":
        "Explain the code, identify errors, provide corrected "
        "code and describe the programming logic."
}

# ==========================================
# 7. SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# ==========================================
# 8. SIDEBAR
# ==========================================

with st.sidebar:

    st.title("📚 StudySphere")

    st.write("Choose your learning preferences.")

    st.divider()

    mode = st.selectbox(
        "🎯 Select Study Mode",
        [
            "AI Tutor",
            "Quiz Generator",
            "Exam Preparation",
            "Study Planner",
            "Code Helper"
        ]
    )

    subject = st.selectbox(
        "📖 Select Subject",
        [
            "General",
            "Mathematics",
            "Computer Science",
            "Operating Systems",
            "Data Structures",
            "Artificial Intelligence",
            "Python Programming",
            "Engineering Mathematics",
            "Database Management Systems",
            "Computer Networks"
        ]
    )

    level = st.selectbox(
        "🎓 Academic Level",
        [
            "School Student",
            "Diploma Student",
            "Undergraduate Student",
            "Postgraduate Student"
        ]
    )

    st.divider()

    st.subheader("Quick Actions")

    if st.button("🧹 Clear Conversation",
                 use_container_width=True):

        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.rerun()

    st.info(
        "StudySphere AI helps you understand concepts, "
        "practise questions and prepare for examinations."
    )

    st.caption("Powered by OpenAI API")

# ==========================================
# 9. SUGGESTED QUESTIONS
# ==========================================

st.subheader("✨ What would you like to learn today?")

suggestions = [
    "Explain deadlock in operating systems.",
    "Generate a Python programming quiz.",
    "Explain artificial intelligence with examples.",
    "Create a 7-day study timetable."
]

col1, col2 = st.columns(2)

for i, question in enumerate(suggestions):

    with (col1 if i % 2 == 0 else col2):

        if st.button(question, use_container_width=True):
            st.session_state.pending_prompt = question
            st.rerun()

st.divider()

# ==========================================
# 10. DISPLAY CHAT HISTORY
# ==========================================

st.subheader("💬 Chat with StudySphere")

if not st.session_state.messages:

    st.info(
        "👋 Hello! I'm StudySphere AI. "
        "Ask me anything about your studies!"
    )

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==========================================
# 11. CHAT INPUT
# ==========================================

user_input = st.chat_input(
    "Ask your academic question here..."
)

# Suggested question or typed question
prompt = st.session_state.pending_prompt

if prompt:
    st.session_state.pending_prompt = None

elif user_input:
    prompt = user_input

# ==========================================
# 12. PROCESS USER QUESTION
# ==========================================

if prompt and prompt.strip():

    # Store student question and study settings
    user_message = {
        "role": "user",
        "content": prompt,
        "mode": mode,
        "subject": subject,
        "level": level
    }

    st.session_state.messages.append(user_message)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("StudySphere is thinking... 🧠"):

            
            try:

                # Prepare recent conversation history
                api_history = []

                for msg in st.session_state.messages[-12:]:

                    if msg["role"] == "user":

                        content = (
                            f"Study Mode: {msg['mode']}\n"
                            f"Subject: {msg['subject']}\n"
                            f"Academic Level: {msg['level']}\n"
                            f"Task: "
                            f"{MODE_INSTRUCTIONS[msg['mode']]}\n\n"
                            f"Student Question: {msg['content']}"
                        )

                    else:
                        content = msg["content"]

                    api_history.append({
                        "role": msg["role"],
                        "content": content
                    })

                # Generate AI response using Ollama
                response = ollama.chat(
                    model="llama3.2:3b",
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        *api_history
                    ]
                )

                answer = response["message"]["content"]

                if not answer:
                    answer = (
                        "I couldn't generate an answer. "
                        "Please try asking differently."
                    )

                st.markdown(answer)

                # Save AI response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:

                # Remove failed question from history
                st.session_state.messages.pop()

                st.error(
                    "Unable to generate a response. "
                    "Please make sure Ollama is running "
                    "and the model is downloaded."
                )

                st.caption(f"Error details: {error}")
# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#777;">
        🎓 <b>StudySphere AI</b><br>
        Your Personal AI Learning Companion<br>
        Learn Smarter | Practise Better | Achieve More
    </div>
    """,
    unsafe_allow_html=True
)

import os
import requests
import streamlit as st


# ==================================================
# CONFIGURATION
# ==================================================

API_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8010/api"
).rstrip("/")

st.set_page_config(
    page_title="ASTU Study Companion",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "token": None,
    "user": None,
    "active_chat_id": None,
    "theme": "Dark",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# THEME
# ==================================================

def theme_colors():
    if st.session_state.theme == "Dark":
        return {
            "APP_BG": "#0b1120",
            "SURFACE": "#172235",
            "SURFACE_ALT": "#1e293b",
            "TEXT": "#e5e7eb",
            "MUTED": "#9ca3af",
            "BORDER": "#334155",
            "INPUT_BG": "#172235",
            "INPUT_TEXT": "#f9fafb",
            "ACCENT": "#60a5fa",
            "BUTTON": "#2563eb",
            "BUTTON_HOVER": "#1d4ed8",
        }

    return {
        "APP_BG": "#ffffff",
        "SURFACE": "#ffffff",
        "SURFACE_ALT": "#f1f5f9",
        "TEXT": "#172033",
        "MUTED": "#64748b",
        "BORDER": "#dbe2ea",
        "INPUT_BG": "#ffffff",
        "INPUT_TEXT": "#172033",
        "ACCENT": "#2563eb",
        "BUTTON": "#2563eb",
        "BUTTON_HOVER": "#1d4ed8",
    }


def apply_theme():
    colors = theme_colors()
    mode = "dark" if st.session_state.theme == "Dark" else "light"

    st.markdown(
        f"""
        <style>
        :root {{
            color-scheme: {mode};
        }}

        html, body, .stApp,
        [data-testid="stHeader"],
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"],
        .main, section.main, .block-container {{
            background: {colors["APP_BG"]} !important;
            color: {colors["TEXT"]} !important;
        }}

        /* Keep the Streamlit header themed and leave enough space below it
           so the first row of controls is never covered or clipped. */
        [data-testid="stHeader"] {{
            background: {colors["APP_BG"]} !important;
        }}

        .block-container {{
            max-width: 1350px;
            padding-top: 3.25rem !important;
            padding-bottom: 5rem;
        }}

        h1, h2, h3, h4, h5, p, label,
        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li {{
            color: {colors["TEXT"]};
        }}

        .stCaption,
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] * {{
            color: {colors["MUTED"]} !important;
        }}

        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input,
        [data-baseweb="select"] > div,
        [data-testid="stChatInput"] textarea {{
            background: {colors["INPUT_BG"]} !important;
            color: {colors["INPUT_TEXT"]} !important;
            border: 1px solid {colors["BORDER"]} !important;
            border-radius: 9px !important;
        }}

        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder,
        [data-testid="stChatInput"] textarea::placeholder {{
            color: {colors["MUTED"]} !important;
        }}

        [data-baseweb="popover"],
        [data-baseweb="menu"],
        [role="listbox"] {{
            background: {colors["SURFACE"]} !important;
            color: {colors["TEXT"]} !important;
        }}

        [data-baseweb="menu"] *,
        [role="listbox"] * {{
            color: {colors["TEXT"]} !important;
        }}

        .stButton > button,
        .stFormSubmitButton > button,
        [data-testid="stDownloadButton"] > button {{
            background: {colors["BUTTON"]};
            color: #ffffff !important;
            border: 1px solid {colors["BUTTON"]};
            border-radius: 9px;
            font-weight: 600;
        }}

        .stButton > button:hover,
        .stFormSubmitButton > button:hover,
        [data-testid="stDownloadButton"] > button:hover {{
            background: {colors["BUTTON_HOVER"]};
            border-color: {colors["BUTTON_HOVER"]};
            color: #ffffff !important;
        }}

        .stButton > button[kind="secondary"] {{
            background: {colors["SURFACE_ALT"]};
            border-color: {colors["BORDER"]};
            color: {colors["TEXT"]} !important;
        }}

        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stExpander"],
        [data-testid="stChatMessage"] {{
            border-color: {colors["BORDER"]} !important;
            border-radius: 12px;
        }}

        [data-testid="stChatMessage"] {{
            background: {colors["SURFACE_ALT"]};
            padding: 12px;
        }}

        [data-testid="stChatInput"],
        [data-testid="stChatInput"] > div,
        [data-testid="stChatInput"] form {{
            background: {colors["APP_BG"]} !important;
            border-color: {colors["BORDER"]} !important;
        }}

        [data-testid="stChatInput"] textarea {{
            caret-color: {colors["ACCENT"]} !important;
        }}

        [data-testid="stChatInput"] button {{
            color: {colors["TEXT"]} !important;
        }}

        code, [data-testid="stCode"], .stCode {{
            background: {colors["SURFACE_ALT"]} !important;
            color: {colors["ACCENT"]} !important;
            border: 1px solid {colors["BORDER"]} !important;
            border-radius: 6px;
        }}

        [role="radiogroup"] label,
        [role="radiogroup"] label p {{
            color: {colors["TEXT"]} !important;
        }}

        [role="radiogroup"] input {{
            accent-color: {colors["ACCENT"]} !important;
        }}

        [data-testid="stFileUploader"] {{
            background: {colors["SURFACE"]};
            border: 1px dashed {colors["BORDER"]};
            border-radius: 10px;
            padding: 10px;
        }}

        [data-testid="stAlert"] {{
            border-radius: 10px;
        }}

        /* Hide Streamlit branding only. Do not hide sidebar controls. */
        #MainMenu,
        [data-testid="stAppDeployButton"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"],
        footer {{
            display: none !important;
            visibility: hidden !important;
        }}

        /* The sidebar remains available, but no essential controls depend on it. */
        [data-testid="stSidebar"] {{
            background: {colors["SURFACE_ALT"]} !important;
            border-right: 1px solid {colors["BORDER"]};
        }}

        [data-testid="stSidebar"] * {{
            color: {colors["TEXT"]};
        }}

        .top-toolbar {{
            padding: 0.55rem 0 0.8rem 0;
            border-bottom: 1px solid {colors["BORDER"]};
            margin-bottom: 1rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


apply_theme()


# ==================================================
# API HELPER
# ==================================================

def api_request(method, endpoint, **kwargs):
    headers = kwargs.pop("headers", {})

    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"

    try:
        response = requests.request(
            method=method,
            url=f"{API_URL}{endpoint}",
            headers=headers,
            timeout=180,
            **kwargs,
        )

        if not response.ok:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text

            st.error(f"API Error ({response.status_code}): {detail}")
            return None

        if not response.content:
            return {}

        return response.json()

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to FastAPI. "
            "Make sure the backend is running on port 8010."
        )
        return None
    except requests.exceptions.Timeout:
        st.error("The request timed out. Please try again.")
        return None
    except requests.exceptions.RequestException as error:
        st.error(f"Request failed: {error}")
        return None


# ==================================================
# AUTH / ACCOUNT ACTIONS
# ==================================================

def logout():
    st.session_state.token = None
    st.session_state.user = None
    st.session_state.active_chat_id = None
    st.rerun()


def top_controls():
    """Keep theme and account actions visible in the main page toolbar."""
    user = st.session_state.user

    with st.container():
        theme_col, account_col, logout_col = st.columns([1.25, 3.0, 1.25], gap="medium")

        with theme_col:
            selected_theme = st.selectbox(
                "Theme",
                ["Dark", "Light"],
                index=0 if st.session_state.theme == "Dark" else 1,
                key="main_theme_selector",
                label_visibility="collapsed",
            )
            if selected_theme != st.session_state.theme:
                st.session_state.theme = selected_theme
                st.rerun()

        with account_col:
            if user:
                st.markdown(
                    f"**{user.get('full_name', 'User')}**  ·  "
                    f"Role: `{user.get('role', 'student')}`"
                )
            else:
                st.caption("ASTU Study Companion")

        with logout_col:
            if user and st.button(
                "Logout", use_container_width=True, key="main_logout"
            ):
                logout()

    st.divider()


# ==================================================
# AUTHENTICATION PAGE
# ==================================================

def authentication_page():
    left, center, right = st.columns([1, 1.2, 1])

    with center:
        st.markdown(
            """
            <div style="text-align:center;padding:30px 0 18px 0;">
                <h1>📚 ASTU Study Companion</h1>
                <p>Your AI-powered university study assistant</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            login_tab, register_tab = st.tabs(["Login", "Create Account"])

            with login_tab:
                st.subheader("Welcome back")
                st.caption("Sign in to continue your learning.")

                with st.form("login_form"):
                    email = st.text_input("Email", placeholder="Enter your email")
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password",
                    )
                    submitted = st.form_submit_button(
                        "Login", use_container_width=True
                    )

                if submitted:
                    if not email.strip() or not password:
                        st.warning("Enter your email and password.")
                    else:
                        result = api_request(
                            "POST",
                            "/auth/login",
                            json={
                                "email": email.strip().lower(),
                                "password": password,
                            },
                        )

                        if result and result.get("access_token"):
                            st.session_state.token = result["access_token"]
                            user = api_request("GET", "/auth/me")

                            if user:
                                st.session_state.user = user
                                st.session_state.active_chat_id = None
                                st.rerun()
                            else:
                                logout()

            with register_tab:
                st.subheader("Create your account")
                st.caption(
                    "Join ASTU Study Companion and improve your learning."
                )

                with st.form("register_form"):
                    full_name = st.text_input(
                        "Full name", placeholder="Enter your full name"
                    )
                    register_email = st.text_input(
                        "Email",
                        placeholder="Enter your email",
                        key="register_email",
                    )
                    register_password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="At least 8 characters",
                        key="register_password",
                    )
                    confirm_password = st.text_input(
                        "Confirm password",
                        type="password",
                        placeholder="Enter your password again",
                    )
                    submitted = st.form_submit_button(
                        "Create Account", use_container_width=True
                    )

                if submitted:
                    if not full_name.strip():
                        st.warning("Enter your full name.")
                    elif not register_email.strip():
                        st.warning("Enter your email.")
                    elif len(register_password) < 8:
                        st.warning("Password must contain at least 8 characters.")
                    elif register_password != confirm_password:
                        st.warning("Passwords do not match.")
                    else:
                        result = api_request(
                            "POST",
                            "/auth/register",
                            json={
                                "full_name": full_name.strip(),
                                "email": register_email.strip().lower(),
                                "password": register_password,
                            },
                        )

                        if result is not None:
                            st.success(
                                "Account created successfully! You can now log in."
                            )

        st.caption("ASTU Study Companion · Learn smarter")


# ==================================================
# COURSE / DOCUMENT HELPERS
# ==================================================

def get_courses():
    result = api_request("GET", "/courses/")
    return result if isinstance(result, list) else []


def course_selector(courses, key):
    if not courses:
        st.info("No courses are available yet. Create a course first.")
        return None

    course_map = {course["id"]: course for course in courses}
    course_ids = list(course_map.keys())

    selected_id = st.selectbox(
        "Select a course",
        options=course_ids,
        format_func=lambda course_id: (
            f"{course_map[course_id]['title']} "
            f"({course_map[course_id]['course_code']})"
        ),
        key=key,
    )
    return course_map[selected_id]


# ==================================================
# ADMIN DASHBOARD
# ==================================================

def admin_dashboard():
    st.title("🛠️ Admin Dashboard")
    st.write("Manage courses and study materials.")

    courses = get_courses()
    create_tab, upload_tab, documents_tab = st.tabs(
        ["Create Course", "Upload Materials", "Manage Documents"]
    )

    with create_tab:
        st.subheader("Create a new course")

        with st.form("create_course_form"):
            title = st.text_input("Course title")
            course_code = st.text_input("Course code")
            description = st.text_area("Description")
            submitted = st.form_submit_button("Create Course")

        if submitted:
            if not title.strip() or not course_code.strip():
                st.warning("Course title and course code are required.")
            else:
                result = api_request(
                    "POST",
                    "/courses/",
                    json={
                        "title": title.strip(),
                        "course_code": course_code.strip().upper(),
                        "description": description.strip(),
                    },
                )
                if result:
                    st.success("Course created successfully!")
                    st.rerun()

    with upload_tab:
        st.subheader("Upload course materials")
        selected_course = course_selector(courses, "upload_course")

        uploaded_file = st.file_uploader(
            "Choose a PDF or TXT file",
            type=["pdf", "txt"],
        )

        upload_button = st.button(
            "Upload and Index Material",
            disabled=(selected_course is None or uploaded_file is None),
        )

        if upload_button:
            with st.spinner("Uploading, extracting and indexing..."):
                result = api_request(
                    "POST",
                    "/documents/upload",
                    data={"course_id": str(selected_course["id"])},
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type,
                        )
                    },
                )

            if result:
                st.success("Document uploaded and indexed successfully!")
                st.write(f"Filename: {result.get('filename', uploaded_file.name)}")
                st.write(f"Chunks created: {result.get('chunks_created', 'N/A')}")

    with documents_tab:
        st.subheader("Uploaded documents")
        selected_course = course_selector(courses, "documents_course")

        if selected_course:
            documents = api_request(
                "GET",
                f"/documents/course/{selected_course['id']}",
            )

            if isinstance(documents, list):
                if not documents:
                    st.info("No documents uploaded for this course.")

                for document in documents:
                    with st.container(border=True):
                        col1, col2 = st.columns([4, 1])

                        with col1:
                            st.write(f"📄 **{document['filename']}**")
                            st.caption(f"Document ID: {document['id']}")

                        with col2:
                            if st.button(
                                "Delete",
                                key=f"delete_document_{document['id']}",
                            ):
                                result = api_request(
                                    "DELETE",
                                    f"/documents/{document['id']}",
                                )
                                if result is not None:
                                    st.success("Document deleted successfully.")
                                    st.rerun()


# ==================================================
# STUDENT CHAT
# ==================================================

def create_new_chat():
    result = api_request(
        "POST",
        "/chat/",
        json={"title": "New Chat"},
    )
    if result and result.get("id"):
        st.session_state.active_chat_id = result["id"]
        st.rerun()


def student_dashboard():
    st.title("📚 How would you like to study today?")
    st.caption(
        "Ask questions about your uploaded university study materials. "
        "Your conversations are saved automatically."
    )

    chats = api_request("GET", "/chat/")
    if not isinstance(chats, list):
        chats = []

    chat_ids = [chat["id"] for chat in chats]
    if st.session_state.active_chat_id not in chat_ids:
        st.session_state.active_chat_id = chats[0]["id"] if chats else None

    # Chat controls are in the MAIN PAGE, so collapsing the Streamlit
    # sidebar cannot hide New Chat, chat history, or delete controls.
    history_col, conversation_col = st.columns([1.15, 3.2], gap="large")

    with history_col:
        with st.container(border=True):
            st.subheader("💬 Conversations")

            if st.button(
                "＋ New Chat",
                use_container_width=True,
                key="main_new_chat",
            ):
                create_new_chat()

            st.divider()

            if not chats:
                st.caption("Your conversations will appear here.")

            for chat in chats:
                chat_id = chat["id"]
                chat_title = chat.get("title") or "New Chat"

                title_col, delete_col = st.columns([4, 1])

                with title_col:
                    if st.button(
                        chat_title[:30],
                        key=f"open_chat_{chat_id}",
                        use_container_width=True,
                        type=(
                            "primary"
                            if st.session_state.active_chat_id == chat_id
                            else "secondary"
                        ),
                    ):
                        st.session_state.active_chat_id = chat_id
                        st.rerun()

                with delete_col:
                    if st.button(
                        "🗑",
                        key=f"delete_chat_{chat_id}",
                        help="Delete this conversation",
                    ):
                        deleted = api_request("DELETE", f"/chat/{chat_id}")
                        if deleted is not None:
                            if st.session_state.active_chat_id == chat_id:
                                st.session_state.active_chat_id = None
                            st.rerun()

    with conversation_col:
        active_chat_id = st.session_state.active_chat_id

        if active_chat_id is None:
            st.info("Start a new conversation to ask your first study question.")
            st.markdown(
                """
                ### Your study companion can help you:
                - Understand difficult concepts.
                - Explain topics step by step.
                - Find information in uploaded lecture materials.
                - Identify the source document and page of an answer.
                """
            )
        else:
            chat_data = api_request("GET", f"/chat/{active_chat_id}")

            if not isinstance(chat_data, dict):
                st.warning(
                    "Could not load this conversation. "
                    "Please select another chat."
                )
                return

            st.subheader(chat_data.get("title", "Study Conversation"))
            st.divider()

            messages = chat_data.get("messages", [])
            if not messages:
                st.markdown("### Ask your first study question")
                st.caption("I'll search across your uploaded study materials.")

            for message in messages:
                role = message.get("role", "assistant")
                if role not in ("user", "assistant"):
                    role = "assistant"

                with st.chat_message(role):
                    st.markdown(message.get("content", ""))

                    sources = message.get("sources") or []
                    if role == "assistant" and sources:
                        with st.expander(f"📚 Sources ({len(sources)})"):
                            for source in sources:
                                st.write(
                                    f"- **{source.get('filename', 'Unknown')}** "
                                    f"(Page {source.get('page', 'N/A')})"
                                )

    question = st.chat_input("Ask anything about your study materials...")

    if question and question.strip():
        question = question.strip()

        if st.session_state.active_chat_id is None:
            new_chat = api_request(
                "POST",
                "/chat/",
                json={"title": "New Chat"},
            )
            if not new_chat or not new_chat.get("id"):
                return
            st.session_state.active_chat_id = new_chat["id"]

        active_chat_id = st.session_state.active_chat_id

        with st.spinner(
            "Searching your study materials and generating an answer..."
        ):
            result = api_request(
                "POST",
                f"/chat/{active_chat_id}/messages",
                json={"content": question},
            )

        if result:
            st.rerun()


# ==================================================
# MAIN APPLICATION
# ==================================================

def main():
    # The theme and account controls are always in the main page.
    # They are not affected by the sidebar collapse/expand arrows.
    top_controls()

    if not st.session_state.user:
        authentication_page()
        return

    if st.session_state.user.get("role") == "admin":
        admin_dashboard()
    else:
        student_dashboard()


if __name__ == "__main__":
    main()

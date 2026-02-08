import streamlit as st
import requests
import time
import fitz  # PyMuPDF
import io
from datetime import datetime

BACKEND_URL = "http://localhost:8000"
HEALTH_CHECK_TIMEOUT = 3

def check_backend_health():
    """Check if FastAPI backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=HEALTH_CHECK_TIMEOUT)
        return response.status_code == 200
    except:
        return False

# Streamlit UI setup
st.set_page_config(
    page_title="💬 AI Document Assistant",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        html, body, [data-testid="stAppViewContainer"] {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            color: #e8eef7;
            font-family: 'Segoe UI', 'Inter', sans-serif;
        }
        
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
            border-right: 1px solid rgba(16, 163, 127, 0.2);
        }
        
        [data-testid="stSidebarNav"] {
            background: transparent;
        }
        
        /* Main container styling */
        [data-testid="stAppViewContainer"] > .stMain {
            padding: 0;
        }
        
        .main {
            background: transparent;
        }
        
        /* Button styling with glow effects */
        .stButton > button {
            background: linear-gradient(135deg, #10a37f 0%, #0e906f 100%);
            color: white;
            font-weight: 600;
            font-size: 16px;
            padding: 12px 24px;
            border: none;
            border-radius: 12px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 15px rgba(16, 163, 127, 0.3);
            cursor: pointer;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(16, 163, 127, 0.6);
            background: linear-gradient(135deg, #0e906f 0%, #0a6d55 100%);
        }
        
        .stButton > button:active {
            transform: translateY(0);
            box-shadow: 0 2px 10px rgba(16, 163, 127, 0.4);
        }
        
        /* Input field styling with focus glow */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {
            background-color: rgba(43, 45, 49, 0.8) !important;
            color: #e8eef7 !important;
            border: 2px solid rgba(16, 163, 127, 0.3) !important;
            border-radius: 12px !important;
            font-size: 16px !important;
            padding: 12px 16px !important;
            transition: all 0.3s ease !important;
            backdrop-filter: blur(10px);
        }
        
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus {
            border-color: #10a37f !important;
            box-shadow: 0 0 20px rgba(16, 163, 127, 0.5) !important;
            background-color: rgba(43, 45, 49, 1) !important;
        }
        
        /* Radio and selectbox styling */
        [data-testid="stRadio"] > div,
        [data-testid="stSelectbox"] > div {
            background-color: rgba(43, 45, 49, 0.6);
            border-radius: 12px;
            padding: 12px;
            border: 1px solid rgba(16, 163, 127, 0.2);
            backdrop-filter: blur(10px);
        }
        
        /* Markdown styling */
        .stMarkdown {
            color: #e8eef7;
        }
        
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
            color: #10a37f;
            font-weight: 700;
            margin-bottom: 12px;
        }
        
        /* Chat message bubbles with smooth animations */
        .chat-message {
            padding: 16px 20px;
            margin: 12px 0;
            border-radius: 16px;
            max-width: 85%;
            word-wrap: break-word;
            animation: slideIn 0.4s ease-out;
            backdrop-filter: blur(5px);
        }
        
        .user-message {
            background: linear-gradient(135deg, #10a37f 0%, #0e906f 100%);
            color: white;
            margin-left: auto;
            text-align: left;
            box-shadow: 0 4px 12px rgba(16, 163, 127, 0.3);
        }
        
        .assistant-message {
            background: linear-gradient(135deg, #2b2d31 0%, #3a3d42 100%);
            color: #e8eef7;
            margin-right: auto;
            border-left: 4px solid #10a37f;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        }
        
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        /* Loading spinner animation */
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        .loading-spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(16, 163, 127, 0.3);
            border-top: 3px solid #10a37f;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
            margin-right: 8px;
        }
        
        /* Summary section styling */
        .summary-section {
            background: linear-gradient(135deg, rgba(43, 45, 49, 0.9) 0%, rgba(58, 61, 66, 0.9) 100%);
            padding: 24px;
            border-radius: 16px;
            margin-bottom: 24px;
            border-left: 5px solid #10a37f;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(16, 163, 127, 0.2);
        }
        
        .section-title {
            color: #10a37f;
            font-size: 24px;
            font-weight: 700;
            margin-bottom: 16px;
        }
        
        .section-content {
            color: #d1d5db;
            font-size: 15px;
            line-height: 1.7;
        }
        
        /* Output area styling */
        .output-area {
            background: linear-gradient(135deg, rgba(43, 45, 49, 0.8) 0%, rgba(58, 61, 66, 0.8) 100%);
            border: 1px solid rgba(16, 163, 127, 0.3);
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 20px;
            min-height: 240px;
            backdrop-filter: blur(10px);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
            color: #d1d5db;
            overflow-y: auto;
            max-height: 600px;
        }
        
        .output-area::-webkit-scrollbar {
            width: 8px;
        }
        
        .output-area::-webkit-scrollbar-track {
            background: rgba(16, 163, 127, 0.1);
            border-radius: 10px;
        }
        
        .output-area::-webkit-scrollbar-thumb {
            background: rgba(16, 163, 127, 0.5);
            border-radius: 10px;
        }
        
        .output-area::-webkit-scrollbar-thumb:hover {
            background: rgba(16, 163, 127, 0.7);
        }
        
        /* File uploader styling */
        .file-uploader {
            background: linear-gradient(135deg, rgba(43, 45, 49, 0.6) 0%, rgba(58, 61, 66, 0.6) 100%);
            padding: 24px;
            border-radius: 16px;
            border: 2px dashed #10a37f;
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
        }
        
        .file-uploader:hover {
            border-color: #0e906f;
            background: linear-gradient(135deg, rgba(43, 45, 49, 0.8) 0%, rgba(58, 61, 66, 0.8) 100%);
        }
        
        /* Chat history item styling */
        .chat-history-item {
            padding: 12px 16px;
            margin: 8px 0;
            border-radius: 12px;
            background-color: rgba(43, 45, 49, 0.6);
            cursor: pointer;
            transition: all 0.3s ease;
            border: 1px solid rgba(16, 163, 127, 0.1);
            backdrop-filter: blur(5px);
        }
        
        .chat-history-item:hover {
            background-color: rgba(43, 45, 49, 1);
            border-color: rgba(16, 163, 127, 0.5);
            transform: translateX(4px);
            box-shadow: 0 4px 12px rgba(16, 163, 127, 0.2);
        }
        
        /* Metric styling */
        [data-testid="metric-container"] {
            background: linear-gradient(135deg, rgba(43, 45, 49, 0.8) 0%, rgba(58, 61, 66, 0.8) 100%);
            border: 1px solid rgba(16, 163, 127, 0.2);
            border-radius: 12px;
            padding: 16px;
            backdrop-filter: blur(10px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        }
        
        /* Info and success messages */
        .stInfo, .stSuccess, .stWarning, .stError {
            border-radius: 12px !important;
            border-left: 5px solid #10a37f !important;
            background-color: rgba(16, 163, 127, 0.1) !important;
            backdrop-filter: blur(10px) !important;
        }
        
        .stSuccess {
            border-left-color: #10a37f !important;
            background-color: rgba(16, 163, 127, 0.1) !important;
        }
        
        .stError {
            border-left-color: #ff6b6b !important;
            background-color: rgba(255, 107, 107, 0.1) !important;
        }
        
        .stWarning {
            border-left-color: #ffd93d !important;
            background-color: rgba(255, 217, 61, 0.1) !important;
        }
        
        /* Expander styling */
        .streamlit-expanderHeader {
            border-radius: 12px;
            background-color: rgba(43, 45, 49, 0.6) !important;
            border: 1px solid rgba(16, 163, 127, 0.2) !important;
        }
        
        .streamlit-expanderHeader:hover {
            background-color: rgba(43, 45, 49, 1) !important;
            border-color: rgba(16, 163, 127, 0.5) !important;
        }
        
        /* Footer styling */
        .footer {
            text-align: center;
            color: #10a37f;
            padding: 24px 20px;
            margin-top: 40px;
            border-top: 1px solid rgba(16, 163, 127, 0.2);
            font-size: 14px;
        }
        
        .footer-subtext {
            font-size: 12px;
            color: #6b7280;
            margin-top: 8px;
        }
        
        /* Column styling */
        [data-testid="column"] {
            gap: 12px;
        }
        
        /* Smooth transitions */
        * {
            transition: background-color 0.2s ease, border-color 0.2s ease;
        }
        
        /* Backend status indicator */
        .backend-status {
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 8px 12px;
            border-radius: 8px;
            font-size: 12px;
            margin-top: 12px;
        }
        
        .backend-online {
            background-color: rgba(16, 163, 127, 0.2);
            color: #10a37f;
            border: 1px solid rgba(16, 163, 127, 0.5);
        }
        
        .backend-offline {
            background-color: rgba(255, 107, 107, 0.2);
            color: #ff6b6b;
            border: 1px solid rgba(255, 107, 107, 0.5);
        }
        
        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            display: inline-block;
        }
        
        .status-dot-online {
            background-color: #10a37f;
            animation: pulse 2s infinite;
        }
        
        .status-dot-offline {
            background-color: #ff6b6b;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
    </style>
    
    <script>
        document.documentElement.style.scrollBehavior = 'smooth';
    </script>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'Chatbot'
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'chat_sessions' not in st.session_state:
        st.session_state.chat_sessions = {}
    if 'current_session_id' not in st.session_state:
        st.session_state.current_session_id = None
    if 'document_summary' not in st.session_state:
        st.session_state.document_summary = ""
    if 'extracted_text' not in st.session_state:
        st.session_state.extracted_text = ""
    if 'uploaded_file' not in st.session_state:
        st.session_state.uploaded_file = None
    if 'backend_online' not in st.session_state:
        st.session_state.backend_online = check_backend_health()

init_session_state()

# Sidebar
with st.sidebar:
    st.markdown("""
        <div style='text-align: center; margin-bottom: 24px;'>
            <h1 style='font-size: 24px; color: #10a37f; margin: 0;'>💬 AI Assistant</h1>
            <p style='font-size: 12px; color: #6b7280; margin: 8px 0 0 0;'>Document Intelligence</p>
        </div>
    """, unsafe_allow_html=True)
    
    backend_status = check_backend_health()
    st.session_state.backend_online = backend_status
    status_class = "backend-online" if backend_status else "backend-offline"
    status_dot_class = "status-dot-online" if backend_status else "status-dot-offline"
    status_text = "Backend Online" if backend_status else "Backend Offline"
    st.markdown(f"""
        <div class="backend-status {status_class}">
            <span class="status-dot {status_dot_class}"></span>
            {status_text}
        </div>
    """, unsafe_allow_html=True)
    
    # New Chat button
    if st.button("➕ New Chat", use_container_width=True, type="primary"):
        st.session_state.current_page = 'Chatbot'
        new_session_id = f"chat_{len(st.session_state.chat_sessions) + 1}_{datetime.now().strftime('%H%M%S')}"
        st.session_state.current_session_id = new_session_id
        st.session_state.chat_sessions[new_session_id] = []
        st.rerun()
    
    st.markdown("---")
    
    # Page navigation
    st.markdown("<h3 style='color: #10a37f; margin: 16px 0 12px 0;'>Navigation</h3>", unsafe_allow_html=True)
    page = st.radio(
        "Select Page:",
        ["Chatbot", "Summarizer"],
        key="page_navigation",
        label_visibility="collapsed"
    )
    st.session_state.current_page = page
    
    st.markdown("---")
    
    # Chat History
    st.markdown("<h3 style='color: #10a37f; margin: 16px 0 12px 0;'>Recent Chats</h3>", unsafe_allow_html=True)
    
    if st.session_state.chat_sessions:
        for session_id, messages in list(st.session_state.chat_sessions.items())[-5:]:
            preview = "New Chat"
            if messages:
                for msg in messages:
                    if msg['role'] == 'user':
                        preview = msg['content'][:40] + "..." if len(msg['content']) > 40 else msg['content']
                        break
            
            session_time = session_id.split('_')[-1] if '_' in session_id else session_id
            formatted_time = f"{session_time[:2]}:{session_time[2:4]}" if len(session_time) == 4 else session_time
            
            if st.button(f"📝 {formatted_time}\n{preview}", key=f"session_{session_id}", use_container_width=True):
                st.session_state.current_page = 'Chatbot'
                st.session_state.current_session_id = session_id
                st.rerun()
    else:
        st.info("💭 No chat history yet. Start a new conversation!")

# Main content area
def show_summarizer():
    st.markdown("""
        <div style='margin-bottom: 32px;'>
            <h1 style='color: #10a37f; font-size: 32px; margin: 0 0 8px 0;'>📄 AI Document Summarizer</h1>
            <p style='color: #9ca3af; font-size: 16px; margin: 0;'>Upload and intelligently summarize documents with AI-powered efficiency</p>
        </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.backend_online:
        st.error("⚠️ Backend is offline. Summarization features are unavailable. Please ensure FastAPI backend is running on http://localhost:8000")
        return
    
    # File uploader section
    col_upload, col_url = st.columns(2, gap="medium")
    
    with col_upload:
        st.markdown("<h3 style='color: #10a37f;'>📁 Upload Document</h3>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['pdf', 'txt'],
            help="Upload a PDF or TXT file to summarize"
        )
    
    with col_url:
        st.markdown("<h3 style='color: #10a37f;'>🔗 ArXiv URL</h3>", unsafe_allow_html=True)
        pdf_url = st.text_input(
            "Enter ArXiv PDF URL:",
            placeholder="https://arxiv.org/pdf/2401.02385.pdf"
        )
    
    # Process uploaded file
    if uploaded_file is not None:
        col1, col2, col3 = st.columns(3, gap="small")
        with col1:
            st.metric("📄 File", uploaded_file.name[:20] + "..." if len(uploaded_file.name) > 20 else uploaded_file.name)
        with col2:
            st.metric("📊 Type", uploaded_file.type.split('/')[-1].upper())
        with col3:
            st.metric("💾 Size", f"{uploaded_file.size / 1024:.1f} KB")
        
        if st.button("🚀 Summarize Uploaded File", type="primary", use_container_width=True, key="summarize_uploaded"):
            with st.spinner("⏳ Processing uploaded file..."):
                try:
                    if uploaded_file.type == "application/pdf":
                        pdf_bytes = uploaded_file.read()
                        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
                        text = "\n".join([page.get_text("text") for page in doc])
                        doc.close()
                    elif uploaded_file.type == "text/plain":
                        text = uploaded_file.read().decode('utf-8')
                    else:
                        st.error("❌ Unsupported file type")
                        return
                    
                    if text:
                        response = requests.post(
                            f"{BACKEND_URL}/summarize_text/",
                            json={"text": text},
                            timeout=3600
                        )
                        
                        if response.status_code == 200:
                            data = response.json()
                            if "error" not in data:
                                summary = data.get("summary", "No summary generated.")
                                st.session_state.document_summary = summary
                                st.session_state.extracted_text = summary
                                st.session_state.uploaded_file = uploaded_file.name
                                st.success("✅ Summary generated successfully!")
                            else:
                                st.error(f"❌ Backend error: {data['error']}")
                        else:
                            st.error(f"❌ Backend error (Status {response.status_code}). Please try again.")
                    else:
                        st.error("❌ No text could be extracted from the file.")
                except requests.exceptions.Timeout:
                    st.error("❌ Request timed out. The document may be too large. Please try a smaller file.")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to backend. Ensure FastAPI is running on http://localhost:8000")
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
    
    # Process ArXiv URL
    if pdf_url:
        if st.button("🚀 Summarize ArXiv PDF", type="primary", use_container_width=True, key="summarize_arxiv"):
            with st.spinner("⏳ Processing ArXiv PDF..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/summarize_arxiv/",
                        json={"url": pdf_url},
                        timeout=3600
                    )

                    if response.status_code == 200:
                        data = response.json()
                        if "error" not in data:
                            summary = data.get("summary", "No summary generated.")
                            st.session_state.document_summary = summary
                            st.session_state.extracted_text = summary
                            st.session_state.uploaded_file = f"ArXiv: {pdf_url.split('/')[-1]}"
                            st.success("✅ Summary generated successfully!")
                        else:
                            st.error(f"❌ Backend error: {data['error']}")
                    else:
                        st.error(f"❌ Backend error (Status {response.status_code}). Please check the URL.")
                except requests.exceptions.Timeout:
                    st.error("❌ Request timed out. The PDF may be too large or the download is slow.")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to backend. Ensure FastAPI is running on http://localhost:8000")
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
    
    # Display existing summary
    if st.session_state.document_summary:
        st.markdown("---")
        st.markdown("<h3 style='color: #10a37f;'>📋 Generated Summary</h3>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="output-area">
            {st.session_state.document_summary}
        </div>
        """, unsafe_allow_html=True)
        
        col_download, col_clear = st.columns(2, gap="small")
        with col_download:
            st.download_button(
                "⬇️ Download Summary",
                st.session_state.document_summary,
                file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown",
                use_container_width=True
            )
        with col_clear:
            if st.button("🗑️ Clear Summary", use_container_width=True):
                st.session_state.document_summary = ""
                st.session_state.extracted_text = ""
                st.session_state.uploaded_file = None
                st.rerun()

def show_chatbot():
    st.markdown("""
        <div style='margin-bottom: 24px;'>
            <h1 style='color: #10a37f; font-size: 32px; margin: 0;'>💬 AI Chatbot</h1>
        </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.backend_online:
        st.error("⚠️ Backend is offline. Chat features are unavailable. Please ensure FastAPI backend is running on http://localhost:8000")
        return
    
    # Status indicator
    if st.session_state.document_summary:
        st.success("🔍 **Context-Aware Mode**: Using your document summary as context")
    else:
        st.info("🤖 **General Mode**: Summarize a document for context-aware responses")
    
    # Initialize current session
    if st.session_state.current_session_id is None:
        st.session_state.current_session_id = f"chat_{datetime.now().strftime('%H%M%S')}"
        st.session_state.chat_sessions[st.session_state.current_session_id] = []
    
    current_messages = st.session_state.chat_sessions.get(st.session_state.current_session_id, [])
    
    # Chat container with scroll space
    st.markdown("<div style='height: 400px; overflow-y: auto;' id='chat-container'>", unsafe_allow_html=True)
    
    for message in current_messages:
        if message['role'] == 'user':
            st.markdown(f"""
            <div class="chat-message user-message">
                <strong>You:</strong><br>{message['content']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-message assistant-message">
                <strong>🤖 Assistant:</strong><br>{message['content']}
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Chat input
    with st.form(key="chat_form", clear_on_submit=True):
        col1, col2 = st.columns([5, 1], gap="small")
        
        with col1:
            user_input = st.text_input(
                "Message",
                placeholder="Ask me anything...",
                label_visibility="collapsed"
            )
        
        with col2:
            send_button = st.form_submit_button("Send", type="primary", use_container_width=True)
        
        if send_button and user_input.strip():
            user_message = user_input.strip()
            current_messages.append({
                'role': 'user',
                'content': user_message,
                'timestamp': datetime.now()
            })
            
            with st.spinner("🤔 Thinking..."):
                try:
                    if st.session_state.document_summary:
                        response = requests.post(
                            f"{BACKEND_URL}/chat_with_summary/",
                            json={
                                "context": st.session_state.document_summary,
                                "query": user_message,
                            },
                            timeout=120,
                        )
                    else:
                        response = requests.post(
                            f"{BACKEND_URL}/chat/",
                            json={
                                "context": "You are a helpful AI assistant.",
                                "query": user_message,
                            },
                            timeout=120,
                        )
                    
                    if response.status_code == 200:
                        data = response.json()
                        ai_response = data.get("answer", "❌ Unexpected response format from backend.")
                    else:
                        ai_response = f"❌ Backend error (Status {response.status_code}). Please try again."
                except requests.exceptions.Timeout:
                    ai_response = "⚠️ Request timed out. Please try again."
                except requests.exceptions.ConnectionError:
                    ai_response = "❌ Cannot connect to backend. Ensure FastAPI is running."
                except Exception as e:
                    ai_response = f"⚠️ An error occurred: {str(e)}"
            
            current_messages.append({
                'role': 'assistant',
                'content': ai_response,
                'timestamp': datetime.now()
            })
            
            st.session_state.chat_sessions[st.session_state.current_session_id] = current_messages
            st.rerun()
    
    # Clear chat and view summary
    col_clear, col_view = st.columns(2, gap="small")
    with col_clear:
        if current_messages and st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_sessions[st.session_state.current_session_id] = []
            st.rerun()
    
    with col_view:
        if st.session_state.document_summary and st.button("📋 View Summary", use_container_width=True):
            with st.expander("Document Summary", expanded=True):
                st.markdown(f"""
                <div class="output-area">
                    {st.session_state.document_summary}
                </div>
                """, unsafe_allow_html=True)

# Main logic
if st.session_state.current_page == 'Chatbot':
    show_chatbot()
elif st.session_state.current_page == 'Summarizer':
    show_summarizer()

# Footer
st.markdown("""
<div style='text-align: center; margin-top: 48px; padding: 24px 0; border-top: 1px solid rgba(16, 163, 127, 0.2);'>
    <p style='color: #10a37f; font-size: 14px; margin: 0;'>💬 AI Document Assistant • Built with Streamlit + FastAPI</p>
    <p style='color: #6b7280; font-size: 12px; margin: 8px 0 0 0;'>Processing powered by Local AI • Fast & Private</p>
</div>
""", unsafe_allow_html=True)

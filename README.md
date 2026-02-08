# AI Document Assistant

A powerful, ChatGPT-like document summarization and chat application built with **FastAPI** (Backend) and **Streamlit** (Frontend). It uses **Ollama** with the **Gemma 3** model for secure, local, and private document processing.

## 🚀 Features

- **📄 Document Summarization**: Upload PDF or TXT files for instant, AI-powered summaries.
- **🔗 ArXiv Integration**: Summarize research papers directly from ArXiv URLs.
- **💬 AI Chatbot**: Chat with your documents contextually or use it as a general AI assistant.
- **⚡ Local Processing**: Runs entirely on your machine using Ollama, ensuring data privacy.
- **🎨 Modern UI**: A sleek, dark-themed interface inspired by ChatGPT.

## 🛠️ Prerequisites

Before running the application, ensure you have the following installed:

1.  **Python 3.8+**: [Download Python](https://www.python.org/downloads/)
2.  **Ollama**: [Download Ollama](https://ollama.ai)

## 📦 Installation

1.  **Clone the repository** (or download the files).
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Pull the AI Model**:
    The application uses `gemma3:4b`. Run this command in your terminal:
    ```bash
    ollama pull gemma3:4b
    ```


### The Easy Way (Windows)
Double-click the `run_app.bat` file. This script will:
1.  Start the FastAPI backend in a new window.
2.  Launch the Streamlit frontend in your default browser.


## 📚 API Endpoints

- `GET /health`: Check backend status.
- `POST /summarize_text/`: Summarize uploaded text content.
- `POST /summarize_arxiv/`: download and summarize an ArXiv PDF.
- `POST /chat/`: General chat endpoint.
- `POST /chat_with_summary/`: Chat using document summary as context.

## 🏗️ Architecture

- **Backend**: FastAPI (Python) handling API requests, PDF text extraction, and communication with Ollama.
- **Frontend**: Streamlit (Python) providing the interactive user interface.
- **AI Engine**: Ollama running the Gemma 3 model locally.

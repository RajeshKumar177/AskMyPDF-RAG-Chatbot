# AskMyPDF - RAG Chatbot

An AI chatbot that lets you upload a PDF and chat with it. Ask questions and get answers directly from your document using Retrieval-Augmented Generation (RAG).

## Features
- Upload and read PDF documents
- Splits PDF text into chunks for better search
- Creates embeddings using Sentence Transformers
- Stores and searches vectors using ChromaDB
- Answers questions using an LLM (Groq / Google Gemini)
- Simple and clean Streamlit interface

## Tech Stack
- Python
- Streamlit
- LangChain
- ChromaDB
- Sentence Transformers
- Groq API / Google Gemini API
- PyPDF

## How It Works
1. User uploads a PDF
2. Text is extracted and split into small chunks
3. Chunks are converted into embeddings
4. Embeddings are stored in ChromaDB
5. When a question is asked, relevant chunks are retrieved
6. The LLM generates an answer using those chunks



<a href="#readme"><img src="./Screenshot%202026-12-18%20112608.png" width="100%" alt="RAG screenshot" /></a>
</div>


## Setup

Clone the repository:

    git clone https://github.com/KishoreRajesh23/AskMyPDF-RAG-Chatbot.git
    cd AskMyPDF-RAG-Chatbot

Install dependencies:

    pip install -r requirements.txt

Create a .env file and add your API key:

    GROQ_API_KEY=your_groq_api_key_here
    GOOGLE_API_KEY=your_google_api_key_here

Run the app:

    streamlit run app.py

## Author
Rajesh kumar

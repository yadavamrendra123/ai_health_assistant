# AI Health Assistant - Medical Report Analyzer

A production-grade application that uses Retrieval-Augmented Generation (RAG) to analyze medical reports and provide AI-powered insights, precautions, and food recommendations. Features both a web UI (Streamlit) and REST API (FastAPI) for flexible deployment.

## Architecture

```
┌─────────────────┐
│   Streamlit UI  │
│  (app.py)       │
│                 │
│ • File Upload   │
│ • Text Display  │
│ • Analysis Button│
└─────────┬───────┘
          │
          ▼
┌─────────────────┐     ┌─────────────────┐
│ Text Extraction │     │   RAG System    │
│ (text_extraction│────▶│   (rag.py)      │
│     .py)        │     │                 │
│                 │     │ • Knowledge Base│
│ • PDF/DOCX/TXT  │     │ • Embeddings    │
│ • MD Support    │     │ • Vector Store  │
│ • PyPDF2/python-│     │ • Retrieval     │
│   docx          │     │ • Generation    │
└─────────────────┘     └─────────┬───────┘
                                  │
                                  ▼
                       ┌─────────────────┐
                       │   BioGPT-Large  │
                       │  (Local Model)  │
                       │                 │
                       │ • Text Generation│
                       │ • Medical Analysis│
                       └─────────────────┘
```

## Features

- **Multi-format Support**: Upload PDF, DOCX, TXT, or MD files
- **Text Extraction**: Automatic text extraction from various document formats
- **RAG System**: Retrieval-Augmented Generation using medical knowledge base
- **Local AI**: Uses BioGPT-large model locally for privacy
- **Medical Insights**: Provides condition analysis, precautions, and dietary recommendations
- **User Authentication**: Secure login system with session management
- **Analysis History**: Persistent storage of all analyses with database
- **REST API**: FastAPI-based API for programmatic access
- **Production Ready**: Docker deployment, logging, error handling, and testing
- **Security**: Input validation, file size limits, and authentication

## Installation

### Local Development

1. Clone the repository
2. Create virtual environment: `python -m venv venv`
3. Activate venv: `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env` and configure environment variables
6. Run the web UI: `streamlit run app.py`
7. Run the API: `python api.py`

### Docker Deployment

1. Build and run with Docker Compose:
   ```bash
   docker-compose up --build
   ```

2. Access the application:
   - Web UI: http://localhost:8501
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Production Deployment

1. Update `.env` with production settings
2. Use a production WSGI server for FastAPI (e.g., Gunicorn)
3. Set up reverse proxy (nginx)
4. Configure SSL certificates
5. Set up monitoring and logging

## Dependencies

- streamlit: Web interface
- langchain: RAG framework
- transformers: BioGPT model
- sentence-transformers: Embeddings
- faiss-cpu: Vector storage
- PyPDF2: PDF text extraction
- python-docx: DOCX text extraction
- sacremoses: Tokenizer dependency

## Step-by-Step Workflow

### 1. File Upload & Text Extraction
- User uploads medical report (PDF, DOCX, TXT, or MD)
- File temporarily saved with correct extension
- Text extracted using format-specific libraries

### 2. RAG System Setup (Cached)
- Knowledge base loaded from `data/medical_kb.txt`
- Text split into chunks with overlap
- Embeddings generated using sentence transformers
- Vectors stored in FAISS for fast retrieval

### 3. Document Retrieval
- Medical report used as query for similarity search
- Top 3 relevant documents retrieved from knowledge base
- Context truncated to fit model constraints

### 4. Analysis Generation
- Prompt constructed with report and retrieved context
- BioGPT-large generates medical insights
- Output includes condition analysis and recommendations

### 5. Result Display
- Extracted text preview shown
- AI analysis displayed on button click
- Temporary files cleaned up

## Knowledge Base

The system uses a medical knowledge base (`data/medical_kb.txt`) containing information on:
- Diabetes management
- Hypertension
- Heart disease
- Cancer prevention
- Allergies
- Mental health
- General health tips

## Usage

### Web Interface

1. Start the application: `streamlit run app.py`
2. Log in with your credentials
3. Upload a medical report file
4. Review extracted text
5. Click "Analyze Report" for AI insights
6. View analysis results and history

### API Usage

#### Analyze a Report
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Authorization: Basic <base64-encoded-credentials>" \
  -F "file=@medical_report.pdf"
```

#### Get Analysis History
```bash
curl -X GET "http://localhost:8000/history" \
  -H "Authorization: Basic <base64-encoded-credentials>"
```

#### API Documentation
Visit `http://localhost:8000/docs` for interactive API documentation.

## Testing

Run the test suite:
```bash
pytest
```

## Privacy & Security

- All processing done locally
- No data sent to external servers
- Medical reports remain on device
- Uses open-source models for transparency
- User authentication and session management
- Input validation and file size limits
- Secure password hashing

## Future Enhancements

- Support for more file formats
- Integration with medical APIs
- Enhanced knowledge base
- Multi-language support
- Advanced medical imaging analysis
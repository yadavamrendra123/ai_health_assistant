from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import secrets
from utils.text_extraction import extract_text_from_file
from utils.rag import setup_rag, query_rag
from models import Analysis, get_db
from config import Config
import logging
import os
import tempfile

app = FastAPI(title=Config.APP_NAME, version=Config.APP_VERSION)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBasic()

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    if Config.AUTH_ENABLED:
        correct_username = secrets.compare_digest(credentials.username, Config.ADMIN_USERNAME)
        correct_password = secrets.compare_digest(credentials.password, Config.ADMIN_PASSWORD)
        if not (correct_username and correct_password):
            raise HTTPException(
                status_code=401,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Basic"},
            )
    return credentials.username

# Cache RAG system
qa_chain = None

@app.on_event("startup")
async def startup_event():
    global qa_chain
    try:
        Config.validate_config()
        qa_chain = setup_rag()
        logging.info("RAG system initialized")
    except Exception as e:
        logging.error(f"Failed to initialize RAG system: {e}")
        raise

@app.get("/")
async def root():
    return {"message": f"{Config.APP_NAME} API v{Config.APP_VERSION}"}

@app.post("/analyze")
async def analyze_report(
    file: UploadFile = File(...),
    username: str = Depends(authenticate)
):
    # Validate file type
    if file.filename.split('.')[-1].lower() not in Config.ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type. Allowed: {Config.ALLOWED_EXTENSIONS}")

    # Validate file size
    file_content = await file.read()
    if len(file_content) > Config.MAX_FILE_SIZE:
        raise HTTPException(400, f"File too large. Max size: {Config.MAX_FILE_SIZE} bytes")

    # Save temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.filename.split('.')[-1]}") as temp_file:
        temp_file.write(file_content)
        temp_path = temp_file.name

    try:
        # Extract text
        report_text = extract_text_from_file(temp_path)

        # Analyze
        result = query_rag(qa_chain, report_text)

        # Save to database
        db = get_db()
        analysis = Analysis(
            filename=file.filename,
            extracted_text=report_text,
            analysis_result=result
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        db.close()

        return {
            "id": analysis.id,
            "filename": file.filename,
            "extracted_text_preview": report_text[:500],
            "analysis": result,
            "created_at": analysis.created_at
        }

    except Exception as e:
        logging.error(f"Error processing file {file.filename}: {str(e)}")
        raise HTTPException(500, "Error processing file")
    finally:
        os.unlink(temp_path)

@app.get("/history")
async def get_history(
    username: str = Depends(authenticate),
    limit: int = 10
):
    db = get_db()
    try:
        analyses = db.query(Analysis).order_by(Analysis.created_at.desc()).limit(limit).all()
        return [
            {
                "id": a.id,
                "filename": a.filename,
                "created_at": a.created_at,
                "analysis_preview": a.analysis_result[:200]
            }
            for a in analyses
        ]
    finally:
        db.close()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
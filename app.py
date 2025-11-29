import streamlit as st
from utils.text_extraction import extract_text_from_file
from utils.rag import setup_rag, query_rag
import os
from config import Config
import logging
import streamlit_authenticator as stauth
import bcrypt
from models import Analysis, get_db

# Validate configuration on startup
try:
    Config.validate_config()
except Exception as e:
    st.error(f"Configuration error: {e}")
    st.stop()

# Set up logging
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL), filename=Config.LOG_FILE,
                    format='%(asctime)s - %(levelname)s - %(message)s')

# Authentication setup
if Config.AUTH_ENABLED:
    # Hash the password if it's not already hashed
    if not Config.ADMIN_PASSWORD.startswith('$2b$'):
        Config.ADMIN_PASSWORD = bcrypt.hashpw(Config.ADMIN_PASSWORD.encode(), bcrypt.gensalt()).decode()

    authenticator = stauth.Authenticate(
        {'usernames': {Config.ADMIN_USERNAME: {'name': 'Administrator', 'password': Config.ADMIN_PASSWORD}}},
        'health_assistant_cookie',
        'health_assistant_key',
        cookie_expiry_days=30
    )

    name, authentication_status, username = authenticator.login('Login', 'main')

    if authentication_status == False:
        st.error('Username/password is incorrect')
        st.stop()
    elif authentication_status == None:
        st.warning('Please enter your username and password')
        st.stop()

    authenticator.logout('Logout', 'sidebar')
    st.sidebar.title(f"Welcome {name}")
else:
    st.sidebar.title("AI Health Assistant")

st.title(f"{Config.APP_NAME} v{Config.APP_VERSION}")
st.write("Upload your medical report to get AI-powered analysis, precautions, and food recommendations.")

@st.cache_resource
def get_qa_chain():
    return setup_rag()

qa_chain = get_qa_chain()

uploaded_file = st.file_uploader("Choose a file (PDF, DOCX, TXT, MD)", type=Config.ALLOWED_EXTENSIONS)

if uploaded_file is not None:
    # Validate file size
    if uploaded_file.size > Config.MAX_FILE_SIZE:
        st.error(f"File size exceeds maximum allowed size of {Config.MAX_FILE_SIZE / (1024*1024):.1f} MB")
        st.stop()

    # Validate file extension
    file_extension = os.path.splitext(uploaded_file.name)[1].lower()
    if file_extension[1:] not in Config.ALLOWED_EXTENSIONS:
        st.error(f"Unsupported file type. Allowed types: {', '.join(Config.ALLOWED_EXTENSIONS)}")
        st.stop()

    # Save uploaded file temporarily with correct extension
    temp_path = f"temp_uploaded_file{file_extension}"
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    try:
        # Extract text
        report_text = extract_text_from_file(temp_path)
        st.subheader("Extracted Report Text (Preview)")
        st.text_area("Report Content", report_text[:1000], height=200)

        # Analyze with RAG
        if st.button("Analyze Report"):
            with st.spinner("Analyzing..."):
                result = query_rag(qa_chain, report_text)
            st.subheader("AI Analysis")
            st.write(result)
            logging.info(f"Analysis completed for file: {uploaded_file.name}")

            # Save to database
            db = get_db()
            try:
                analysis = Analysis(
                    filename=uploaded_file.name,
                    extracted_text=report_text,
                    analysis_result=result
                )
                db.add(analysis)
                db.commit()
                st.success("Analysis saved to history")
                logging.info(f"Analysis saved to database for file: {uploaded_file.name}")
            except Exception as e:
                db.rollback()
                st.warning("Analysis completed but could not save to history")
                logging.error(f"Failed to save analysis to database: {str(e)}")
            finally:
                db.close()

    except Exception as e:
        error_msg = f"Error processing file {uploaded_file.name}: {str(e)}"
        st.error(error_msg)
        logging.error(error_msg)
    finally:
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)

st.write("Note: This is for informational purposes only. Consult a healthcare professional for medical advice.")

# Analysis History
st.header("Analysis History")
db = get_db()
try:
    analyses = db.query(Analysis).order_by(Analysis.created_at.desc()).limit(10).all()
    if analyses:
        for analysis in analyses:
            with st.expander(f"{analysis.filename} - {analysis.created_at.strftime('%Y-%m-%d %H:%M')}"):
                st.subheader("Extracted Text Preview")
                st.text_area("Text", analysis.extracted_text[:500] + "..." if len(analysis.extracted_text) > 500 else analysis.extracted_text, height=150, key=f"text_{analysis.id}")
                st.subheader("Analysis Result")
                st.write(analysis.analysis_result)
    else:
        st.info("No analysis history available")
except Exception as e:
    st.error("Could not load analysis history")
    logging.error(f"Error loading analysis history: {str(e)}")
finally:
    db.close()
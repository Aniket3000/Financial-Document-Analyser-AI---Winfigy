from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid
from database import get_users_collection, connect_to_mongo, close_mongo_connection, get_fs_bucket, get_db
from auth import get_password_hash, verify_password, create_access_token, get_current_user
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends, status
from datetime import timedelta
from auth import ACCESS_TOKEN_EXPIRE_MINUTES
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from bson.objectid import ObjectId
import datetime
import logging
from utils import run_analysis_and_clean, create_pdf_from_string

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__.upper())

# CORS settings
origins = [
    "http://localhost:5173",
    "http://localhost:8000",
]

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    await connect_to_mongo()
    yield
    # Shutdown logic
    await close_mongo_connection()

app = FastAPI(title="Financial Document Analyzer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods
    allow_headers=["*"],  # Allows all headers
)

@app.get("/")
async def root():
    """Health check endpoint

    Returns:
        dict: A dictionary containing:
            - message (str): Running/not.
    """
    return {"message": "Financial Document Analyzer API is running"}

# Signup
@app.post("/signup")
async def signup(username: str = Form(...), email: str = Form(...), password: str = Form(...)):
    """
    Register a new user.
    - **username**: Chosen username (string)
    - **email**: Unique email address
    - **password**: Raw password (will be hashed)

    Returns:
    - Success message if user is created
    - 400 if email already exists
    """
    users_collection = await get_users_collection()
    user_exists = await users_collection.find_one({"email": email})
    if user_exists:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = get_password_hash(password)
    user = {"username": username, "email": email, "hashed_password": hashed_password}
    await users_collection.insert_one(user)
    return {"message": "User created successfully"}

# Login
@app.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Authenticate a user and return a JWT access token.

    This endpoint validates the provided username and password
    against the database. If authentication succeeds, a JWT token
    is generated and returned. The client should include this token
    in the `Authorization: Bearer <token>` header for accessing
    protected routes.

    Args:
        form_data (OAuth2PasswordRequestForm):
            Contains `username` and `password` fields submitted by the client.

    Returns:
        dict: A dictionary containing:
            - access_token (str): The signed JWT token.
            - token_type (str): The token type, usually "bearer".

    Raises:
        HTTPException 401:
            If the username or password is invalid.
    """
    users_collection = await get_users_collection()
    user = await users_collection.find_one({"username": form_data.username})
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token_expires = timedelta(minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES))
    access_token = create_access_token(data={"sub": user["username"]}, expires_delta=access_token_expires)

    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/analyze_and_upload")
async def analyze_and_upload(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
    current_user: dict = Depends(get_current_user)
):
    """
    Upload a financial document, analyze it, and save results.

    This endpoint uploads the given file to **MongoDB GridFS**, runs the
    analysis pipeline (Crew/LLM), and stores both the file reference and
    generated analysis in the `analyzed_documents` collection.

    Args:
        file (UploadFile):
            Financial document file (PDF or similar) to upload and analyze.
        query (str, optional):
            Instruction for the analysis. Defaults to a generic financial insights query.
        current_user (dict):
            The authenticated user making the request.

    Returns:
        dict: A dictionary with:
            - status (str): "success"
            - analysis_id (str): The MongoDB ID of the saved analysis entry.
            - report_summary (str): The generated LLM analysis text.

    Raises:
        HTTPException 400: If a file with the same name already exists for the user.
        HTTPException 500: If file upload or analysis fails.
    """
    fs = await get_fs_bucket()
    if fs is None:
        raise HTTPException(status_code=500, detail="Could not connect to GridFS bucket")
    temp_path = None

    if file.filename is None:
        raise HTTPException(status_code=400, detail="Filename not present in the request")

    try:
        db = await get_db()
        
        # Before uploading, check whether a file with the same name already exists
        existing_file = await db["analyzed_documents"].find_one(
            {
                "original_filename": file.filename, 
                "user_id": ObjectId(current_user["_id"])
             })
        
        if existing_file:
            raise HTTPException(status_code=400, detail="A file with this name has already been analyzed with the current user.")
        # Upload file to GridFS
        
        file_id = await fs.upload_from_stream(file.filename, file.file)

        # Reset file pointer to re-read content for analysis
        file.file.seek(0)
        content = await file.read()

        # Save temporarily for agents
        temp_id = str(uuid.uuid4())
        temp_path = f"data/temp_{temp_id}.pdf"
        os.makedirs("data", exist_ok=True)
        with open(temp_path, "wb") as f:
            f.write(content)

        # Fallback query
        if not query:
            query = "Analyze this financial document for investment insights"

        # Run crew with query + file path
        llm_analysis = await run_analysis_and_clean(query=query.strip(), file_path=temp_path)

        analysis_entry = {
            "user_id": ObjectId(current_user["_id"]),
            "original_filename": file.filename,
            "gridfs_file_id": file_id,
            "analysis_report": llm_analysis,
            "created_at": datetime.datetime.utcnow()
        }
        await db["analyzed_documents"].insert_one(analysis_entry)
        return {
            "status": "success",
            "analysis_id": str(analysis_entry["_id"]),
            "report_summary": llm_analysis
        }

    except Exception as e:
        logger.error(f"Error during file analysis: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error analyzing file: {str(e)}")

@app.get("/user/documents/")
async def get_user_documents(current_user: dict = Depends(get_current_user)):
    """
    Retrieve all analyzed documents for the logged-in user.

    Fetches metadata and reports of all documents the user has uploaded
    and analyzed, including references to the GridFS-stored files.

    Args:
        current_user (dict):
            The authenticated user.

    Returns:
        list[dict]: A list of documents with:
            - id (str): Analysis entry ID.
            - filename (str): Original uploaded file name.
            - analysis_report (str): Generated analysis text.
            - gridfs_file_id (str): The GridFS ID of the stored file.
            - uploaded_at (datetime): Upload timestamp.

    Raises:
        HTTPException 500: If database query fails.
    """

    db = await get_db()
    documents = db["analyzed_documents"].find({"user_id": ObjectId(current_user["_id"])})
    # You will need a way to serialize the data, including ObjectIds
    document_list = [
        {
            "id": str(doc["_id"]),
            "filename": doc["original_filename"],
            "analysis_report": doc["analysis_report"],
            "gridfs_file_id": str(doc["gridfs_file_id"]),
            "uploaded_at": doc["created_at"]
        }
        async for doc in documents
    ]
    return document_list

@app.get("/get_report/{analysis_id}")
async def get_report_by_analysis_id(analysis_id: str, current_user: dict = Depends(get_current_user)):
    """
    Fetch a specific analysis report by ID.

    Args:
        analysis_id (str):
            The MongoDB ID of the analysis entry.
        current_user (dict):
            The authenticated user.

    Returns:
        dict: The analysis report text.

    Raises:
        HTTPException 404: If no report exists for the given ID and user.
    """

    db = await get_db()
    analysis_entry = await db["analyzed_documents"].find_one({
        "_id": ObjectId(analysis_id),
        "user_id": ObjectId(current_user["_id"])
    })
    if not analysis_entry:
        raise HTTPException(status_code=404, detail="Analysis report not found.")

    return {
        "analysis_report": analysis_entry.get("analysis_report")
    }

@app.get("/download_report_as_pdf/{analysis_id}")
async def download_analysis_report_as_pdf(analysis_id: str, current_user: dict = Depends(get_current_user)):
    """
    Download an analysis report as a PDF.

    Retrieves the stored report text for the given analysis ID and generates
    a PDF file dynamically, streamed back to the client.

    Args:
        analysis_id (str):
            The MongoDB ID of the analysis entry.
        current_user (dict):
            The authenticated user.

    Returns:
        StreamingResponse: PDF file with content-disposition header for download.

    Raises:
        HTTPException 404: If the analysis report does not exist for this user.
    """
    db = await get_db()
    analysis_entry = await db["analyzed_documents"].find_one({
        "_id": ObjectId(analysis_id),
        "user_id": ObjectId(current_user["_id"])
    })
    if not analysis_entry:
        raise HTTPException(status_code=404, detail="Analysis report not found.")

    report_content = analysis_entry.get("analysis_report", "No report content found.")
    
    pdf_buffer = create_pdf_from_string(report_content)
    
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=\"report_{analysis_id}.pdf\""}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
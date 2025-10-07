"""
FastAPI Web Application for Document Similarity Calculator
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
import json
from datetime import datetime

from similarity_calculator import DocumentSimilarityCalculator, SimilarityConfig, SAMPLE_DOCUMENTS

# Initialize FastAPI app
app = FastAPI(
    title="Document Similarity Calculator",
    description="Modern AI-powered document similarity calculator",
    version="2.0.0"
)

# Setup templates and static files
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize calculator
calculator = DocumentSimilarityCalculator()
calculator.setup_database()

# Pydantic models
class DocumentInput(BaseModel):
    title: str
    content: str

class ComparisonRequest(BaseModel):
    doc1: str
    doc2: str
    method: str = "sentence_transformer"

class BatchComparisonRequest(BaseModel):
    documents: List[str]
    method: str = "sentence_transformer"

class ClusteringRequest(BaseModel):
    documents: List[str]
    n_clusters: Optional[int] = None
    method: str = "sentence_transformer"

# Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page with modern UI"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/documents")
async def add_document(document: DocumentInput):
    """Add a new document to the database"""
    try:
        doc_id = calculator.add_document(document.title, document.content)
        return {"id": doc_id, "message": "Document added successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents")
async def get_documents():
    """Get all documents from database"""
    try:
        documents = calculator.get_all_documents()
        return [
            {
                "id": doc.id,
                "title": doc.title,
                "content": doc.content,
                "created_at": doc.created_at.isoformat()
            }
            for doc in documents
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/compare")
async def compare_documents(request: ComparisonRequest):
    """Compare two documents"""
    try:
        similarity_score = calculator.compare_two_documents(
            request.doc1, request.doc2, request.method
        )
        return {
            "similarity_score": similarity_score,
            "method": request.method,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/batch-compare")
async def batch_compare_documents(request: BatchComparisonRequest):
    """Compare multiple documents"""
    try:
        results = calculator.batch_compare_documents(
            request.documents, request.method
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/cluster")
async def cluster_documents(request: ClusteringRequest):
    """Cluster documents by similarity"""
    try:
        results = calculator.cluster_documents(
            request.documents, request.n_clusters, request.method
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    """Upload multiple text files"""
    try:
        uploaded_docs = []
        for file in files:
            if file.content_type == "text/plain":
                content = await file.read()
                text_content = content.decode("utf-8")
                doc_id = calculator.add_document(file.filename, text_content)
                uploaded_docs.append({
                    "filename": file.filename,
                    "id": doc_id,
                    "size": len(text_content)
                })
        return {"uploaded_documents": uploaded_docs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/initialize-sample-data")
async def initialize_sample_data():
    """Initialize database with sample documents"""
    try:
        # Clear existing documents
        session = calculator.Session()
        session.query(calculator.Document).delete()
        session.commit()
        session.close()
        
        # Add sample documents
        doc_ids = []
        for i, doc in enumerate(SAMPLE_DOCUMENTS):
            doc_id = calculator.add_document(f"Sample Document {i+1}", doc)
            doc_ids.append(doc_id)
        
        return {
            "message": f"Initialized with {len(doc_ids)} sample documents",
            "document_ids": doc_ids
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

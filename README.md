# Document Similarity Calculator

A modern, AI-powered document similarity calculator that uses state-of-the-art NLP techniques including sentence transformers, TF-IDF, and cosine similarity to measure document similarity.

## Features

- **Multiple Similarity Methods**: TF-IDF + Cosine Similarity, Sentence Transformers, Universal Sentence Encoder
- **Web Interface**: Modern, responsive UI for uploading and comparing documents
- **REST API**: Complete API for programmatic access
- **Batch Processing**: Compare multiple documents at once
- **Clustering**: Group similar documents automatically
- **Database Integration**: SQLite database for document storage and retrieval
- **Advanced Visualization**: Interactive similarity matrices and clustering results

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

3. Open your browser to `http://localhost:8000`

## API Endpoints

- `POST /api/compare` - Compare two documents
- `POST /api/batch-compare` - Compare multiple documents
- `GET /api/documents` - List all documents
- `POST /api/cluster` - Cluster documents by similarity

## Technologies Used

- **FastAPI**: Modern, fast web framework
- **Sentence Transformers**: State-of-the-art sentence embeddings
- **scikit-learn**: Machine learning algorithms
- **SQLAlchemy**: Database ORM
- **SQLite**: Lightweight database
- **Jinja2**: Template engine
- **Bootstrap**: Modern UI framework

## License

MIT License
# Document-Similarity-Calculator

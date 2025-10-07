# Document Similarity Calculator - Development Setup

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd document-similarity-calculator
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:8000`

## Features

### 🚀 Modern NLP Techniques
- **Sentence Transformers**: State-of-the-art sentence embeddings using `all-MiniLM-L6-v2`
- **TF-IDF + Cosine Similarity**: Traditional but effective text similarity method
- **Multiple Methods**: Choose between different similarity algorithms

### 📊 Advanced Analytics
- **Similarity Matrix**: Visualize pairwise document similarities
- **Clustering**: Group similar documents using K-Means clustering
- **Batch Processing**: Compare multiple documents simultaneously
- **Top Similar Pairs**: Identify the most similar document pairs

### 🎨 Modern Web Interface
- **Responsive Design**: Works on desktop, tablet, and mobile
- **File Upload**: Upload multiple text files at once
- **Real-time Results**: Instant similarity calculations
- **Interactive Visualizations**: Beautiful charts and matrices

### 🔧 API Endpoints
- `POST /api/documents` - Add new documents
- `GET /api/documents` - Retrieve all documents
- `POST /api/compare` - Compare two documents
- `POST /api/batch-compare` - Batch comparison
- `POST /api/cluster` - Cluster documents
- `POST /api/upload` - Upload text files

## Usage Examples

### Python API Usage
```python
from similarity_calculator import DocumentSimilarityCalculator

# Initialize calculator
calculator = DocumentSimilarityCalculator()
calculator.setup_database()

# Add documents
doc1_id = calculator.add_document("AI Paper", "Artificial intelligence is transforming industries...")
doc2_id = calculator.add_document("ML Article", "Machine learning algorithms are powerful tools...")

# Compare documents
similarity = calculator.compare_two_documents(
    "AI is changing the world",
    "Artificial intelligence transforms industries",
    method="sentence_transformer"
)

# Batch comparison
documents = ["doc1 content", "doc2 content", "doc3 content"]
results = calculator.batch_compare_documents(documents)

# Clustering
cluster_results = calculator.cluster_documents(documents, n_clusters=2)
```

### REST API Usage
```bash
# Compare two documents
curl -X POST "http://localhost:8000/api/compare" \
  -H "Content-Type: application/json" \
  -d '{
    "doc1": "AI is transforming industries",
    "doc2": "Artificial intelligence changes business",
    "method": "sentence_transformer"
  }'

# Batch comparison
curl -X POST "http://localhost:8000/api/batch-compare" \
  -H "Content-Type: application/json" \
  -d '{
    "documents": ["doc1", "doc2", "doc3"],
    "method": "tfidf"
  }'
```

## Testing

Run the comprehensive test suite:
```bash
pytest test_similarity_calculator.py -v
```

## Configuration

Copy `config.env` to `.env` and modify settings:
```bash
cp config.env .env
```

Key configuration options:
- `SENTENCE_MODEL`: Sentence transformer model to use
- `TFIDF_MAX_FEATURES`: Maximum features for TF-IDF
- `SIMILARITY_THRESHOLD`: Default similarity threshold
- `MAX_CLUSTERS`: Maximum number of clusters

## Architecture

### Backend Components
- **FastAPI**: Modern web framework with automatic API documentation
- **SQLAlchemy**: Database ORM for document storage
- **Sentence Transformers**: Advanced NLP embeddings
- **scikit-learn**: Machine learning algorithms (TF-IDF, clustering)

### Frontend Components
- **Bootstrap 5**: Modern CSS framework
- **Vanilla JavaScript**: No framework dependencies
- **Chart.js**: Data visualization
- **Font Awesome**: Icons

### Database Schema
```sql
-- Documents table
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    embedding TEXT  -- JSON string of embedding vector
);

-- Similarity results table
CREATE TABLE similarity_results (
    id INTEGER PRIMARY KEY,
    doc1_id INTEGER NOT NULL,
    doc2_id INTEGER NOT NULL,
    similarity_score FLOAT NOT NULL,
    method VARCHAR(50) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Performance Considerations

- **Sentence Transformers**: First-time model loading may take 10-30 seconds
- **Large Documents**: Documents >10KB may take longer to process
- **Batch Operations**: Use batch endpoints for multiple documents
- **Database**: SQLite is suitable for development; consider PostgreSQL for production

## Troubleshooting

### Common Issues

1. **Model Download Error**
   ```bash
   # Clear sentence transformer cache
   rm -rf ~/.cache/torch/sentence_transformers/
   ```

2. **Database Locked**
   ```bash
   # Remove database file and restart
   rm documents.db
   python main.py
   ```

3. **Memory Issues**
   - Reduce `TFIDF_MAX_FEATURES` in config
   - Process documents in smaller batches
   - Use lighter sentence transformer models

### Performance Optimization

1. **Use Appropriate Models**
   - `all-MiniLM-L6-v2`: Fast, good quality (default)
   - `all-mpnet-base-v2`: Higher quality, slower
   - `paraphrase-MiniLM-L6-v2`: Optimized for similarity

2. **Batch Processing**
   - Use batch endpoints for multiple documents
   - Process similar documents together

3. **Caching**
   - Embeddings are cached in database
   - Similarity matrices can be cached for repeated comparisons

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Acknowledgments

- [Sentence Transformers](https://www.sbert.net/) for advanced embeddings
- [scikit-learn](https://scikit-learn.org/) for ML algorithms
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [Bootstrap](https://getbootstrap.com/) for the UI framework

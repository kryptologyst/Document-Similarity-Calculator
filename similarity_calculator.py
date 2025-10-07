"""
Modern Document Similarity Calculator
Using state-of-the-art NLP techniques including sentence transformers
"""

import os
import sqlite3
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import json

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans, AgglomerativeClustering
from sentence_transformers import SentenceTransformer
import sqlalchemy as sa
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database setup
Base = declarative_base()

class Document(Base):
    __tablename__ = 'documents'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    embedding = Column(Text)  # JSON string of embedding vector

class SimilarityResult(Base):
    __tablename__ = 'similarity_results'
    
    id = Column(Integer, primary_key=True)
    doc1_id = Column(Integer, nullable=False)
    doc2_id = Column(Integer, nullable=False)
    similarity_score = Column(Float, nullable=False)
    method = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

@dataclass
class SimilarityConfig:
    """Configuration for similarity calculations"""
    tfidf_max_features: int = 10000
    tfidf_ngram_range: Tuple[int, int] = (1, 2)
    sentence_model: str = 'all-MiniLM-L6-v2'
    similarity_threshold: float = 0.7
    max_clusters: int = 10

class DocumentSimilarityCalculator:
    """Modern document similarity calculator with multiple methods"""
    
    def __init__(self, config: SimilarityConfig = None):
        self.config = config or SimilarityConfig()
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=self.config.tfidf_max_features,
            ngram_range=self.config.tfidf_ngram_range,
            stop_words='english'
        )
        self.sentence_model = SentenceTransformer(self.config.sentence_model)
        self.db_engine = None
        self.Session = None
        
    def setup_database(self, db_path: str = "documents.db"):
        """Setup SQLite database"""
        self.db_engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.db_engine)
        self.Session = sessionmaker(bind=self.db_engine)
        
    def add_document(self, title: str, content: str) -> int:
        """Add document to database"""
        if not self.Session:
            raise ValueError("Database not initialized. Call setup_database() first.")
            
        session = self.Session()
        try:
            # Generate embedding
            embedding = self.sentence_model.encode(content)
            embedding_json = json.dumps(embedding.tolist())
            
            doc = Document(title=title, content=content, embedding=embedding_json)
            session.add(doc)
            session.commit()
            return doc.id
        finally:
            session.close()
    
    def get_document(self, doc_id: int) -> Optional[Document]:
        """Get document by ID"""
        if not self.Session:
            raise ValueError("Database not initialized.")
            
        session = self.Session()
        try:
            return session.query(Document).filter(Document.id == doc_id).first()
        finally:
            session.close()
    
    def get_all_documents(self) -> List[Document]:
        """Get all documents"""
        if not self.Session:
            raise ValueError("Database not initialized.")
            
        session = self.Session()
        try:
            return session.query(Document).all()
        finally:
            session.close()
    
    def calculate_tfidf_similarity(self, documents: List[str]) -> np.ndarray:
        """Calculate TF-IDF + Cosine similarity"""
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(documents)
        return cosine_similarity(tfidf_matrix)
    
    def calculate_sentence_transformer_similarity(self, documents: List[str]) -> np.ndarray:
        """Calculate similarity using sentence transformers"""
        embeddings = self.sentence_model.encode(documents)
        return cosine_similarity(embeddings)
    
    def calculate_similarity_matrix(self, documents: List[str], method: str = 'sentence_transformer') -> np.ndarray:
        """Calculate similarity matrix using specified method"""
        if method == 'tfidf':
            return self.calculate_tfidf_similarity(documents)
        elif method == 'sentence_transformer':
            return self.calculate_sentence_transformer_similarity(documents)
        else:
            raise ValueError(f"Unknown method: {method}")
    
    def find_most_similar_pairs(self, similarity_matrix: np.ndarray, top_k: int = 5) -> List[Tuple[int, int, float]]:
        """Find top-k most similar document pairs"""
        pairs = []
        n = similarity_matrix.shape[0]
        
        for i in range(n):
            for j in range(i + 1, n):
                pairs.append((i, j, similarity_matrix[i][j]))
        
        # Sort by similarity score (descending)
        pairs.sort(key=lambda x: x[2], reverse=True)
        return pairs[:top_k]
    
    def cluster_documents(self, documents: List[str], n_clusters: int = None, method: str = 'sentence_transformer') -> Dict:
        """Cluster documents by similarity"""
        if n_clusters is None:
            n_clusters = min(self.config.max_clusters, len(documents) // 2)
        
        if method == 'sentence_transformer':
            embeddings = self.sentence_model.encode(documents)
        elif method == 'tfidf':
            embeddings = self.tfidf_vectorizer.fit_transform(documents).toarray()
        else:
            raise ValueError(f"Unknown clustering method: {method}")
        
        # Use KMeans clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        cluster_labels = kmeans.fit_predict(embeddings)
        
        # Group documents by cluster
        clusters = {}
        for i, label in enumerate(cluster_labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append({
                'index': i,
                'content': documents[i][:100] + '...' if len(documents[i]) > 100 else documents[i]
            })
        
        return {
            'clusters': clusters,
            'labels': cluster_labels.tolist(),
            'n_clusters': n_clusters,
            'method': method
        }
    
    def batch_compare_documents(self, documents: List[str], method: str = 'sentence_transformer') -> Dict:
        """Compare multiple documents and return comprehensive results"""
        similarity_matrix = self.calculate_similarity_matrix(documents, method)
        most_similar_pairs = self.find_most_similar_pairs(similarity_matrix)
        
        # Calculate average similarity
        n = len(documents)
        total_pairs = n * (n - 1) // 2
        avg_similarity = np.sum(similarity_matrix[np.triu_indices(n, k=1)]) / total_pairs
        
        return {
            'similarity_matrix': similarity_matrix.tolist(),
            'most_similar_pairs': most_similar_pairs,
            'average_similarity': float(avg_similarity),
            'method': method,
            'document_count': n
        }
    
    def compare_two_documents(self, doc1: str, doc2: str, method: str = 'sentence_transformer') -> float:
        """Compare two documents and return similarity score"""
        similarity_matrix = self.calculate_similarity_matrix([doc1, doc2], method)
        return float(similarity_matrix[0][1])

# Sample data for testing
SAMPLE_DOCUMENTS = [
    "Artificial Intelligence is revolutionizing industries through automation and machine learning.",
    "AI and automation are transforming businesses by implementing intelligent systems.",
    "The global economy faces challenges from inflation and rising interest rates.",
    "Machine learning algorithms are core components of artificial intelligence systems.",
    "Climate change poses significant threats to global ecosystems and biodiversity.",
    "Environmental degradation affects weather patterns and natural habitats worldwide.",
    "Renewable energy sources like solar and wind power are becoming more cost-effective.",
    "Sustainable energy solutions help reduce carbon emissions and combat climate change.",
    "Quantum computing promises to solve complex problems beyond classical computer capabilities.",
    "Quantum algorithms could revolutionize cryptography and optimization problems."
]

def create_sample_database():
    """Create sample database with test documents"""
    calculator = DocumentSimilarityCalculator()
    calculator.setup_database()
    
    for i, doc in enumerate(SAMPLE_DOCUMENTS):
        calculator.add_document(f"Sample Document {i+1}", doc)
    
    print(f"✅ Created sample database with {len(SAMPLE_DOCUMENTS)} documents")
    return calculator

if __name__ == "__main__":
    # Demo the modernized calculator
    print("🚀 Modern Document Similarity Calculator Demo")
    print("=" * 50)
    
    # Create calculator and sample data
    calculator = create_sample_database()
    
    # Get documents from database
    documents = calculator.get_all_documents()
    doc_texts = [doc.content for doc in documents]
    
    # Compare using sentence transformers
    print("\n📊 Sentence Transformer Similarity Results:")
    results = calculator.batch_compare_documents(doc_texts, method='sentence_transformer')
    
    print(f"Average Similarity: {results['average_similarity']:.3f}")
    print("\n🔍 Top 3 Most Similar Pairs:")
    for i, (idx1, idx2, score) in enumerate(results['most_similar_pairs'][:3]):
        print(f"{i+1}. Documents {idx1+1} & {idx2+1}: {score:.3f}")
        print(f"   Doc {idx1+1}: {doc_texts[idx1][:60]}...")
        print(f"   Doc {idx2+1}: {doc_texts[idx2][:60]}...")
        print()
    
    # Clustering example
    print("🎯 Document Clustering:")
    cluster_results = calculator.cluster_documents(doc_texts, n_clusters=3)
    for cluster_id, docs in cluster_results['clusters'].items():
        print(f"\nCluster {cluster_id}:")
        for doc in docs:
            print(f"  - {doc['content']}")

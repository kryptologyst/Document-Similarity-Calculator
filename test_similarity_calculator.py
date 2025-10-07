"""
Comprehensive test suite for Document Similarity Calculator
"""

import pytest
import tempfile
import os
import json
from unittest.mock import patch, MagicMock
import numpy as np

from similarity_calculator import (
    DocumentSimilarityCalculator, 
    SimilarityConfig, 
    Document, 
    SimilarityResult,
    SAMPLE_DOCUMENTS
)

class TestDocumentSimilarityCalculator:
    """Test cases for DocumentSimilarityCalculator class"""
    
    @pytest.fixture
    def calculator(self):
        """Create a calculator instance for testing"""
        config = SimilarityConfig(
            tfidf_max_features=1000,
            sentence_model='all-MiniLM-L6-v2'
        )
        calc = DocumentSimilarityCalculator(config)
        return calc
    
    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing"""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        yield db_path
        os.unlink(db_path)
    
    def test_initialization(self, calculator):
        """Test calculator initialization"""
        assert calculator.config.tfidf_max_features == 1000
        assert calculator.config.sentence_model == 'all-MiniLM-L6-v2'
        assert calculator.tfidf_vectorizer is not None
        assert calculator.sentence_model is not None
    
    def test_database_setup(self, calculator, temp_db):
        """Test database setup"""
        calculator.setup_database(temp_db)
        assert calculator.db_engine is not None
        assert calculator.Session is not None
    
    def test_add_document(self, calculator, temp_db):
        """Test adding documents to database"""
        calculator.setup_database(temp_db)
        
        doc_id = calculator.add_document("Test Document", "This is a test document.")
        assert doc_id == 1
        
        # Verify document was added
        doc = calculator.get_document(doc_id)
        assert doc.title == "Test Document"
        assert doc.content == "This is a test document."
        assert doc.embedding is not None
    
    def test_get_all_documents(self, calculator, temp_db):
        """Test retrieving all documents"""
        calculator.setup_database(temp_db)
        
        # Add multiple documents
        calculator.add_document("Doc 1", "Content 1")
        calculator.add_document("Doc 2", "Content 2")
        
        documents = calculator.get_all_documents()
        assert len(documents) == 2
        assert documents[0].title == "Doc 1"
        assert documents[1].title == "Doc 2"
    
    def test_tfidf_similarity(self, calculator):
        """Test TF-IDF similarity calculation"""
        documents = [
            "The quick brown fox jumps over the lazy dog",
            "A quick brown fox jumps over a lazy dog",
            "The weather is nice today"
        ]
        
        similarity_matrix = calculator.calculate_tfidf_similarity(documents)
        
        assert similarity_matrix.shape == (3, 3)
        assert np.allclose(similarity_matrix[0, 1], similarity_matrix[1, 0])  # Symmetric
        assert similarity_matrix[0, 0] == 1.0  # Self-similarity is 1
        assert similarity_matrix[0, 2] < similarity_matrix[0, 1]  # First two docs more similar
    
    @patch('similarity_calculator.SentenceTransformer')
    def test_sentence_transformer_similarity(self, mock_model, calculator):
        """Test sentence transformer similarity calculation"""
        # Mock the sentence transformer
        mock_embeddings = np.array([
            [1, 0, 0],
            [0.9, 0.1, 0],
            [0, 0, 1]
        ])
        mock_model.return_value.encode.return_value = mock_embeddings
        calculator.sentence_model = mock_model.return_value
        
        documents = ["doc1", "doc2", "doc3"]
        similarity_matrix = calculator.calculate_sentence_transformer_similarity(documents)
        
        assert similarity_matrix.shape == (3, 3)
        assert np.allclose(similarity_matrix[0, 1], similarity_matrix[1, 0])  # Symmetric
        assert similarity_matrix[0, 0] == 1.0  # Self-similarity is 1
    
    def test_calculate_similarity_matrix(self, calculator):
        """Test similarity matrix calculation with different methods"""
        documents = ["doc1", "doc2"]
        
        # Test TF-IDF method
        tfidf_matrix = calculator.calculate_similarity_matrix(documents, method='tfidf')
        assert tfidf_matrix.shape == (2, 2)
        
        # Test invalid method
        with pytest.raises(ValueError):
            calculator.calculate_similarity_matrix(documents, method='invalid')
    
    def test_find_most_similar_pairs(self, calculator):
        """Test finding most similar pairs"""
        similarity_matrix = np.array([
            [1.0, 0.8, 0.3],
            [0.8, 1.0, 0.2],
            [0.3, 0.2, 1.0]
        ])
        
        pairs = calculator.find_most_similar_pairs(similarity_matrix, top_k=2)
        
        assert len(pairs) == 2
        assert pairs[0] == (0, 1, 0.8)  # Most similar pair
        assert pairs[1] == (0, 2, 0.3)  # Second most similar pair
    
    def test_cluster_documents(self, calculator):
        """Test document clustering"""
        documents = [
            "AI and machine learning are transforming technology",
            "Artificial intelligence is revolutionizing industries",
            "The weather is beautiful today",
            "Climate change affects global weather patterns",
            "Machine learning algorithms are powerful tools"
        ]
        
        cluster_results = calculator.cluster_documents(documents, n_clusters=2)
        
        assert 'clusters' in cluster_results
        assert 'labels' in cluster_results
        assert cluster_results['n_clusters'] == 2
        assert len(cluster_results['labels']) == len(documents)
    
    def test_batch_compare_documents(self, calculator):
        """Test batch document comparison"""
        documents = ["doc1", "doc2", "doc3"]
        
        results = calculator.batch_compare_documents(documents, method='tfidf')
        
        assert 'similarity_matrix' in results
        assert 'most_similar_pairs' in results
        assert 'average_similarity' in results
        assert 'method' in results
        assert 'document_count' in results
        
        assert results['document_count'] == 3
        assert results['method'] == 'tfidf'
        assert isinstance(results['average_similarity'], float)
    
    def test_compare_two_documents(self, calculator):
        """Test comparing two documents"""
        doc1 = "The quick brown fox"
        doc2 = "A quick brown fox"
        
        similarity = calculator.compare_two_documents(doc1, doc2, method='tfidf')
        
        assert isinstance(similarity, float)
        assert 0 <= similarity <= 1
    
    def test_database_error_handling(self, calculator):
        """Test error handling when database is not initialized"""
        with pytest.raises(ValueError):
            calculator.add_document("Test", "Content")
        
        with pytest.raises(ValueError):
            calculator.get_document(1)
        
        with pytest.raises(ValueError):
            calculator.get_all_documents()

class TestSampleData:
    """Test cases for sample data functionality"""
    
    def test_sample_documents_exist(self):
        """Test that sample documents are available"""
        assert len(SAMPLE_DOCUMENTS) > 0
        assert all(isinstance(doc, str) for doc in SAMPLE_DOCUMENTS)
        assert all(len(doc) > 0 for doc in SAMPLE_DOCUMENTS)
    
    def test_sample_documents_diversity(self):
        """Test that sample documents cover different topics"""
        # Check for different topics
        ai_docs = [doc for doc in SAMPLE_DOCUMENTS if 'AI' in doc or 'artificial intelligence' in doc.lower()]
        climate_docs = [doc for doc in SAMPLE_DOCUMENTS if 'climate' in doc.lower() or 'environment' in doc.lower()]
        quantum_docs = [doc for doc in SAMPLE_DOCUMENTS if 'quantum' in doc.lower()]
        
        assert len(ai_docs) > 0
        assert len(climate_docs) > 0
        assert len(quantum_docs) > 0

class TestIntegration:
    """Integration tests"""
    
    def test_full_workflow(self):
        """Test complete workflow from document addition to comparison"""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        try:
            calculator = DocumentSimilarityCalculator()
            calculator.setup_database(db_path)
            
            # Add documents
            doc1_id = calculator.add_document("AI Document", "Artificial intelligence is transforming industries.")
            doc2_id = calculator.add_document("ML Document", "Machine learning algorithms are powerful tools.")
            
            # Retrieve documents
            documents = calculator.get_all_documents()
            assert len(documents) == 2
            
            # Compare documents
            doc_texts = [doc.content for doc in documents]
            results = calculator.batch_compare_documents(doc_texts)
            
            assert results['document_count'] == 2
            assert len(results['most_similar_pairs']) == 1
            
            # Cluster documents
            cluster_results = calculator.cluster_documents(doc_texts, n_clusters=2)
            assert cluster_results['n_clusters'] == 2
            
        finally:
            os.unlink(db_path)

# Performance tests
class TestPerformance:
    """Performance tests"""
    
    def test_large_document_handling(self):
        """Test handling of large documents"""
        calculator = DocumentSimilarityCalculator()
        
        # Create a large document
        large_doc = "This is a test document. " * 1000
        
        # Should not raise an error
        similarity_matrix = calculator.calculate_tfidf_similarity([large_doc, large_doc])
        assert similarity_matrix.shape == (2, 2)
    
    def test_many_documents(self):
        """Test handling many documents"""
        calculator = DocumentSimilarityCalculator()
        
        # Create many documents
        documents = [f"This is document number {i}" for i in range(50)]
        
        # Should complete without errors
        similarity_matrix = calculator.calculate_tfidf_similarity(documents)
        assert similarity_matrix.shape == (50, 50)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

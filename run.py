#!/usr/bin/env python3
"""
Run script for Document Similarity Calculator
"""

import sys
import os
import subprocess
import argparse

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import fastapi
        import sentence_transformers
        import sklearn
        import sqlalchemy
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies with: pip install -r requirements.txt")
        return False

def run_web_app(host="0.0.0.0", port=8000):
    """Run the web application"""
    if not check_dependencies():
        return False
    
    print(f"🚀 Starting Document Similarity Calculator on http://{host}:{port}")
    print("Press Ctrl+C to stop the server")
    
    try:
        import uvicorn
        uvicorn.run("main:app", host=host, port=port, reload=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
        return True
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return False

def run_demo():
    """Run the demo script"""
    print("🎯 Running Document Similarity Calculator Demo")
    print("=" * 50)
    
    try:
        from similarity_calculator import create_sample_database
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
        
        return True
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        return False

def run_tests():
    """Run the test suite"""
    print("🧪 Running test suite...")
    try:
        result = subprocess.run([sys.executable, "-m", "pytest", "test_similarity_calculator.py", "-v"], 
                              capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Document Similarity Calculator")
    parser.add_argument("--mode", choices=["web", "demo", "test"], default="web",
                       help="Mode to run: web (default), demo, or test")
    parser.add_argument("--host", default="0.0.0.0", help="Host for web server")
    parser.add_argument("--port", type=int, default=8000, help="Port for web server")
    
    args = parser.parse_args()
    
    if args.mode == "web":
        success = run_web_app(args.host, args.port)
    elif args.mode == "demo":
        success = run_demo()
    elif args.mode == "test":
        success = run_tests()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()

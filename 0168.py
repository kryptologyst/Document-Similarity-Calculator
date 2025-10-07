# Project 168. Document Similarity Calculator - Legacy Demo
# 
# This is the original simple implementation using TF-IDF + Cosine Similarity.
# For the modern, full-featured version with web UI, API, and advanced NLP techniques,
# please use the main application:
#
#   python run.py --mode web     # Start web application
#   python run.py --mode demo    # Run modern demo
#   python main.py               # Direct web server start
#
# This file demonstrates the basic concept with scikit-learn only.

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

print("🚀 Document Similarity Calculator - Legacy Demo")
print("=" * 50)
print("For the full-featured version, run: python run.py --mode web")
print()

# Sample documents (can be articles, paragraphs, etc.)
documents = [
    "AI is changing the world through automation and innovation.",
    "Artificial Intelligence and automation are reshaping industries.",
    "The global economy is impacted by inflation and interest rates.",
    "Machine learning techniques are a part of AI advancements."
]

print("📄 Sample Documents:")
for i, doc in enumerate(documents):
    print(f"{i+1}. {doc}")
print()

# Convert documents into TF-IDF matrix
vectorizer = TfidfVectorizer(stop_words='english')
tfidf_matrix = vectorizer.fit_transform(documents)

# Compute cosine similarity between documents
similarity_matrix = cosine_similarity(tfidf_matrix)

# Display similarity matrix
print("📊 Document Similarity Matrix (TF-IDF + Cosine):\n")
for i in range(len(documents)):
    for j in range(len(documents)):
        print(f"Doc {i+1} vs Doc {j+1}: {similarity_matrix[i][j]:.2f}")
    print("-" * 40)

# Optional: Find most similar pair
def most_similar_pair(sim_matrix):
    max_score = 0
    pair = (0, 0)
    for i in range(len(sim_matrix)):
        for j in range(i + 1, len(sim_matrix)):
            if sim_matrix[i][j] > max_score:
                max_score = sim_matrix[i][j]
                pair = (i, j)
    return pair, max_score

pair, score = most_similar_pair(similarity_matrix)
print(f"🔍 Most Similar Docs: Doc {pair[0]+1} and Doc {pair[1]+1} → Similarity Score: {score:.2f}")

print("\n" + "=" * 50)
print("🧠 What This Demo Shows:")
print("• Uses TF-IDF vectorization to represent documents numerically")
print("• Computes cosine similarity to measure pairwise document closeness")
print("• Identifies the most similar document pair in a collection")
print("\n💡 For advanced features (Sentence Transformers, Web UI, API, Clustering):")
print("   Run: python run.py --mode web")
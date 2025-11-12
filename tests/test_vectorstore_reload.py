#!/usr/bin/env python3
"""
Test vector store reload functionality.
Tests the reload_persistent_vectorstore() function before integrating into app.py
"""

import os
import sys
import tempfile
import shutil

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader


def test_vectorstore_reload():
    """Test vector store reload functionality"""
    
    print("\n" + "="*60)
    print("Testing reload_persistent_vectorstore() function")
    print("="*60)
    
    # Initialize embeddings model
    print("\nInitializing embeddings model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    print("✓ Embeddings loaded")
    
    # Create temporary test directory
    with tempfile.TemporaryDirectory() as test_dir:
        
        # Test 1: Load initial documents
        print("\nTest 1: Initial load with documents")
        
        # Create test files
        file1 = os.path.join(test_dir, "doc1.txt")
        with open(file1, "w") as f:
            f.write("This is the first document about machine learning and AI.")
        
        file2 = os.path.join(test_dir, "doc2.txt")
        with open(file2, "w") as f:
            f.write("This is the second document about natural language processing.")
        
        vectorstore = reload_vectorstore_impl(test_dir, embeddings)
        
        if vectorstore:
            # Test query
            results = vectorstore.similarity_search("machine learning", k=1)
            if results and "machine learning" in results[0].page_content.lower():
                print("✅ PASS: Initial load successful, can query documents")
            else:
                print("❌ FAIL: Query didn't return expected results")
                return False
        else:
            print("❌ FAIL: Failed to create initial vectorstore")
            return False
        
        # Test 2: Reload with new file added
        print("\nTest 2: Reload after adding new file")
        
        file3 = os.path.join(test_dir, "doc3.txt")
        with open(file3, "w") as f:
            f.write("This is the third document about deep learning and neural networks.")
        
        vectorstore = reload_vectorstore_impl(test_dir, embeddings)
        
        if vectorstore:
            results = vectorstore.similarity_search("deep learning", k=1)
            if results and "deep learning" in results[0].page_content.lower():
                print("✅ PASS: Reload successful, new file is queryable")
            else:
                print("❌ FAIL: New file not found in vectorstore")
                return False
        else:
            print("❌ FAIL: Failed to reload vectorstore")
            return False
        
        # Test 3: Reload with file removed
        print("\nTest 3: Reload after removing file")
        
        os.remove(file2)
        vectorstore = reload_vectorstore_impl(test_dir, embeddings)
        
        if vectorstore:
            # Should still find doc1 and doc3
            results1 = vectorstore.similarity_search("machine learning", k=1)
            results3 = vectorstore.similarity_search("deep learning", k=1)
            
            if results1 and results3:
                print("✅ PASS: Reload successful after file removal")
            else:
                print("❌ FAIL: Lost documents after reload")
                return False
        else:
            print("❌ FAIL: Failed to reload after file removal")
            return False
        
        # Test 4: Empty directory handling
        print("\nTest 4: Empty directory handling")
        
        empty_dir = os.path.join(test_dir, "empty")
        os.makedirs(empty_dir)
        
        vectorstore = reload_vectorstore_impl(empty_dir, embeddings)
        
        if vectorstore is None:
            print("✅ PASS: Properly handled empty directory")
        else:
            print("⚠️  WARNING: Created vectorstore for empty directory (acceptable)")
        
        # Test 5: Invalid directory handling
        print("\nTest 5: Invalid directory handling")
        
        vectorstore = reload_vectorstore_impl("/nonexistent/path", embeddings)
        
        if vectorstore is None:
            print("✅ PASS: Properly handled invalid directory")
        else:
            print("❌ FAIL: Should return None for invalid directory")
            return False
    
    print("\n" + "="*60)
    print("✅ All tests passed!")
    print("="*60)
    return True


def reload_vectorstore_impl(docs_folder_path, embeddings_model):
    """
    Reload the vector store from persistent documents folder.
    
    Args:
        docs_folder_path: Path to documents folder
        embeddings_model: Embeddings model instance
        
    Returns:
        FAISS vectorstore or None if no documents
    """
    try:
        # Check if folder exists
        if not os.path.exists(docs_folder_path):
            print(f"Error: Documents folder not found: {docs_folder_path}")
            return None
        
        # Load documents
        documents = []
        supported_extensions = ['.txt', '.md', '.pdf', '.docx', '.py', '.js', '.json']
        
        for root, dirs, files in os.walk(docs_folder_path):
            for file in files:
                if any(file.endswith(ext) for ext in supported_extensions):
                    file_path = os.path.join(root, file)
                    try:
                        loader = TextLoader(file_path, encoding='utf-8')
                        documents.extend(loader.load())
                    except Exception as e:
                        print(f"Warning: Could not load {file}: {e}")
        
        if not documents:
            print(f"No documents found in {docs_folder_path}")
            return None
        
        # Split into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        splits = text_splitter.split_documents(documents)
        
        # Create vectorstore
        vectorstore = FAISS.from_documents(splits, embeddings_model)
        
        print(f"✓ Reloaded vectorstore: {len(documents)} docs, {len(splits)} chunks")
        return vectorstore
        
    except Exception as e:
        print(f"Error reloading vectorstore: {e}")
        return None


if __name__ == "__main__":
    success = test_vectorstore_reload()
    sys.exit(0 if success else 1)

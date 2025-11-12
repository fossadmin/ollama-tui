#!/usr/bin/env python3
"""
Test script for RAG (Retrieval-Augmented Generation) system

RAG lets the AI search through documents to answer questions.
It's like giving the AI a library card to your project documentation.

What this tests:
1. Can we create a document database?
2. Can we add documents to it?
3. Can we search the documents?
4. Do searches return relevant results?
"""

# Import the libraries we need
import chromadb  # The database for storing documents
from chromadb.config import Settings
from pathlib import Path  # For working with file paths

def test_chromadb():
    """
    Test ChromaDB initialization and basic operations

    ChromaDB is a "vector database" - it stores documents in a way
    that makes them searchable by meaning, not just keywords.

    For example: Searching for "authentication" would also find
    documents about "login", "credentials", "security", etc.
    """
    try:
        print("Step 1: Creating database...")

        # Create a test storage directory
        # This is where ChromaDB will store its data
        test_dir = Path("./test-rag-storage")
        test_dir.mkdir(exist_ok=True)  # Create if doesn't exist

        # Initialize ChromaDB client
        # This creates a database in our test directory
        client = chromadb.Client(Settings(
            persist_directory=str(test_dir)  # Where to store data
        ))

        print("✓ Database created")

        print("\nStep 2: Creating collection...")
        # Create a collection (like a table in SQL)
        # A collection holds related documents
        collection = client.get_or_create_collection("test")
        print("✓ Collection created")

        print("\nStep 3: Adding test document...")
        # Add a test document to the collection
        collection.add(
            # The actual text of the document
            documents=["This is a test document about cats. Cats are great pets."],

            # Metadata: extra info about the document
            # This could be filename, author, date, etc.
            metadatas=[{"source": "test", "topic": "cats"}],

            # Unique ID for this document
            # Like a primary key in a database
            ids=["test1"]
        )
        print("✓ Document added")

        print("\nStep 4: Querying database...")
        # Try to search for documents about cats
        # This is the cool part - it understands meaning!
        results = collection.query(
            query_texts=["Tell me about cats"],  # What we're searching for
            n_results=1  # How many results we want
        )
        print("✓ Query successful")

        # Check if we got results
        if results['documents'] and results['documents'][0]:
            # Print what we found (first 100 characters)
            found_text = results['documents'][0][0]
            print(f"\n✓ Found document: {found_text[:100]}...")
            print("✓ ChromaDB is working correctly")

            # Show the metadata too
            metadata = results['metadatas'][0][0]
            print(f"  Metadata: {metadata}")

            return True
        else:
            print("✗ No results found (this is bad)")
            return False

    except Exception as e:
        # If anything went wrong, print the error
        print(f"✗ ChromaDB test failed: {e}")
        print("\nCommon issues:")
        print("  - Missing package: Make sure chromadb is in shell.nix")
        print("  - Permission error: Check directory permissions")
        print("  - Import error: Reload nix-shell")
        return False

def test_document_indexing():
    """
    Test indexing multiple documents

    This is more realistic - usually you'd index many documents
    like all the files in your project.
    """
    try:
        print("\n\nTesting multiple document indexing...")
        print("="*50)

        # Connect to database
        test_dir = Path("./test-rag-storage")
        client = chromadb.Client(Settings(persist_directory=str(test_dir)))

        # Create a new collection for this test
        collection = client.get_or_create_collection("multi_test")

        # Sample documents about different topics
        # In real use, these would be your actual project files
        documents = [
            "Python is a programming language. It's great for beginners. "
            "Python uses indentation and is easy to read.",

            "NixOS is a Linux distribution. It uses declarative configuration. "
            "Everything is reproducible and you can roll back changes.",

            "Machine learning is a type of AI. It learns from data. "
            "Neural networks are a common ML technique.",
        ]

        print(f"Adding {len(documents)} documents...")

        # Add all documents at once
        collection.add(
            documents=documents,
            # Generate IDs: doc0, doc1, doc2
            ids=[f"doc{i}" for i in range(len(documents))],
            # Add metadata with index number
            metadatas=[{"index": i, "type": "test"} for i in range(len(documents))]
        )
        print("✓ All documents added")

        # Test 1: Search for programming
        print("\nTest 1: Searching for 'programming'...")
        results = collection.query(
            query_texts=["programming"],
            n_results=1
        )

        if results['documents'] and "Python" in results['documents'][0][0]:
            print("✓ Found correct document about Python")
        else:
            print("✗ Search didn't find expected document")
            return False

        # Test 2: Search for operating system
        print("\nTest 2: Searching for 'operating system'...")
        results = collection.query(
            query_texts=["operating system"],
            n_results=1
        )

        if results['documents'] and "NixOS" in results['documents'][0][0]:
            print("✓ Found correct document about NixOS")
            return True
        else:
            print("✗ Search didn't find expected document")
            return False

    except Exception as e:
        print(f"✗ Multi-document test failed: {e}")
        return False

# This is the main part that runs when you execute the script
if __name__ == "__main__":
    print("="*50)
    print("RAG System Tests")
    print("="*50)
    print()

    # Run both tests
    test1 = test_chromadb()
    test2 = test_document_indexing()

    print()
    print("="*50)

    if test1 and test2:
        print("✓ All RAG tests passed!")
        print("="*50)
        print()
        print("Your RAG system is working correctly.")
        print("You can now proceed to Phase 4 (TUI testing).")
        exit(0)  # Exit with success code
    else:
        print("✗ Some RAG tests failed!")
        print("="*50)
        print()
        print("Please fix the errors above before proceeding.")
        exit(1)  # Exit with failure code
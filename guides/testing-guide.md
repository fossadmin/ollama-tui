# Complete Testing Guide - Ollama CLI & TUI Setup

Test each component safely before full system deployment.

**Note:** All test scripts have been extracted to the `test-scripts/` directory at the project root for easier access and maintenance. Scripts are numbered to match the testing guide phases:

- `01-test-ollama-basic.py` - Phase 1/2: Basic Ollama tests
- `02-run-all-tests.sh` - Phase 2: Automated test suite
- `03-test-rag.py` - Phase 3: RAG system tests
- `04-test-tui-minimal.py` - Phase 4: Minimal TUI tests
- `05-test-tui-interactive.py` - Phase 4: Interactive TUI tests
- `06-test-opencode.sh` - Phase 5: OpenCode integration tests
- `07-test-complete-integration.sh` - Phase 6: Full integration tests
- `08-deploy-to-production.sh` - Phase 7: Production deployment

Run them with: `cd test-scripts && python 01-test-ollama-basic.py`

## Testing Overview

**Total Time: 4-6 hours (spread over 1-2 days)**
**Difficulty: Beginner-friendly**
**Risk Level: Very Low (everything is reversible)**

This guide will help you test each component safely before deploying to your system. Each phase is isolated and can be rolled back if something goes wrong.

---

## Phase 0: Backup Current System (15 minutes)

### Why This Matters
NixOS makes it easy to roll back, but having a backup gives extra peace of mind. This creates a snapshot of your current working system.

### Create System Snapshot
```bash
# Create backup directory with today's date
# This organizes your backups by date
mkdir -p ~/backups/ollama-setup-$(date +%Y%m%d)

# Backup current NixOS configuration files
# This copies ALL your system config files safely
sudo cp -r /etc/nixos ~/backups/ollama-setup-$(date +%Y%m%d)/

# List all previous system versions (called "generations")
# NixOS keeps old versions so you can go back if needed
nixos-rebuild list-generations | tee ~/backups/ollama-setup-$(date +%Y%m%d)/generations.txt

# Save the current version number for easy rollback
CURRENT_GEN=$(nixos-rebuild list-generations | grep current | awk '{print $1}')
echo "Current generation: $CURRENT_GEN" > ~/backups/ollama-setup-$(date +%Y%m%d)/rollback-info.txt

echo "✓ Backup complete! Stored in ~/backups/ollama-setup-$(date +%Y%m%d)/"
```

### Emergency Rollback Commands
**SAVE THESE COMMANDS!** You'll need them if something breaks.

```bash
# Go back to the previous system version (safest option)
sudo nixos-rebuild switch --rollback

# Go back to a specific version (replace N with the generation number)
sudo nixos-rebuild switch --switch-generation N

# Emergency: If system won't boot:
# 1. Restart your computer
# 2. When you see the GRUB menu (text menu at boot)
# 3. Select "NixOS - Configuration X (older date)"
# 4. Your system will boot with the old configuration
```

**Test the rollback process now (optional but recommended):**
```bash
# Note your current generation
CURRENT_GEN=$(nixos-rebuild list-generations | grep current | awk '{print $1}')

# Try rolling back and forward
sudo nixos-rebuild switch --rollback
# Check everything still works
sudo nixos-rebuild switch --switch-generation $CURRENT_GEN
# You're back where you started!
```

---

## Phase 1: Test Ollama Service (30 minutes)

### What We're Testing
- Ollama service starts correctly
- Can download and run AI models
- API responds to requests

### 1.1 Create Test Configuration

First, we'll test ONLY Ollama, nothing else. This isolates potential issues.

```bash
# Create the test file
sudo nano /etc/nixos/test-ollama.nix
```

Put this in the file:
```nix
# This is a NixOS module - it tells the system how to set up Ollama
# Each line has a comment explaining what it does
{ config, pkgs, ... }:

{
  # Enable the Ollama service
  services.ollama = {
    enable = true;  # Turn on Ollama
    
    # Use CPU only for testing (safer, works on all hardware)
    # Change to "cuda" for NVIDIA GPUs or "rocm" for AMD GPUs later
    acceleration = null;
    
    # Only listen on local computer (not accessible from network)
    # This is more secure for testing
    listenAddress = "127.0.0.1:11434";
  };
}
```

Save and exit (Ctrl+X, then Y, then Enter in nano).

### 1.2 Test Build Without Applying

**IMPORTANT: These commands won't actually change your system yet!**

```bash
# Step 1: Check if the configuration has any syntax errors
# This just reads the file and checks for mistakes
# Think of it like checking grammar before submitting an essay
sudo nixos-rebuild dry-build --show-trace

# What you should see:
# - Lots of output scrolling by
# - Should end without errors
# - If you see "error:", read the message and fix the syntax

# Step 2: Build the configuration but DON'T activate it
# This downloads packages but doesn't change your system
# Like downloading an app but not installing it yet
sudo nixos-rebuild build --show-trace

# This might take a while on first run (downloading packages)
# Be patient!

# Step 3: Look at what was built
# You'll see a path like /nix/store/xxxxx-nixos-system-hostname/
ls -la result/
```

**What to expect:**
- ✅ If you see a `result` symlink → Success!
- ❌ If you see "error: ..." → Check your syntax in test-ollama.nix
- ❌ If downloads fail → Check your internet connection

### 1.3 Test in Temporary System

**This is the safe testing step! Changes will disappear on reboot.**

Think of this like trying on clothes before buying them. You can see how they look without committing.

```bash
# Apply the configuration TEMPORARILY
# Meaning: "Use this config now, but go back to old config on reboot"
sudo nixos-rebuild test -I nixos-config=/etc/nixos/test-ollama.nix

# You should see:
# - System building
# - Services restarting
# - "switching to system configuration" message

# Check if Ollama is running
# You should see "active (running)" in green
systemctl status ollama

# Test if Ollama API is working
# You should see JSON output with "models" in it
curl http://localhost:11434/api/tags

# If something breaks, just reboot - it won't persist!
# Your old system will come back automatically
```

**Success looks like:**
```
● ollama.service - Ollama Service
   Loaded: loaded (/nix/store/xxx-ollama.service)
   Active: active (running) since Mon 2024-01-01 10:00:00
   Main PID: 12345
```

**Failure looks like:**
```
● ollama.service - Ollama Service
   Loaded: loaded
   Active: failed
```

**If failed:** 
```bash
# Check the error logs
journalctl -u ollama -n 50

# Common issues:
# - Port already in use: Change listenAddress to different port
# - GPU error: Set acceleration = null (CPU mode)
# - Permission error: Check file permissions
```

### 1.4 Full Ollama Functional Test

Now let's test if Ollama actually works with AI models:

```bash
# Pull a small test model (only 637MB, fast to download)
# This is like downloading an AI "brain"
ollama pull tinyllama

# You'll see a progress bar:
# pulling manifest
# pulling 123abc... 100% ████████████████
# verifying sha256 digest
# success

# Test if it works - ask it a simple question
ollama run tinyllama "Hello, how are you?"

# You should see a response from the AI!
# Something like: "Hello! I'm doing well, thank you for asking..."

# If this works, try your preferred model
# This one is bigger (4.7GB) but much better quality
ollama pull llama3.2

# Test again with the better model
ollama run llama3.2 "Write a haiku about testing"

# Should get a creative haiku response!
```

**What each command does:**
- `ollama pull MODEL` - Downloads an AI model to your computer
- `ollama run MODEL "text"` - Talks to the AI model with your question
- `ollama list` - Shows all models you've downloaded
- `ollama rm MODEL` - Removes a model you don't need

**Common Issues:**

**Issue: "Error: llama runner process has terminated"**
```bash
# Your system might not have enough RAM
# Try a smaller model
ollama pull tinyllama
```

**Issue: "connection refused"**
```bash
# Ollama service isn't running
sudo systemctl start ollama
sudo systemctl status ollama
```

**Issue: Download is very slow**
```bash
# This is normal if you have slow internet
# Be patient, or try a smaller model first
# tinyllama is only 637MB vs llama3.2 at 4.7GB
```

### 1.5 Verify and Commit (if successful)

**⚠️ Only do this if ALL tests above passed! ⚠️**

```bash
# Check one more time that everything works
systemctl status ollama  # Should show "active"
ollama list              # Should show your models
ollama run tinyllama "test"  # Should respond

# If everything is good, make the change permanent
# This survives reboots
sudo nixos-rebuild switch -I nixos-config=/etc/nixos/test-ollama.nix

# BETTER OPTION: Add it to your main config (more organized)
# Create a modules directory
sudo mkdir -p /etc/nixos/modules

# Copy your test config there
sudo cp /etc/nixos/test-ollama.nix /etc/nixos/modules/ollama.nix

# Edit your main configuration.nix
sudo nano /etc/nixos/configuration.nix

# Add this line in the imports section (near the top):
#   imports = [
#     ./hardware-configuration.nix
#     ./modules/ollama.nix  # <-- Add this line
#   ];

# Then rebuild
sudo nixos-rebuild switch
```

**Success Criteria Checklist:**
- [ ] `systemctl status ollama` shows "active (running)"
- [ ] `curl http://localhost:11434/api/tags` returns JSON
- [ ] `ollama list` shows your installed models
- [ ] `ollama run tinyllama "test"` gives a response
- [ ] System is stable (no errors in logs)

**Rollback if:**
- [ ] Service shows "failed" status
- [ ] Can't connect to API
- [ ] System feels slow or unstable
- [ ] Any errors in `journalctl -u ollama`
- [ ] Second thoughts about the change

```bash
# To rollback:
sudo nixos-rebuild switch --rollback
```

---

## Phase 2: Test Custom CLI (User Space) (45 minutes)

**Good news: This phase can't break your system!** 

Why? Because it's all in your home directory, not system-wide. You can delete everything and start over with no consequences.

### 2.1 Create Isolated Test Directory

```bash
# Create a test directory (NOT the final location)
# We're testing first in a safe place
mkdir -p ~/test-ollama-cli
cd ~/test-ollama-cli

# Verify you're in the right place
pwd
# Should show: /home/yourusername/test-ollama-cli

echo "✓ Test directory created"
```

### 2.2 Create Minimal shell.nix

Let's start with the absolute minimum and add more later:

```bash
# Create the file
nano shell.nix
```

Put this in it (with lots of comments):
```nix
# This file tells Nix what packages to provide
# Think of it like a "requirements.txt" but for everything (not just Python)
# When you enter this directory, these packages become available

{ pkgs ? import <nixpkgs> {} }:  # Import the package repository

pkgs.mkShell {
  # List of packages we need for our environment
  buildInputs = with pkgs; [
    python311                      # Python version 3.11
    python311Packages.ollama       # Python library to talk to Ollama
    python311Packages.rich         # Library for pretty terminal output (colors, formatting)
  ];
  
  # This code runs automatically when you enter the environment
  # It's like a welcome message
  shellHook = ''
    echo "================================"
    echo "✓ Test environment loaded"
    echo "================================"
    echo "Python version: $(python --version)"
    echo "Location: $(pwd)"
    echo "Ready to test!"
    echo ""
  '';
}
```

Save and exit (Ctrl+X, Y, Enter).

**What this does:**
- Provides Python 3.11 (specific version, not whatever your system has)
- Provides Ollama Python library
- Provides Rich library for pretty output
- Shows a welcome message when loaded
- Doesn't change anything outside this directory

### 2.3 Test Nix Shell

```bash
# Create direnv configuration
# direnv automatically loads the environment when you cd into this folder
echo "use nix" > .envrc

# Tell direnv it's okay to use this directory
# (Security feature - prevents random code execution)
direnv allow

# You should see:
# direnv: loading ~/test-ollama-cli/.envrc
# ================================
# ✓ Test environment loaded
# ================================
# Python version: Python 3.11.x
# ...

# If it didn't auto-load, do it manually:
nix-shell

# Test that Python packages are available
# Each command should print "OK" if working
echo "Testing Python imports..."
python -c "import ollama; print('✓ Ollama package OK')"
python -c "import rich; print('✓ Rich package OK')"

# Check Python version
python --version
# Should show: Python 3.11.x

# Check where Python is coming from
which python
# Should show a /nix/store/... path (not /usr/bin/python)
```

**What's happening:**
- `nix-shell` creates a temporary environment with exact versions
- Your global system is NOT changed
- When you leave the directory (cd ..), the environment deactivates
- This is reproducible - same environment on any NixOS computer
- Multiple projects can have different Python versions without conflicts!

**Troubleshooting:**

**Issue: "error: file 'nixpkgs' was not found"**
```bash
# Add nixpkgs channel
nix-channel --add https://nixos.org/channels/nixpkgs-unstable nixpkgs
nix-channel --update
```

**Issue: "direnv: error .envrc is blocked"**
```bash
# You forgot to allow it
direnv allow
```

**Issue: Packages won't import**
```bash
# Make sure you're in the nix-shell
nix-shell

# Check buildInputs in shell.nix
cat shell.nix | grep buildInputs
```

### 2.4 Create Minimal Test Script

Let's test if we can actually talk to Ollama:

```bash
# Create the test script
nano test-ollama-basic.py
```

Put this heavily-commented script in it:
```python
#!/usr/bin/env python3
"""
Minimal test script to verify Ollama connection

What this script does:
1. Tests if we can connect to the Ollama service
2. Tests if we can send a message and get a response

If both tests pass, you're ready to proceed!
"""

# Import the library we need
import ollama  # This lets us talk to Ollama

def test_connection():
    """
    Test if we can connect to the Ollama service
    
    Returns:
        True if successful, False if not
    """
    try:
        # Try to create a client that talks to Ollama
        client = ollama.Client()
        
        # Ask Ollama for list of available models
        # If this works, we know the connection is good
        models = client.list()
        
        # If we got here, connection worked!
        print(f"✓ Connected to Ollama successfully")
        
        # Count how many models are available
        model_count = len(models.get('models', []))
        print(f"✓ Available models: {model_count}")
        
        # Show what models we have
        if model_count > 0:
            print("  Models:")
            for model in models['models']:
                print(f"    - {model['name']}")
        
        return True
        
    except Exception as e:
        # If anything went wrong, print the error
        # Exception is Python's way of handling errors
        print(f"✗ Connection failed: {e}")
        print("  Hint: Is Ollama running? Check with: systemctl status ollama")
        return False

def test_chat():
    """
    Test if we can actually chat with a model
    
    Returns:
        True if successful, False if not
    """
    try:
        # Create a client
        client = ollama.Client()
        
        print("\n✓ Testing chat functionality...")
        print("  Sending message to tinyllama...")
        
        # Send a simple message to the AI
        # This is like talking to ChatGPT but local
        response = client.chat(
            model='tinyllama',  # Use the small test model
            messages=[{
                'role': 'user',  # We're the user
                'content': 'Say "test successful"'  # What we want it to say
            }]
        )
        
        # If we got here, chat worked!
        print(f"✓ Chat is working")
        
        # Get the response text
        response_text = response['message']['content']
        
        # Print first 100 characters of response
        print(f"  Response: {response_text[:100]}")
        
        return True
        
    except Exception as e:
        # If anything went wrong, print the error
        print(f"✗ Chat failed: {e}")
        
        # Give helpful hints based on the error
        if "'tinyllama' not found" in str(e):
            print("  Hint: Pull the model first:")
            print("        ollama pull tinyllama")
        else:
            print("  Hint: Check if Ollama is running:")
            print("        systemctl status ollama")
        
        return False

# This is the main part that runs when you execute the script
if __name__ == "__main__":
    # Print a header
    print("="*50)
    print("Testing Ollama CLI components")
    print("="*50)
    print()
    
    # Run both tests
    connection_ok = test_connection()
    chat_ok = test_chat()
    
    # Print summary
    print()
    print("="*50)
    
    if connection_ok and chat_ok:
        print("✓ All basic tests passed!")
        print("="*50)
        print()
        print("You're ready to proceed to the next phase.")
        exit(0)  # Exit with success code
    else:
        print("✗ Tests failed!")
        print("="*50)
        print()
        print("Please fix the errors above before proceeding.")
        exit(1)  # Exit with failure code
```

Save and exit.

### 2.5 Run Tests

```bash
# Make the script executable
# This tells the system it's okay to run this file
chmod +x test-ollama-basic.py

# Run the test
python test-ollama-basic.py
```

**Expected output if everything works:**
```
==================================================
Testing Ollama CLI components
==================================================

✓ Connected to Ollama successfully
✓ Available models: 2
  Models:
    - tinyllama:latest
    - llama3.2:latest

✓ Testing chat functionality...
  Sending message to tinyllama...
✓ Chat is working
  Response: Test successful! I'm working correctly and ready to help you.

==================================================
✓ All basic tests passed!
==================================================

You're ready to proceed to the next phase.
```

**If you see errors:**

**Error: "Connection failed: [Errno 111] Connection refused"**
```bash
# Solution: Ollama service isn't running
systemctl status ollama

# If not active, start it:
sudo systemctl start ollama

# Run test again
python test-ollama-basic.py
```

**Error: "Chat failed: model 'tinyllama' not found"**
```bash
# Solution: You haven't downloaded the model yet
ollama pull tinyllama

# Wait for download to complete
# Then run test again
python test-ollama-basic.py
```

**Error: "No module named 'ollama'"**
```bash
# Solution: You're not in the nix-shell environment
nix-shell

# Or reload direnv
direnv reload

# Then run test again
python test-ollama-basic.py
```

### 2.6 Create Automated Test Runner

Let's create a script that runs all tests automatically with pretty output:

```bash
# Create automated test script
nano run-all-tests.sh
```

```bash
#!/usr/bin/env bash
# Automated test runner
# This script runs all our tests and reports results
# It stops at the first error so you know what to fix

# Stop on first error
set -e

echo "================================"
echo "Automated Test Suite"
echo "================================"
echo ""

# Color codes for pretty output
# These make success green, errors red, etc.
RED='\033[0;31m'      # Red color
GREEN='\033[0;32m'    # Green color
YELLOW='\033[1;33m'   # Yellow color
NC='\033[0m'          # No Color (reset)

# Functions to print colored messages
success() {
    echo -e "${GREEN}✓${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
}

info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Test 1: Check if we're in nix-shell
echo "Test 1: Environment Check"
if python -c "import ollama" 2>/dev/null; then
    success "Nix shell environment loaded"
else
    error "Not in nix-shell"
    info "Fix: Run 'nix-shell' or 'direnv reload'"
    exit 1
fi
echo ""

# Test 2: Check if Ollama service is running
echo "Test 2: Ollama Service"
if systemctl is-active --quiet ollama; then
    success "Ollama service is running"
else
    error "Ollama service not running"
    info "Fix: sudo systemctl start ollama"
    exit 1
fi
echo ""

# Test 3: Check if we can reach Ollama API
echo "Test 3: Ollama API"
if curl -s http://localhost:11434/api/tags | grep -q "models"; then
    success "Ollama API is responding"
else
    error "Ollama API not responding"
    info "Check: systemctl status ollama"
    exit 1
fi
echo ""

# Test 4: Check if models are available
echo "Test 4: Model Availability"
MODEL_COUNT=$(ollama list | tail -n +2 | wc -l)
if [ "$MODEL_COUNT" -gt 0 ]; then
    success "Found $MODEL_COUNT model(s)"
    info "Available models:"
    ollama list | tail -n +2 | while read line; do
        echo "    $(echo $line | awk '{print $1}')"
    done
else
    error "No models found"
    info "Fix: ollama pull tinyllama"
    exit 1
fi
echo ""

# Test 5: Run Python tests
echo "Test 5: Python Integration"
if python test-ollama-basic.py; then
    success "Python tests passed"
else
    error "Python tests failed"
    info "Check the error messages above"
    exit 1
fi
echo ""

# Final Summary
echo "================================"
success "All tests passed!"
echo "================================"
echo ""
echo "Your test environment is working correctly."
echo "You can now:"
echo "  1. Proceed to Phase 3 (RAG system testing)"
echo "  2. Or start building your own scripts here"
echo ""
```

Save, make executable, and run:
```bash
chmod +x run-all-tests.sh
./run-all-tests.sh
```

**Success Criteria for Phase 2:**
- [ ] Nix shell loads without errors
- [ ] Python packages import successfully
- [ ] Connection test passes
- [ ] Chat test gets a response
- [ ] Automated test script passes all checks

**If any test fails:**
1. Read the error message carefully
2. Follow the "Fix:" suggestions
3. Run the tests again
4. Don't proceed until all tests pass!

---

## Phase 3: Test RAG System (Isolated) (30 minutes)

**RAG = Retrieval-Augmented Generation**

What this means in plain English: The AI can search through your documents (code, notes, etc.) to answer questions. Like giving the AI a photographic memory of your project.

### Why RAG is Cool
- Ask: "How does authentication work?" → AI searches your code and explains
- Ask: "What API endpoints do I have?" → AI finds them in your files
- Ask: "Explain this error" → AI has context from your whole project

### 3.1 Add RAG Dependencies to Test Shell

Update your `shell.nix` to include RAG packages:
```bash
cd ~/test-ollama-cli
nano shell.nix
```

Update it to include RAG packages:
```nix
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    # Previous packages (keep these)
    python311
    python311Packages.ollama
    python311Packages.rich
    
    # NEW: RAG-related packages
    # These let us store and search documents
    python311Packages.chromadb          # Vector database (stores document "meanings")
    python311Packages.langchain         # Framework for working with LLMs
    python311Packages.langchain-community  # Extra LangChain tools
    python311Packages.sentence-transformers  # Converts text to numbers for searching
  ];
  
  shellHook = ''
    echo "✓ RAG environment loaded"
    echo "  ChromaDB: Available"
    echo "  LangChain: Available"
  '';
}
```

Reload the environment:
```bash
# Exit and re-enter, or:
direnv reload

# Or manually:
nix-shell
```

### 3.2 Test RAG Initialization

Create a detailed test script:
```bash
nano test-rag.py
```

Put this heavily-commented script:
```python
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
        
        if results['documents'] and "NixOS" in results# Complete Testing Guide - Ollama CLI & TUI Setup

Test each component safely before full system deployment.

## Phase 0: Backup Current System

### Create System Snapshot
```bash
# Create backup directory with today's date
mkdir -p ~/backups/ollama-setup-$(date +%Y%m%d)

# Backup current NixOS configuration files
# This copies ALL your system config files safely
sudo cp -r /etc/nixos ~/backups/ollama-setup-$(date +%Y%m%d)/

# List all previous system versions (called "generations")
# NixOS keeps old versions so you can go back if needed
nixos-rebuild list-generations | tee ~/backups/ollama-setup-$(date +%Y%m%d)/generations.txt

# Save the current version number for easy rollback
CURRENT_GEN=$(nixos-rebuild list-generations | grep current | awk '{print $1}')
echo "Current generation: $CURRENT_GEN" > ~/backups/ollama-setup-$(date +%Y%m%d)/rollback-info.txt

echo "✓ Backup complete! Stored in ~/backups/ollama-setup-$(date +%Y%m%d)/"
```

### Emergency Rollback Commands
**Save these commands! You'll need them if something breaks.**

```bash
# Go back to the previous system version (safest option)
sudo nixos-rebuild switch --rollback

# Go back to a specific version (replace N with the generation number)
sudo nixos-rebuild switch --switch-generation N

# Emergency: If system won't boot:
# 1. Restart your computer
# 2. When you see the GRUB menu (text menu at boot)
# 3. Select "NixOS - Configuration X (older date)"
# 4. Your system will boot with the old configuration
```

## Phase 1: Test Ollama Service (Isolated)

### 1.1 Create Test Configuration

First, we'll test ONLY Ollama, nothing else.

Create a new file: `/etc/nixos/test-ollama.nix`
```bash
# Create the test file
sudo nano /etc/nixos/test-ollama.nix
```

Put this in the file:
```nix
# This is a NixOS module - it tells the system how to set up Ollama
{ config, pkgs, ... }:

{
  # Enable the Ollama service
  services.ollama = {
    enable = true;  # Turn on Ollama
    acceleration = null;  # Use CPU only for now (safer for testing)
    listenAddress = "127.0.0.1:11434";  # Only listen on local computer
  };
}
```

### 1.2 Test Build Without Applying

**IMPORTANT: These commands won't actually change your system yet!**

```bash
# Step 1: Check if the configuration has any syntax errors
# This just reads the file and checks for mistakes
sudo nixos-rebuild dry-build --show-trace

# Step 2: Build the configuration but DON'T activate it
# This downloads packages but doesn't change your system
sudo nixos-rebuild build --show-trace

# Step 3: Look at what was built
# You'll see a path like /nix/store/xxxxx-nixos-system-hostname/
ls -la result/
```

**What to expect:**
- If you see errors → Fix the syntax in test-ollama.nix
- If it builds successfully → Continue to next step
- If downloads fail → Check your internet connection

### 1.3 Test in Temporary System

**This is the safe testing step! Changes will disappear on reboot.**

```bash
# Apply the configuration TEMPORARILY
# This means: "Use this config now, but go back to old config on reboot"
sudo nixos-rebuild test -I nixos-config=/etc/nixos/test-ollama.nix

# Check if Ollama is running
# You should see "active (running)" in green
systemctl status ollama

# Test if Ollama API is working
# You should see JSON output with "models" in it
curl http://localhost:11434/api/tags

# If something breaks, just reboot - it won't persist!
```

**Success looks like:**
```
● ollama.service - Ollama Service
   Loaded: loaded
   Active: active (running)
```

**Failure looks like:**
```
● ollama.service - Ollama Service
   Loaded: loaded
   Active: failed
```

If failed: Check logs with `journalctl -u ollama -n 50`

### 1.4 Full Ollama Functional Test

```bash
# Pull a small test model (only 637MB, fast to download)
ollama pull tinyllama

# Test if it works - ask it a simple question
ollama run tinyllama "Hello, how are you?"

# You should see a response from the AI
# If this works, try your preferred model
ollama pull llama3.2

# Test again with the better model
ollama run llama3.2 "Write a haiku about testing"
```

**What each command does:**
- `ollama pull` - Downloads an AI model to your computer
- `ollama run` - Talks to the AI model with your question
- `ollama list` - Shows all models you've downloaded

### 1.5 Verify and Commit (if successful)

**Only do this if ALL tests above passed!**

```bash
# Make the change permanent (will survive reboots)
sudo nixos-rebuild switch -I nixos-config=/etc/nixos/test-ollama.nix

# Or, better: add it to your main config
# This creates a module structure (more organized)
sudo mkdir -p /etc/nixos/modules
sudo cp /etc/nixos/test-ollama.nix /etc/nixos/modules/ollama.nix

# Then edit your main configuration.nix to import it
sudo nano /etc/nixos/configuration.nix
# Add this line in the imports section:
#   ./modules/ollama.nix
```

**Success Criteria Checklist:**
- [ ] `systemctl status ollama` shows "active (running)"
- [ ] `curl http://localhost:11434/api/tags` returns JSON
- [ ] `ollama list` shows your installed models
- [ ] `ollama run tinyllama "test"` gives a response

**Rollback if:**
- [ ] Service shows "failed" status
- [ ] Can't connect to API
- [ ] System feels slow or unstable
- [ ] Any errors in `journalctl -u ollama`

## Phase 2: Test Custom CLI (User Space)

**Good news: This phase can't break your system! It's just testing in your home folder.**

### 2.1 Create Isolated Test Directory

```bash
# Create a test directory (NOT the final location)
# We're testing first in a safe place
mkdir -p ~/test-ollama-cli
cd ~/test-ollama-cli

echo "✓ Test directory created"
```

### 2.2 Create Minimal shell.nix

Create a simple test environment first:

```bash
# Create the file
nano shell.nix
```

Put this in it:
```nix
# This file tells Nix what packages to provide
# Think of it like a "requirements.txt" but for everything
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  # List of packages we need
  buildInputs = with pkgs; [
    python311                      # Python version 3.11
    python311Packages.ollama       # Python library to talk to Ollama
    python311Packages.rich         # Library for pretty terminal output
  ];
  
  # This code runs when you enter the environment
  shellHook = ''
    echo "✓ Test environment loaded"
    echo "Python version: $(python --version)"
    echo "Ready to test!"
  '';
}
```

### 2.3 Test Nix Shell

```bash
# Create direnv configuration
# direnv automatically loads the environment when you cd into this folder
echo "use nix" > .envrc

# Tell direnv it's okay to use this directory
direnv allow

# The environment should auto-load now
# You'll see: "✓ Test environment loaded"

# If it didn't auto-load, do it manually:
nix-shell

# Test that Python packages are available
# Each command should print "OK" if working
python -c "import ollama; print('✓ Ollama package OK')"
python -c "import rich; print('✓ Rich package OK')"
```

**What's happening:**
- `nix-shell` creates a temporary environment with exact versions
- Your global system is NOT changed
- When you leave the directory, the environment deactivates
- This is reproducible - same environment on any NixOS computer

### 2.4 Create Minimal Test Script

Let's test if we can actually talk to Ollama:

```bash
# Create the test script
nano test-ollama-basic.py
```

Put this in it:
```python
#!/usr/bin/env python3
"""
Minimal test script to verify Ollama connection
This script tests two things:
1. Can we connect to the Ollama service?
2. Can we send a message and get a response?
"""
import ollama  # Import the Ollama library

def test_connection():
    """
    Test if we can connect to the Ollama service
    Returns True if successful, False if not
    """
    try:
        # Create a client to talk to Ollama
        client = ollama.Client()
        
        # Ask Ollama for list of available models
        models = client.list()
        
        # If we got here, connection worked!
        print(f"✓ Connected to Ollama successfully")
        print(f"✓ Available models: {len(models.get('models', []))}")
        return True
        
    except Exception as e:
        # If anything went wrong, print the error
        print(f"✗ Connection failed: {e}")
        return False

def test_chat():
    """
    Test if we can actually chat with a model
    Returns True if successful, False if not
    """
    try:
        # Create a client
        client = ollama.Client()
        
        # Send a simple message to the AI
        response = client.chat(
            model='tinyllama',  # Use the small test model
            messages=[{'role': 'user', 'content': 'Say "test successful"'}]
        )
        
        # If we got here, chat worked!
        print(f"✓ Chat is working")
        # Print first 100 characters of response
        print(f"Response: {response['message']['content'][:100]}")
        return True
        
    except Exception as e:
        # If anything went wrong, print the error
        print(f"✗ Chat failed: {e}")
        print("Hint: Make sure you ran 'ollama pull tinyllama' first")
        return False

if __name__ == "__main__":
    # This runs when you execute the script
    print("Testing Ollama CLI components...")
    print()
    
    # Run both tests
    if test_connection() and test_chat():
        print("\n✓ All basic tests passed! You're ready to proceed.")
        exit(0)  # Exit with success code
    else:
        print("\n✗ Tests failed! Check the errors above.")
        exit(1)  # Exit with failure code
```

### 2.5 Run Tests

```bash
# Make the script executable
chmod +x test-ollama-basic.py

# Run the test
python test-ollama-basic.py
```

**Expected output if working:**
```
Testing Ollama CLI components...

✓ Connected to Ollama successfully
✓ Available models: 2
✓ Chat is working
Response: Test successful! I'm working correctly.

✓ All basic tests passed! You're ready to proceed.
```

**If you see errors:**

**Error: "Connection failed"**
- Solution: Check if Ollama is running: `systemctl status ollama`
- Start it: `sudo systemctl start ollama`

**Error: "Chat failed: model 'tinyllama' not found"**
- Solution: Pull the model first: `ollama pull tinyllama`

**Error: "import ollama: No module named 'ollama'"**
- Solution: Make sure you're in the nix-shell: `nix-shell`

### 2.6 Automated Test Runner

Let's create a script that runs all tests automatically:

```bash
# Create automated test script
nano run-all-tests.sh
```

Put this in it:
```bash
#!/usr/bin/env bash
# Automated test runner
# This script runs all our tests and reports results

# Stop on first error
set -e

echo "================================"
echo "Automated Test Suite"
echo "================================"
echo ""

# Color codes for pretty output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print success message
success() {
    echo -e "${GREEN}✓${NC} $1"
}

# Function to print error message  
error() {
    echo -e "${RED}✗${NC} $1"
}

# Function to print info message
info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Test 1: Check if we're in nix-shell
echo "Test 1: Environment Check"
if python -c "import ollama" 2>/dev/null; then
    success "Nix shell environment loaded"
else
    error "Not in nix-shell. Run: nix-shell"
    exit 1
fi
echo ""

# Test 2: Check if Ollama service is running
echo "Test 2: Ollama Service"
if systemctl is-active --quiet ollama; then
    success "Ollama service is running"
else
    error "Ollama service not running"
    info "Start it with: sudo systemctl start ollama"
    exit 1
fi
echo ""

# Test 3: Check if we can reach Ollama API
echo "Test 3: Ollama API"
if curl -s http://localhost:11434/api/tags | grep -q "models"; then
    success "Ollama API is responding"
else
    error "Ollama API not responding"
    exit 1
fi
echo ""

# Test 4: Run Python tests
echo "Test 4: Python Integration"
if python test-ollama-basic.py; then
    success "Python tests passed"
else
    error "Python tests failed"
    exit 1
fi
echo ""

echo "================================"
success "All tests passed!"
echo "================================"
echo ""
echo "You're ready to proceed to the next phase."
```

Make it executable and run:
```bash
chmod +x run-all-tests.sh
./run-all-tests.sh
```

**Success Criteria:**
- [ ] Nix shell loads without errors
- [ ] Python packages import successfully
- [ ] Connection test passes
- [ ] Chat test responds
- [ ] Automated test script passes

## Phase 3: Test RAG System (Isolated)

**RAG = Retrieval-Augmented Generation**
This lets the AI search through your documents to answer questions.

### 3.1 Add RAG Dependencies to Test Shell

Update your `shell.nix`:
```nix
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    # Previous packages
    python311
    python311Packages.ollama
    python311Packages.rich
    
    # NEW: RAG-related packages
    python311Packages.chromadb          # Vector database for storing documents
    python311Packages.langchain         # Framework for LLM applications
    python311Packages.langchain-community  # Community extensions
    python311Packages.sentence-transformers  # For text embeddings
    
    # NEW: TUI-related packages
    python311Packages.textual  # TUI framework - makes pretty terminals
  ];
  
  shellHook = ''
    echo "✓ RAG and TUI environment loaded"
  '';
}
```

Reload the environment:
```bash
# Exit and re-enter, or:
direnv reload
```

### 3.2 Test RAG Initialization

Create a test script:
```bash
nano test-rag.py
```

Put this in it:
```python
#!/usr/bin/env python3
"""
Test script for RAG (Retrieval-Augmented Generation) system
RAG lets the AI search through documents to answer questions

What this tests:
1. Can we create a document database?
2. Can we add documents to it?
3. Can we search the documents?
"""
import chromadb  # The database for storing documents
from chromadb.config import Settings
from pathlib import Path

def test_chromadb():
    """
    Test ChromaDB initialization and basic operations
    ChromaDB stores documents and lets us search them later
    """
    try:
        # Create a test storage directory
        test_dir = Path("./test-rag-storage")
        test_dir.mkdir(exist_ok=True)  # Create if doesn't exist
        
        print("Step 1: Creating database...")
        # Initialize ChromaDB client
        # This creates a database in our test directory
        client = chromadb.Client(Settings(
            persist_directory=str(test_dir)
        ))
        print("✓ Database created")
        
        print("\nStep 2: Creating collection...")
        # Create a collection (like a table in SQL)
        collection = client.get_or_create_collection("test")
        print("✓ Collection created")
        
        print("\nStep 3: Adding test document...")
        # Add a test document to the collection
        collection.add(
            documents=["This is a test document about cats. Cats are great pets."],
            metadatas=[{"source": "test", "topic": "cats"}],  # Extra info about the doc
            ids=["test1"]  # Unique ID for this document
        )
        print("✓ Document added")
        
        print("\nStep 4: Querying database...")
        # Try to search for documents about cats
        results = collection.query(
            query_texts=["Tell me about cats"],  # What we're searching for
            n_results=1  # How many results we want
        )
        print("✓ Query successful")
        
        # Check if we got results
        if results['documents'] and results['documents'][0]:
            print(f"\nFound document: {results['documents'][0][0][:100]}...")
            print("✓ ChromaDB is working correctly")
            return True
        else:
            print("✗ No results found")
            return False
        
    except Exception as e:
        # If anything went wrong, print the error
        print(f"✗ ChromaDB test failed: {e}")
        return False

def test_document_indexing():
    """
    Test indexing multiple documents
    This is more realistic - usually you'd index many documents
    """
    try:
        print("\n\nTesting multiple document indexing...")
        
        test_dir = Path("./test-rag-storage")
        client = chromadb.Client(Settings(persist_directory=str(test_dir)))
        collection = client.get_or_create_collection("multi_test")
        
        # Sample documents about different topics
        documents = [
            "Python is a programming language. It's great for beginners.",
            "NixOS is a Linux distribution. It uses declarative configuration.",
            "Machine learning is a type of AI. It learns from data.",
        ]
        
        print("Adding 3 documents...")
        # Add all documents at once
        collection.add(
            documents=documents,
            ids=[f"doc{i}" for i in range(len(documents))],  # doc0, doc1, doc2
            metadatas=[{"index": i} for i in range(len(documents))]
        )
        print("✓ All documents added")
        
        # Test searching
        print("\nSearching for 'programming'...")
        results = collection.query(
            query_texts=["programming"],
            n_results=1
        )
        
        if results['documents'] and "Python" in results['documents'][0][0]:
            print("✓ Found correct document about Python")
            return True
        else:
            print("✗ Search didn't find expected document")
            return False
            
    except Exception as e:
        print(f"✗ Multi-document test failed: {e}")
        return False

if __name__ == "__main__":
    print("================================")
    print("RAG System Tests")
    print("================================\n")
    
    # Run both tests
    test1 = test_chromadb()
    test2 = test_document_indexing()
    
    print("\n================================")
    if test1 and test2:
        print("✓ All RAG tests passed!")
        print("================================")
        exit(0)
    else:
        print("✗ Some RAG tests failed")
        print("================================")
        exit(1)
```

Run the test:
```bash
python test-rag.py
```

**Expected output:**
```
================================
RAG System Tests
================================

Step 1: Creating database...
✓ Database created

Step 2: Creating collection...
✓ Collection created

Step 3: Adding test document...
✓ Document added

Step 4: Querying database...
✓ Query successful

Found document: This is a test document about cats. Cats are great pets.
✓ ChromaDB is working correctly

Testing multiple document indexing...
Adding 3 documents...
✓ All documents added

Searching for 'programming'...
✓ Found correct document about Python

================================
✓ All RAG tests passed!
================================
```

**Success Criteria:**
- [ ] ChromaDB initializes without errors
- [ ] Documents can be added
- [ ] Queries return expected results
- [ ] Multiple documents work correctly

**Common issues:**

**Error: "No module named 'chromadb'"**
- Solution: Reload nix-shell with updated shell.nix

**Error: "Permission denied" on test-rag-storage**
- Solution: Check directory permissions: `ls -la test-rag-storage`

## Phase 4: Test TUI (Text User Interface)

The TUI is the pretty terminal interface with colors and buttons.

### 4.1 Add TUI Dependencies

Update `shell.nix` one more time:
```nix
buildInputs = with pkgs; [
  # All previous packages...
  python311Packages.textual  # TUI framework - makes pretty terminals
  python311Packages.rich      # Rich text formatting
];
```

Reload:
```bash
direnv reload
```

### 4.2 Create Minimal TUI Test

Let's test if Textual works before building the full TUI:

```bash
nano test-tui-minimal.py
```

Put this in it:
```python
#!/usr/bin/env python3
"""
Minimal TUI test
This tests if the Textual library works on your system

What you should see:
- A header at the top
- A message in the middle
- A button you can click
- A footer at the bottom with keyboard shortcuts
"""
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Label, Button
from textual.containers import Container

class MinimalTestApp(App):
    """
    A super simple test app
    This just shows basic UI elements to verify Textual works
    """
    
    # CSS styling for the app (makes it look pretty)
    CSS = """
    Container {
        align: center middle;
        height: 100%;
    }
    
    Label {
        margin: 2;
        padding: 2;
        background: $primary;
        color: $text;
        text-align: center;
    }
    
    Button {
        margin: 1;
    }
    """
    
    def compose(self) -> ComposeResult:
        """
        This method defines what widgets to show
        Think of it like building with LEGO blocks
        """
        # Add a header (top bar)
        yield Header()
        
        # Add a container to hold our content
        with Container():
            # Add a label (text message)
            yield Label("✓ TUI Test - If you see this, Textual is working!")
            
            # Add a button
            yield Button("Click me to test!", id="test-btn")
        
        # Add a footer (bottom bar with keyboard shortcuts)
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """
        This runs when you click the button
        """
        if event.button.id == "test-btn":
            # Change the button text
            event.button.label = "✓ Button works!"
            # Exit after 1 second
            self.exit(message="Button test successful!")

def main():
    """Run the test app"""
    print("Starting TUI test...")
    print("You should see a pretty terminal interface.")
    print("Press Ctrl+Q to quit, or click the button.")
    print()
    
    # Create and run the app
    app = MinimalTestApp()
    result = app.run()
    
    # Print the result after app exits
    print(f"\n✓ TUI test result: {result}")
    print("If you saw the interface, Textual is working!")

if __name__ == "__main__":
    main()
```

Run the test:
```bash
python test-tui-minimal.py
```

**What you should see:**
- A blue header bar at top
- A message in the center
- A button
- A bottom bar showing "Ctrl+Q to quit"

**Try these:**
- Click the button (it should change text)
- Press Ctrl+Q (should quit cleanly)
- Resize your terminal (UI should adapt)

**Success Criteria:**
- [ ] TUI launches without errors
- [ ] UI elements render correctly
- [ ] Button responds to clicks
- [ ] Can exit cleanly (Ctrl+Q)
- [ ] No display glitches

**Troubleshooting:**

**Issue: "No module named 'textual'"**
- Solution: Make sure shell.nix has textual package
- Reload: `direnv reload`

**Issue: Weird characters or broken display**
- Solution: Your terminal might not support colors
- Check: `echo $TERM` (should be xterm-256color or similar)
- Fix: Use a modern terminal (kitty, alacritty, or gnome-terminal)

**Issue: TUI is tiny or huge**
- Solution: Resize your terminal
- Minimum size: 80 columns x 24 rows
- Check size: `tput cols` and `tput lines`

### 4.3 Test Interactive TUI Features

Now let's test more complex features:

```bash
nano test-tui-interactive.py
```

```python
#!/usr/bin/env python3
"""
Interactive TUI test
Tests keyboard input, tabs, and scrolling
"""
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, RichLog, TabbedContent, TabPane
from textual.containers import Container

class InteractiveTestApp(App):
    """Test app with more interactive features"""
    
    CSS = """
    RichLog {
        height: 1fr;
        border: solid green;
    }
    
    Input {
        dock: bottom;
    }
    """
    
    def compose(self) -> ComposeResult:
        yield Header()
        
        # Tabs to test tab switching
        with TabbedContent():
            with TabPane("Chat Test"):
                yield RichLog(id="log")
            
            with TabPane("Info"):
                yield RichLog(id="info")
        
        yield Input(placeholder="Type something and press Enter", id="input")
        yield Footer()
    
    def on_mount(self) -> None:
        """Run when app starts"""
        log = self.query_one("#log", RichLog)
        log.write("[bold green]✓ TUI loaded![/bold green]")
        log.write("Type in the box below and press Enter.")
        log.write("Try switching tabs, scrolling, and typing.")
        
        info = self.query_one("#info", RichLog)
        info.write("[yellow]Test Info[/yellow]")
        info.write("• Tabs work if you can see this")
        info.write("• Scrolling works if text goes off screen")
        info.write("• Input works if typing shows up")
    
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Run when you press Enter in the input box"""
        log = self.query_one("#log", RichLog)
        log.write(f"[cyan]You typed:[/cyan] {event.value}")
        
        # Clear the input
        event.input.value = ""
        
        # Test command
        if "quit" in event.value.lower():
            self.exit("User quit")

if __name__ == "__main__":
    print("Starting interactive TUI test...")
    print("Test these features:")
    print("1. Type in the input box and press Enter")
    print("2. Click the 'Info' tab")
    print("3. Scroll up and down")
    print("4. Type 'quit' to exit")
    print()
    
    app = InteractiveTestApp()
    result = app.run()
    print(f"\n✓ Interactive test complete: {result}")
```

Run it:
```bash
python test-tui-interactive.py
```

**Test checklist:**
- [ ] Can type in input box
- [ ] Pressing Enter shows your message
- [ ] Can switch between tabs
- [ ] Can scroll through messages
- [ ] Typing "quit" exits the app

## Phase 5: Test OpenCode (System Package)

Now we test OpenCode, which is a system package (not user-space).

### 5.1 Create Test Configuration

Create `/etc/nixos/test-opencode.nix`:
```bash
sudo nano /etc/nixos/test-opencode.nix
```

```nix
# This adds OpenCode to your system
# We're keeping your existing Ollama config
{ config, pkgs, ... }:

{
  # Import your working Ollama config
  imports = [
    ./test-ollama.nix  # This is from Phase 1
  ];
  
  # Add OpenCode package
  environment.systemPackages = with pkgs; [
    opencode  # The AI coding assistant
  ];
}
```

### 5.2 Test Build (Safe!)

```bash
# Test build without applying
# This downloads OpenCode but doesn't install it yet
sudo nixos-rebuild build -I nixos-config=/etc/nixos/test-opencode.nix --show-trace

# If that works, test temporarily (will revert on reboot)
sudo nixos-rebuild test -I nixos-config=/etc/nixos/test-opencode.nix

# Verify opencode command is available
which opencode  # Should show: /nix/store/.../bin/opencode

# Check version
opencode --version
```

### 5.3 Test OpenCode Functionality

Create a test project:
```bash
# Create test directory
mkdir -p ~/test-opencode-project
cd ~/test-opencode-project

# Create a simple Python file to test with
cat > test.py << 'EOF'
# Simple Python script for testing OpenCode
def hello():
    """Print a greeting"""
    print("Hello, World!")

def add_numbers(a, b):
    """Add two numbers"""
    return a + b

if __name__ == "__main__":
    hello()
    result = add_numbers(5, 3)
    print(f"5 + 3 = {result}")
EOF

# Create AGENTS.md (tells OpenCode about your project)
cat > AGENTS.md << 'EOF'
# Test Project

## Overview
Simple Python script for testing OpenCode functionality.

## Language
Python 3

## What the code does
- hello() function prints a greeting
- add_numbers() function adds two numbers
- Main block runs both functions

## Testing Notes
Just a test to verify OpenCode works with Ollama.
EOF
```

Configure OpenCode to use Ollama:
```bash
# Create OpenCode config directory
mkdir -p ~/.opencode

# Create config file
cat > ~/.opencode/config.json << 'EOF'
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "tinyllama"
  },
  "editor": "nano",
  "theme": "dark"
}
EOF

echo "✓ OpenCode configured for Ollama"
```

Test OpenCode:
```bash
# Test 1: Simple prompt
echo "Testing OpenCode with simple prompt..."
opencode --prompt "Explain what this code does"

# You should see OpenCode analyze test.py and explain it
# If this works, OpenCode is properly connected to Ollama

# Test 2: Check if it reads AGENTS.md
opencode --prompt "What is this project about?"

# It should mention it's a test project (from AGENTS.md)

# Test 3: Interactive mode (optional)
# This opens an interactive session
# Type 'exit' to quit
opencode
```

**Expected behavior:**
1. OpenCode connects to Ollama
2. Reads your project files
3. Uses AGENTS.md for context
4. Responds to your prompts

**Success Criteria:**
- [ ] `opencode --version` shows version number
- [ ] `opencode --prompt "test"` connects to Ollama
- [ ] OpenCode reads AGENTS.md correctly
- [ ] Responses are relevant to your code

**Common Issues:**

**Error: "command not found: opencode"**
- Solution: Make sure you ran `nixos-rebuild test`
- Or add to PATH: `export PATH="/nix/store/...-opencode-.../bin:$PATH"`

**Error: "Failed to connect to Ollama"**
- Solution: Check Ollama is running: `systemctl status ollama`
- Check config: `cat ~/.opencode/config.json`
- Verify URL: `curl http://127.0.0.1:11434/api/tags`

**Error: "Model 'tinyllama' not found"**
- Solution: Pull the model: `ollama pull tinyllama`

## Phase 6: Integration Testing

Now we test everything together!

### 6.1 Complete Integration Test Script

Create a comprehensive test script:
```bash
cd ~/test-ollama-cli
nano test-complete-integration.sh
```

```bash
#!/usr/bin/env bash
# Complete Integration Test Suite
# This tests all components working together

# Stop on any error
set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions for pretty output
header() {
    echo ""
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

success() {
    echo -e "${GREEN}✓${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
}

info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Start testing
header "Complete Integration Test Suite"
echo "This will test all components together"
echo ""

# Test 1: System Check
header "Test 1: System Prerequisites"

info "Checking NixOS..."
if [ -f /etc/NIXOS ]; then
    success "Running on NixOS"
else
    error "Not running on NixOS"
    exit 1
fi

info "Checking direnv..."
if command -v direnv &> /dev/null; then
    success "direnv installed"
else
    error "direnv not found"
    info "Install with: nix-env -iA nixpkgs.direnv"
    exit 1
fi

# Test 2: Ollama Service
header "Test 2: Ollama Service"

info "Checking if Ollama service is running..."
if systemctl is-active --quiet ollama; then
    success "Ollama service active"
else
    error "Ollama service not running"
    info "Start with: sudo systemctl start ollama"
    exit 1
fi

info "Testing Ollama API..."
if curl -s http://localhost:11434/api/tags | grep -q "models"; then
    success "Ollama API responding"
else
    error "Ollama API not responding"
    exit 1
fi

info "Checking for models..."
MODEL_COUNT=$(ollama list | tail -n +2 | wc -l)
if [ "$MODEL_COUNT" -gt 0 ]; then
    success "Found $MODEL_COUNT model(s)"
else
    error "No models found"
    info "Pull a model with: ollama pull tinyllama"
    exit 1
fi

# Test 3: Python Environment
header "Test 3: Python Environment"

info "Checking Python version..."
PYTHON_VERSION=$(python --version 2>&1)
success "Python: $PYTHON_VERSION"

info "Checking Python packages..."
python -c "import ollama" 2>/dev/null && success "ollama package available" || (error "ollama package missing" && exit 1)
python -c "import rich" 2>/dev/null && success "rich package available" || (error "rich package missing" && exit 1)
python -c "import chromadb" 2>/dev/null && success "chromadb package available" || (error "chromadb package missing" && exit 1)
python -c "import textual" 2>/dev/null && success "textual package available" || (error "textual package missing" && exit 1)

# Test 4: Basic Python CLI
header "Test 4: Python CLI Tests"

info "Running basic CLI test..."
if python test-ollama-basic.py; then
    success "Python CLI test passed"
else
    error "Python CLI test failed"
    exit 1
fi

# Test 5: RAG System
header "Test 5: RAG System"

info "Running RAG tests..."
if python test-rag.py; then
    success "RAG system test passed"
else
    error "RAG system test failed"
    exit 1
fi

# Test 6: TUI
header "Test 6: TUI System"

info "Checking TUI packages..."
if python -c "from textual.app import App" 2>/dev/null; then
    success "TUI packages available"
else
    error "TUI packages missing"
    exit 1
fi

# Test 7: OpenCode
header "Test 7: OpenCode Integration"

info "Checking if OpenCode is installed..."
if command -v opencode &> /dev/null; then
    success "OpenCode installed"
    
    info "Checking OpenCode version..."
    OPENCODE_VERSION=$(opencode --version 2>&1 || echo "unknown")
    success "OpenCode version: $OPENCODE_VERSION"
    
    info "Checking OpenCode configuration..."
    if [ -f ~/.opencode/config.json ]; then
        success "OpenCode configured"
    else
        info "OpenCode not configured (this is okay)"
    fi
else
    info "OpenCode not installed (optional)"
fi

# Test 8: File System
header "Test 8: File System Check"

info "Checking storage directories..."
[ -d ~/.ollama-cli ] && success "~/.ollama-cli exists" || info "~/.ollama-cli not created yet (okay)"
[ -d ~/test-ollama-cli ] && success "~/test-ollama-cli exists" || error "Test directory missing"

info "Checking test files..."
[ -f test-ollama-basic.py ] && success "test-ollama-basic.py exists" || error "Test script missing"
[ -f test-rag.py ] && success "test-rag.py exists" || error "RAG test missing"
[ -f shell.nix ] && success "shell.nix exists" || error "shell.nix missing"
[ -f .envrc ] && success ".envrc exists" || error ".envrc missing"

# Final Summary
header "Test Summary"

echo ""
success "All integration tests passed!"
echo ""
echo -e "${GREEN}✓${NC} System is ready for production deployment"
echo ""
echo "Next steps:"
echo "  1. Review all test results above"
echo "  2. If everything passed, proceed to Phase 7"
echo "  3. Create a system backup before final deployment"
echo "  4. Deploy with: sudo nixos-rebuild switch"
echo ""
# Complete Testing Guide - Ollama CLI & TUI Setup

Test each component safely before full system deployment.

## Phase 0: Backup Current System

### Create System Snapshot
```bash
# Create backup directory
mkdir -p ~/backups/ollama-setup-$(date +%Y%m%d)

# Backup current NixOS configuration
sudo cp -r /etc/nixos ~/backups/ollama-setup-$(date +%Y%m%d)/

# List current generations
nixos-rebuild list-generations | tee ~/backups/ollama-setup-$(date +%Y%m%d)/generations.txt

# Note current generation number
CURRENT_GEN=$(nixos-rebuild list-generations | grep current | awk '{print $1}')
echo "Current generation: $CURRENT_GEN" > ~/backups/ollama-setup-$(date +%Y%m%d)/rollback-info.txt
```

### Emergency Rollback Commands
Save these for quick recovery:
```bash
# Rollback to previous generation
sudo nixos-rebuild switch --rollback

# Or boot specific generation (replace N with generation number)
sudo nixos-rebuild switch --switch-generation N

# From GRUB menu: Select "NixOS - Configuration X (date)" to boot old config
```

## Phase 1: Test Ollama Service (Isolated)

### 1.1 Create Test Configuration

Create `/etc/nixos/test-ollama.nix`:
```nix
{ config, pkgs, ... }:

{
  # ONLY Ollama, nothing else
  services.ollama = {
    enable = true;
    acceleration = null;  # Start with CPU-only for safety
    listenAddress = "127.0.0.1:11434";
  };
}
```

### 1.2 Test Build Without Applying

```bash
# Dry run - see what would change
sudo nixos-rebuild dry-build --show-trace

# Build without switching
sudo nixos-rebuild build --show-trace

# Check the build result
ls -la /nix/store/*-nixos-system-*/
```

### 1.3 Test in Temporary System

```bash
# Test without making it default
sudo nixos-rebuild test -I nixos-config=/etc/nixos/test-ollama.nix

# Verify Ollama is running
systemctl status ollama

# Test Ollama API
curl http://localhost:11434/api/tags

# If something breaks, just reboot - it won't persist
```

### 1.4 Full Ollama Functional Test

```bash
# Pull a small model
ollama pull tinyllama  # Only 637MB, fast to test

# Test chat
ollama run tinyllama "Hello, how are you?"

# If working, try your preferred model
ollama pull llama3.2

# Test again
ollama run llama3.2 "Write a haiku about testing"
```

### 1.5 Verify and Commit (if successful)

```bash
# If everything works, make it permanent
sudo nixos-rebuild switch -I nixos-config=/etc/nixos/test-ollama.nix

# Or add to main config
sudo cp /etc/nixos/test-ollama.nix /etc/nixos/modules/ollama.nix
# Then import in configuration.nix
```

**Success Criteria:**
- ✓ `systemctl status ollama` shows active
- ✓ `curl http://localhost:11434/api/tags` returns JSON
- ✓ `ollama list` shows installed models
- ✓ `ollama run tinyllama "test"` responds

**Rollback if:**
- ✗ Service fails to start
- ✗ API not accessible
- ✗ System becomes unstable

## Phase 2: Test Custom CLI (User Space)

### 2.1 Create Isolated Test Directory

```bash
# Don't use ~/ollama-cli yet - use test directory
mkdir -p ~/test-ollama-cli
cd ~/test-ollama-cli
```

### 2.2 Create Minimal shell.nix

```nix
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    python311
    python311Packages.ollama
    python311Packages.rich
  ];
  
  shellHook = ''
    echo "Test environment loaded"
    echo "Python: $(python --version)"
  '';
}
```

### 2.3 Test Nix Shell

```bash
# Create .envrc
echo "use nix" > .envrc

# Allow direnv
direnv allow

# Should auto-load (or run manually)
nix-shell

# Verify Python packages
python -c "import ollama; print('Ollama package OK')"
python -c "import rich; print('Rich package OK')"
```

### 2.4 Create Minimal Test Script

Create `test-ollama-basic.py`:
```python
#!/usr/bin/env python3
"""Minimal test script"""
import ollama

def test_connection():
    """Test Ollama connection"""
    try:
        client = ollama.Client()
        models = client.list()
        print(f"✓ Connected to Ollama")
        print(f"✓ Available models: {len(models.get('models', []))}")
        return True
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

def test_chat():
    """Test basic chat"""
    try:
        client = ollama.Client()
        response = client.chat(
            model='tinyllama',
            messages=[{'role': 'user', 'content': 'Say "test successful"'}]
        )
        print(f"✓ Chat working")
        print(f"Response: {response['message']['content'][:100]}")
        return True
    except Exception as e:
        print(f"✗ Chat failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing Ollama CLI components...")
    print()
    
    if test_connection() and test_chat():
        print("\n✓ All basic tests passed!")
        exit(0)
    else:
        print("\n✗ Tests failed!")
        exit(1)
```

### 2.5 Run Tests

```bash
chmod +x test-ollama-basic.py
python test-ollama-basic.py
```

**Success Criteria:**
- ✓ Nix shell loads without errors
- ✓ Python packages import successfully
- ✓ Connection test passes
- ✓ Chat test responds

**Troubleshoot if:**
- ✗ `direnv` errors → Check `.envrc` syntax
- ✗ Import errors → Check `shell.nix` package list
- ✗ Connection fails → Check Ollama service running
- ✗ Chat fails → Check model is pulled

## Phase 3: Test RAG System (Isolated)

### 3.1 Add RAG Dependencies to Test Shell

Update `shell.nix`:
```nix
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    python311
    python311Packages.ollama
    python311Packages.chromadb
    python311Packages.langchain
    python311Packages.langchain-community
  ];
}
```

### 3.2 Test RAG Initialization

Create `test-rag.py`:
```python
#!/usr/bin/env python3
"""Test RAG system"""
import chromadb
from chromadb.config import Settings
from pathlib import Path

def test_chromadb():
    """Test ChromaDB initialization"""
    try:
        test_dir = Path("./test-rag-storage")
        test_dir.mkdir(exist_ok=True)
        
        client = chromadb.Client(Settings(
            persist_directory=str(test_dir)
        ))
        
        collection = client.get_or_create_collection("test")
        
        # Add test document
        collection.add(
            documents=["This is a test document"],
            metadatas=[{"source": "test"}],
            ids=["test1"]
        )
        
        # Query
        results = collection.query(
            query_texts=["test"],
            n_results=1
        )
        
        print(f"✓ ChromaDB working")
        print(f"✓ Test document indexed and retrieved")
        return True
        
    except Exception as e:
        print(f"✗ ChromaDB failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing RAG system...")
    if test_chromadb():
        print("\n✓ RAG test passed!")
    else:
        print("\n✗ RAG test failed!")
```

Run test:
```bash
python test-rag.py
```

**Success Criteria:**
- ✓ ChromaDB initializes
- ✓ Documents can be added
- ✓ Queries return results

## Phase 4: Test TUI (Isolated)

### 4.1 Add TUI Dependencies

Update `shell.nix`:
```nix
buildInputs = with pkgs; [
  # Previous packages...
  python311Packages.textual
  python311Packages.rich
];
```

### 4.2 Create Minimal TUI Test

Create `test-tui.py`:
```python
#!/usr/bin/env python3
"""Minimal TUI test"""
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Label, Button
from textual.containers import Container

class TestApp(App):
    """Minimal test app"""
    
    def compose(self) -> ComposeResult:
        yield Header()
        yield Container(
            Label("TUI Test - If you see this, Textual is working!"),
            Button("Click me", id="test-btn")
        )
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "test-btn":
            self.exit(message="Button worked!")

if __name__ == "__main__":
    app = TestApp()
    result = app.run()
    print(f"TUI test result: {result}")
```

Run test:
```bash
python test-tui.py
```

**Success Criteria:**
- ✓ TUI launches without errors
- ✓ UI elements render correctly
- ✓ Button responds to clicks
- ✓ Can exit cleanly (Ctrl+Q)

**Troubleshoot if:**
- ✗ Import errors → Check textual package installed
- ✗ Display issues → Check terminal supports colors
- ✗ Crashes → Check terminal size (needs 80x24 minimum)

## Phase 5: Test OpenCode (System Package)

### 5.1 Create Test Configuration

Create `/etc/nixos/test-opencode.nix`:
```nix
{ config, pkgs, ... }:

{
  imports = [
    # Your existing Ollama config
    ./test-ollama.nix
  ];
  
  # Just add OpenCode
  environment.systemPackages = with pkgs; [
    opencode
  ];
}
```

### 5.2 Test Build

```bash
# Test build
sudo nixos-rebuild test -I nixos-config=/etc/nixos/test-opencode.nix

# Verify opencode is available
which opencode
opencode --version
```

### 5.3 Test OpenCode Functionality

```bash
# Create test directory
mkdir -p ~/test-opencode-project
cd ~/test-opencode-project

# Create simple project
cat > test.py << 'EOF'
def hello():
    print("Hello, World!")

if __name__ == "__main__":
    hello()
EOF

# Create AGENTS.md
cat > AGENTS.md << 'EOF'
# Test Project
Simple Python script for testing
EOF

# Configure OpenCode for Ollama
mkdir -p ~/.opencode
cat > ~/.opencode/config.json << 'EOF'
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "tinyllama"
  }
}
EOF

# Test OpenCode
opencode --prompt "Explain what this code does"
```

**Success Criteria:**
- ✓ opencode command available
- ✓ Connects to Ollama
- ✓ Responds to prompts
- ✓ AGENTS.md is read

## Phase 6: Integration Testing

### 6.1 Test All Components Together

Create `test-integration.sh`:
```bash
#!/usr/bin/env bash
set -e

echo "=== Integration Test Suite ==="
echo ""

# Test 1: Ollama
echo "Test 1: Ollama Service"
if systemctl is-active --quiet ollama; then
    echo "✓ Ollama running"
else
    echo "✗ Ollama not running"
    exit 1
fi

# Test 2: Ollama API
echo "Test 2: Ollama API"
if curl -s http://localhost:11434/api/tags | grep -q "models"; then
    echo "✓ Ollama API responding"
else
    echo "✗ Ollama API not responding"
    exit 1
fi

# Test 3: Python CLI
echo "Test 3: Python CLI"
cd ~/test-ollama-cli
if python test-ollama-basic.py; then
    echo "✓ Python CLI working"
else
    echo "✗ Python CLI failed"
    exit 1
fi

# Test 4: RAG
echo "Test 4: RAG System"
if python test-rag.py; then
    echo "✓ RAG working"
else
    echo "✗ RAG failed"
    exit 1
fi

# Test 5: OpenCode
echo "Test 5: OpenCode"
if which opencode > /dev/null; then
    echo "✓ OpenCode installed"
else
    echo "✗ OpenCode not found"
    exit 1
fi

echo ""
echo "=== All Integration Tests Passed! ==="
```

Run:
```bash
chmod +x test-integration.sh
./test-integration.sh
```

## Phase 7: Production Deployment

**⚠️ WARNING: This phase makes permanent changes to your system!**

Only proceed if ALL previous phases have passed successfully.

### 7.1 Pre-Deployment Checklist

Before deploying, verify everything works:

```bash
# Run the complete integration test
cd ~/test-ollama-cli
./test-complete-integration.sh

# Check all services are running
systemctl status ollama
which opencode

# Test OpenCode connection
opencode --prompt "Say 'ready for deployment'"
```

**Do NOT proceed unless all tests pass!**

### 7.2 Create Production Deployment Script

Create the deployment script:

```bash
nano ~/test-ollama-cli/deploy-to-production.sh
```

Add this complete deployment script:

```bash
#!/usr/bin/env bash
# Production deployment script
# USE WITH CAUTION - This makes permanent changes

set -e

echo "================================"
echo "Production Deployment"
echo "================================"
echo ""
echo "⚠️  WARNING: This will make permanent changes to your system"
echo ""
read -p "Have you run ALL tests successfully? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Deployment cancelled. Run tests first!"
    exit 1
fi

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

success() { echo -e "${GREEN}✓${NC} $1"; }
info() { echo -e "${YELLOW}ℹ${NC} $1"; }

echo ""
echo "Step 1: Create backup of current generation"
CURRENT_GEN=$(nixos-rebuild list-generations | grep current | awk '{print $1}')
echo "Current generation: $CURRENT_GEN" > ~/rollback-generation.txt
success "Saved rollback info to ~/rollback-generation.txt"

echo ""
echo "Step 2: Copy test environment to production location"
if [ ! -d ~/ollama-cli ]; then
    mkdir -p ~/ollama-cli
    cp -r ~/test-ollama-cli/* ~/ollama-cli/
    success "Copied to ~/ollama-cli"
else
    info "~/ollama-cli already exists"
    read -p "Overwrite with test version? (yes/no): " overwrite
    if [ "$overwrite" = "yes" ]; then
        cp -r ~/test-ollama-cli/* ~/ollama-cli/
        success "Updated ~/ollama-cli"
    fi
fi

echo ""
echo "Step 3: Create wrapper scripts"
cd ~/ollama-cli

# ollama-code wrapper
cat > ollama-code << 'EOF'
#!/usr/bin/env bash
cd ~/ollama-cli
exec python ollama-cli.py "$@"
EOF

# ollama-tui wrapper
cat > ollama-tui << 'EOF'
#!/usr/bin/env bash
cd ~/ollama-cli
exec python ollama-tui.py "$@"
EOF

# ollama-index wrapper
cat > ollama-index << 'EOF'
#!/usr/bin/env bash
cd ~/ollama-cli
exec python rag-indexer.py "$@"
EOF

chmod +x ollama-code ollama-tui ollama-index
success "Created wrapper scripts"

echo ""
echo "Step 4: Install wrapper scripts system-wide"
sudo ln -sf ~/ollama-cli/ollama-code /usr/local/bin/ollama-code
sudo ln -sf ~/ollama-cli/ollama-tui /usr/local/bin/ollama-tui
sudo ln -sf ~/ollama-cli/ollama-index /usr/local/bin/ollama-index
success "Installed to /usr/local/bin"

echo ""
echo "Step 5: Set up direnv for production"
cd ~/ollama-cli
echo "use nix" > .envrc
direnv allow
success "direnv configured"

echo ""
echo "Step 6: Apply NixOS configuration"
info "Checking if Ollama module exists..."
if [ -f /etc/nixos/modules/ollama.nix ]; then
    success "Ollama module already exists"
else
    info "Creating Ollama module..."
    sudo mkdir -p /etc/nixos/modules
    sudo cp /etc/nixos/test-ollama.nix /etc/nixos/modules/ollama.nix
    success "Created Ollama module"

    info "You need to add this to /etc/nixos/configuration.nix imports:"
    echo "    ./modules/ollama.nix"
    echo ""
    read -p "Press Enter when you've added it to configuration.nix..."
fi

echo ""
info "Building NixOS configuration..."
sudo nixos-rebuild build

echo ""
read -p "Build successful. Apply changes? (yes/no): " apply
if [ "$apply" = "yes" ]; then
    sudo nixos-rebuild switch
    success "NixOS configuration applied"
else
    info "Skipped applying. Run manually: sudo nixos-rebuild switch"
fi

echo ""
echo "================================"
success "Deployment Complete!"
echo "================================"
echo ""
echo "You can now use:"
echo "  • ollama-code    - CLI interface"
echo "  • ollama-tui     - TUI interface"
echo "  • ollama-index   - Background indexer"
echo "  • opencode       - Coding assistant"
echo ""
echo "To rollback if needed:"
echo "  sudo nixos-rebuild switch --switch-generation $CURRENT_GEN"
echo ""
```

Make the script executable:
```bash
chmod +x ~/test-ollama-cli/deploy-to-production.sh
```

### 7.3 Run Production Deployment

Execute the deployment:
```bash
cd ~/test-ollama-cli
./deploy-to-production.sh
```

**What this script does:**
1. Creates backup of current system generation
2. Copies tested environment to production location (`~/ollama-cli`)
3. Creates convenient wrapper scripts (`ollama-code`, `ollama-tui`, etc.)
4. Installs scripts system-wide
5. Applies NixOS configuration permanently
6. Provides rollback instructions

### 7.4 Post-Deployment Verification

After deployment, verify everything works:

```bash
# Test all commands are available
which ollama-code ollama-tui ollama-index opencode

# Test Ollama service
systemctl status ollama
ollama list

# Test OpenCode
opencode --version
opencode --prompt "Hello from production!"

# Test CLI interface
ollama-code --help

# Test TUI (will launch interface)
timeout 5 ollama-tui || true  # Exit after 5 seconds

# Run final integration test
cd ~/ollama-cli
./test-complete-integration.sh
```

### 7.5 Success Criteria

Your deployment is complete when:
- [ ] All commands work: `ollama-code`, `ollama-tui`, `ollama-index`, `opencode`
- [ ] Ollama service runs: `systemctl status ollama` shows active
- [ ] Models are available: `ollama list` shows your models
- [ ] OpenCode connects: `opencode --prompt "test"` responds
- [ ] CLI works: `ollama-code --help` shows help
- [ ] TUI launches: `ollama-tui` opens interface
- [ ] Integration tests pass: `./test-complete-integration.sh` succeeds
- [ ] System is stable: No errors in `journalctl -xe`
- [ ] Rollback info saved: `cat ~/rollback-generation.txt`

## Troubleshooting Guide

### Issue: Nix Build Fails

```bash
# Check syntax
nix-instantiate --parse /etc/nixos/configuration.nix

# More verbose output
sudo nixos-rebuild switch --show-trace

# Check specific package
nix-build '<nixpkgs>' -A opencode
```

### Issue: Service Won't Start

```bash
# Check service status
systemctl status ollama
journalctl -u ollama -n 50

# Check ports
sudo netstat -tlnp | grep 11434

# Check permissions
ls -la /var/lib/ollama
```

### Issue: Python Imports Fail

```bash
# Verify nix-shell
nix-shell --pure

# Check Python path
python -c "import sys; print('\n'.join(sys.path))"

# Try explicit import
python -c "import ollama; print(ollama.__file__)"
```

### Issue: TUI Won't Display

```bash
# Check terminal
echo $TERM

# Test colors
python -c "from rich.console import Console; Console().print('[bold red]Test[/bold red]')"

# Check terminal size
tput cols
tput lines
```

## Recovery Procedures

### Quick Rollback

```bash
# List generations
nixos-rebuild list-generations

# Rollback to previous
sudo nixos-rebuild switch --rollback

# Or specific generation
sudo nixos-rebuild switch --switch-generation N
```

### Nuclear Option - Boot from GRUB

1. Reboot system
2. At GRUB menu, select older NixOS configuration
3. System will boot with previous configuration
4. Fix issues, then rebuild

### Restore from Backup

```bash
# Restore NixOS config
sudo cp -r ~/backups/ollama-setup-YYYYMMDD/nixos /etc/

# Rebuild
sudo nixos-rebuild switch
```

## Success Checklist

Before considering deployment complete:

- [ ] All Phase 1-6 tests pass
- [ ] Integration test passes
- [ ] No error messages in journalctl
- [ ] No failed systemd services
- [ ] All commands available (ollama, opencode, ollama-code, ollama-tui)
- [ ] Can query models successfully
- [ ] RAG indexing works
- [ ] TUI launches and functions
- [ ] OpenCode connects to Ollama
- [ ] Memory system reads OLLAMA.md
- [ ] Rollback procedure tested and documented
- [ ] Backup created and verified

## Testing Timeline

Recommended: **Spread testing over 1-2 days**

**Day 1:**
- Phase 0-2: Backup and basic Ollama (2 hours)
- Phase 3-4: RAG and TUI (2 hours)

**Day 2:**
- Phase 5-6: OpenCode and integration (2 hours)
- Phase 7: Production deployment (1 hour)

Take breaks between phases. Don't rush!

## Final Notes

- **Always test in VM first** if you have critical system
- **Keep old generations** for at least a week
- **Document any custom changes** you make
- **Test after each NixOS update**
- **Keep this testing guide** for future reference

Remember: **NixOS makes it safe to experiment!** You can always rollback.
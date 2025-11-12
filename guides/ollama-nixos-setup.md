# Complete Ollama NixOS Setup with CLI, RAG, and Open WebUI

This comprehensive guide sets up Ollama on NixOS with a full-featured CLI, advanced RAG system, background indexing, and Open WebUI.

## Part 0: Prerequisites

### 0.1 Install direnv (if not already installed)

Add to your `/etc/nixos/configuration.nix`:

```nix
{ config, pkgs, ... }:

{
  environment.systemPackages = with pkgs; [
    direnv
    nix-direnv
  ];
  
  # Optional: Enable direnv for all users
  programs.direnv = {
    enable = true;
    nix-direnv.enable = true;
  };
}
```

Then rebuild:
```bash
sudo nixos-rebuild switch
```

### 0.2 Configure direnv in your shell

Add to your `~/.bashrc` or `~/.zshrc`:

```bash
# For bash
eval "$(direnv hook bash)"

# For zsh
eval "$(direnv hook zsh)"
```

Reload your shell:
```bash
source ~/.bashrc  # or source ~/.zshrc
```

## Part 1: NixOS Configuration

### 1.1 Complete Configuration

Add to your `/etc/nixos/configuration.nix`:

```nix
{ config, pkgs, ... }:

{
  services.ollama = {
    enable = true;
    acceleration = "cuda"; # or "rocm" for AMD, or null for CPU
    listenAddress = "127.0.0.1:11434";
  };

  # Open WebUI service
  services.open-webui = {
    enable = true;
    port = 8080;
    environment = {
      OLLAMA_BASE_URL = "http://127.0.0.1:11434";
      WEBUI_AUTH = "True";
    };
  };

  # Open firewall for Open WebUI (optional, if accessing from other machines)
  # networking.firewall.allowedTCPPorts = [ 8080 ];

  environment.systemPackages = with pkgs; [
    python311
    python311Packages.pip
    python311Packages.virtualenv
    python311Packages.watchdog
    git
    ripgrep
  ];

  # Systemd service for background RAG indexing
  systemd.user.services.ollama-rag-indexer = {
    description = "Ollama RAG Background Indexer";
    wantedBy = [ "default.target" ];
    path = with pkgs; [ python311 ];
    serviceConfig = {
      ExecStart = "${pkgs.python311}/bin/python %h/ollama-cli/rag-indexer.py";
      Restart = "always";
      RestartSec = "10";
      WorkingDirectory = "%h/ollama-cli";
    };
  };
}
```

Apply the configuration:
```bash
sudo nixos-rebuild switch
```

## Part 2: Enhanced CLI Setup with direnv

### 2.1 Create Project Structure

```bash
mkdir -p ~/ollama-cli/{scripts,storage,logs}
cd ~/ollama-cli
```

### 2.2 Create shell.nix

Create `~/ollama-cli/shell.nix`:

```nix
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  name = "ollama-cli-env";
  
  buildInputs = with pkgs; [
    # Python and core tools
    python311
    python311Packages.pip
    python311Packages.virtualenv
    
    # System dependencies
    git
    ripgrep
    curl
    
    # For document processing
    poppler_utils  # PDF support
    pandoc         # Document conversion
    
    # Python packages
    python311Packages.ollama
    python311Packages.chromadb
    python311Packages.langchain
    python311Packages.langchain-community
    python311Packages.sentence-transformers
    python311Packages.pypdf
    python311Packages.python-docx
    python311Packages.python-pptx
    python311Packages.openpyxl
    python311Packages.watchdog
    python311Packages.pyyaml
    python311Packages.tiktoken
    python311Packages.pygments
    python311Packages.unstructured
    python311Packages.markdown
    python311Packages.beautifulsoup4
    python311Packages.lxml
    python311Packages.pillow
    python311Packages.numpy
    python311Packages.requests
  ];
  
  shellHook = ''
    # Create local directories if they don't exist
    mkdir -p scripts storage logs
    
    # Set up Python path
    export PYTHONPATH="${pkgs.python311}/lib/python3.11/site-packages:$PYTHONPATH"
    
    # Create config if it doesn't exist
    if [ ! -f ~/.ollama-cli/config.json ]; then
      mkdir -p ~/.ollama-cli
      cat > ~/.ollama-cli/config.json << 'EOF'
{
  "default_model": "llama3.2",
  "rag_enabled": true,
  "rag_directories": [
    "~/Documents",
    "~/projects"
  ],
  "temperature": 0.7,
  "max_tokens": 2048,
  "stream": true,
  "context_window": 4096,
  "rag_settings": {
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "max_chunks_per_query": 5,
    "similarity_threshold": 0.7,
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
  }
}
EOF
      echo "Created default config at ~/.ollama-cli/config.json"
    fi
    
    echo "Ollama CLI environment loaded"
    echo "Run 'python ollama-cli.py' to start"
  '';
  
  # Environment variables
  OLLAMA_HOST = "http://127.0.0.1:11434";
}
```

### 2.3 Create .envrc for direnv

Create `~/ollama-cli/.envrc`:

```bash
use nix
```

### 2.4 Allow direnv

```bash
cd ~/ollama-cli
direnv allow
```

Now direnv will automatically load the environment when you enter the directory!

### 2.5 Enhanced CLI Script

Create `~/ollama-cli/ollama-cli.py`:

```python
#!/usr/bin/env python3
import sys
import os
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import ollama
import chromadb
from chromadb.config import Settings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    TextLoader, UnstructuredMarkdownLoader, PyPDFLoader,
    Docx2txtLoader, UnstructuredPowerPointLoader,
    UnstructuredExcelLoader
)
import tiktoken

class DocumentLoader:
    """Enhanced document loader supporting multiple formats"""
    
    SUPPORTED_EXTENSIONS = {
        '.txt': TextLoader,
        '.md': UnstructuredMarkdownLoader,
        '.pdf': PyPDFLoader,
        '.docx': Docx2txtLoader,
        '.pptx': UnstructuredPowerPointLoader,
        '.xlsx': UnstructuredExcelLoader,
        '.py': TextLoader,
        '.js': TextLoader,
        '.ts': TextLoader,
        '.java': TextLoader,
        '.cpp': TextLoader,
        '.c': TextLoader,
        '.rs': TextLoader,
        '.go': TextLoader,
        '.rb': TextLoader,
        '.php': TextLoader,
        '.html': TextLoader,
        '.css': TextLoader,
        '.json': TextLoader,
        '.yaml': TextLoader,
        '.yml': TextLoader,
        '.xml': TextLoader,
        '.sql': TextLoader,
        '.sh': TextLoader,
        '.bash': TextLoader,
    }
    
    @classmethod
    def load_document(cls, file_path: Path):
        """Load a single document"""
        ext = file_path.suffix.lower()
        
        if ext not in cls.SUPPORTED_EXTENSIONS:
            return None
        
        try:
            loader_class = cls.SUPPORTED_EXTENSIONS[ext]
            loader = loader_class(str(file_path))
            docs = loader.load()
            
            # Add metadata
            for doc in docs:
                doc.metadata['source'] = str(file_path)
                doc.metadata['file_type'] = ext
                doc.metadata['indexed_at'] = datetime.now().isoformat()
            
            return docs
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            return None
    
    @classmethod
    def load_directory(cls, directory: Path, recursive=True):
        """Load all supported documents from directory"""
        documents = []
        pattern = "**/*" if recursive else "*"
        
        for file_path in directory.glob(pattern):
            if file_path.is_file() and file_path.suffix.lower() in cls.SUPPORTED_EXTENSIONS:
                docs = cls.load_document(file_path)
                if docs:
                    documents.extend(docs)
                    print(f"Loaded: {file_path.name}")
        
        return documents

class MemoryManager:
    """Manage persistent memory stored in OLLAMA.md files"""
    
    def __init__(self, memory_file: Path = None):
        if memory_file is None:
            memory_file = Path.cwd() / "OLLAMA.md"
        self.memory_file = memory_file
        self.memory_content = self.load_memory()
    
    def load_memory(self) -> str:
        """Load memory from OLLAMA.md"""
        if self.memory_file.exists():
            with open(self.memory_file, 'r') as f:
                return f.read()
        return ""
    
    def save_memory(self, content: str):
        """Save memory to OLLAMA.md"""
        with open(self.memory_file, 'w') as f:
            f.write(content)
        self.memory_content = content
        print(f"Memory saved to {self.memory_file}")
    
    def append_memory(self, content: str):
        """Append to existing memory"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        if self.memory_content:
            new_content = f"{self.memory_content}\n\n---\n\n## {timestamp}\n\n{content}"
        else:
            # Create initial structure
            new_content = f"""# Ollama Memory

This file contains persistent memory for the Ollama CLI assistant.

## {timestamp}

{content}"""
        
        self.save_memory(new_content)
    
    def update_memory(self, content: str):
        """Replace entire memory content"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        new_content = f"""# Ollama Memory

Last updated: {timestamp}

{content}"""
        self.save_memory(new_content)
    
    def clear_memory(self):
        """Clear all memory"""
        if self.memory_file.exists():
            self.memory_file.unlink()
        self.memory_content = ""
        print("Memory cleared")
    
    def get_memory_context(self) -> str:
        """Get memory content formatted for context"""
        if self.memory_content:
            return f"\n[PERSISTENT MEMORY]\n{self.memory_content}\n[END MEMORY]\n\n"
        return ""

class ConversationManager:
    """Manage conversation history with save/load capabilities"""
    
    def __init__(self, storage_dir: Path):
        self.storage_dir = storage_dir
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.current_conversation = []
        self.conversation_id = None
    
    def save_conversation(self, name: Optional[str] = None):
        """Save current conversation"""
        if not self.current_conversation:
            print("No conversation to save")
            return None
        
        if name is None:
            name = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        file_path = self.storage_dir / f"{name}.json"
        
        data = {
            "id": name,
            "created_at": datetime.now().isoformat(),
            "messages": self.current_conversation
        }
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Conversation saved: {name}")
        return name
    
    def load_conversation(self, name: str):
        """Load a saved conversation"""
        file_path = self.storage_dir / f"{name}.json"
        
        if not file_path.exists():
            print(f"Conversation not found: {name}")
            return False
        
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        self.current_conversation = data['messages']
        self.conversation_id = data['id']
        print(f"Loaded conversation: {name}")
        return True
    
    def list_conversations(self):
        """List all saved conversations"""
        conversations = []
        for file_path in self.storage_dir.glob("*.json"):
            with open(file_path, 'r') as f:
                data = json.load(f)
                conversations.append({
                    "id": data['id'],
                    "created_at": data['created_at'],
                    "message_count": len(data['messages'])
                })
        
        return sorted(conversations, key=lambda x: x['created_at'], reverse=True)
    
    def delete_conversation(self, name: str):
        """Delete a saved conversation"""
        file_path = self.storage_dir / f"{name}.json"
        if file_path.exists():
            file_path.unlink()
            print(f"Deleted conversation: {name}")
            return True
        return False

class RAGSystem:
    """Advanced RAG system with intelligent chunking"""
    
    def __init__(self, persist_dir: Path):
        self.persist_dir = persist_dir
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        
        self.chroma_client = chromadb.Client(Settings(
            persist_directory=str(persist_dir)
        ))
        
        self.collection = self.chroma_client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def index_documents(self, documents):
        """Index documents into ChromaDB"""
        if not documents:
            print("No documents to index")
            return
        
        # Split documents
        splits = self.text_splitter.split_documents(documents)
        
        # Clear existing collection (optional)
        # self.collection.delete()
        
        # Prepare data for ChromaDB
        texts = []
        metadatas = []
        ids = []
        
        for i, doc in enumerate(splits):
            texts.append(doc.page_content)
            metadatas.append(doc.metadata)
            ids.append(f"doc_{i}_{hash(doc.page_content)}")
        
        # Add to ChromaDB in batches
        batch_size = 100
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            batch_metadatas = metadatas[i:i+batch_size]
            batch_ids = ids[i:i+batch_size]
            
            self.collection.add(
                documents=batch_texts,
                metadatas=batch_metadatas,
                ids=batch_ids
            )
            print(f"Indexed batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1}")
        
        print(f"Successfully indexed {len(texts)} chunks from {len(documents)} documents")
    
    def retrieve(self, query: str, n_results: int = 5):
        """Retrieve relevant documents"""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if results['documents'] and results['documents'][0]:
                return results['documents'][0], results['metadatas'][0]
            return [], []
        except Exception as e:
            print(f"Retrieval error: {e}")
            return [], []
    
    def get_stats(self):
        """Get RAG system statistics"""
        count = self.collection.count()
        return {
            "total_chunks": count,
            "persist_dir": str(self.persist_dir)
        }

class OllamaCLI:
    """Main CLI application"""
    
    def __init__(self, config_path: Path, memory_file: Path = None):
        self.config = self.load_config(config_path)
        self.model = self.config.get('default_model', 'llama3.2')
        self.client = ollama.Client()
        
        # Initialize components
        storage_dir = Path.home() / ".ollama-cli"
        storage_dir.mkdir(exist_ok=True)
        
        self.conversation_manager = ConversationManager(storage_dir / "conversations")
        self.memory_manager = MemoryManager(memory_file)
        self.rag_system = None
        
        if self.config.get('rag_enabled', False):
            self.rag_system = RAGSystem(storage_dir / "rag" / "chroma")
    
    def load_config(self, config_path: Path):
        """Load configuration file"""
        if config_path.exists():
            with open(config_path, 'r') as f:
                return json.load(f)
        
        # Default configuration
        default_config = {
            "default_model": "llama3.2",
            "rag_enabled": False,
            "rag_directories": [],
            "temperature": 0.7,
            "max_tokens": 2048,
            "stream": True,
            "context_window": 4096
        }
        
        # Save default config
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        return default_config
    
    def setup_rag(self, rag_dirs: List[str]):
        """Set up RAG with specified directories"""
        if not self.rag_system:
            storage_dir = Path.home() / ".ollama-cli"
            self.rag_system = RAGSystem(storage_dir / "rag" / "chroma")
        
        print("Loading documents for RAG...")
        all_documents = []
        
        for rag_dir in rag_dirs:
            path = Path(rag_dir).expanduser()
            if path.exists():
                print(f"Scanning: {path}")
                documents = DocumentLoader.load_directory(path)
                all_documents.extend(documents)
        
        if all_documents:
            print(f"\nIndexing {len(all_documents)} documents...")
            self.rag_system.index_documents(all_documents)
            self.config['rag_enabled'] = True
        else:
            print("No documents found to index")
    
    def chat(self, message: str, stream: bool = True):
        """Send a message and get response"""
        # Get memory context
        memory_context = self.memory_manager.get_memory_context()
        
        # Get RAG context if enabled
        rag_context = ""
        if self.rag_system and self.config.get('rag_enabled', False):
            docs, metadatas = self.rag_system.retrieve(message)
            if docs:
                rag_context = "Context from your documents:\n"
                for doc, meta in zip(docs[:3], metadatas[:3]):
                    source = meta.get('source', 'unknown')
                    rag_context += f"\n[From {Path(source).name}]\n{doc}\n"
                rag_context += "\n---\n\n"
        
        # Build full message with both memory and RAG context
        full_message = memory_context + rag_context + message if (memory_context or rag_context) else message
        
        # Add to conversation
        self.conversation_manager.current_conversation.append({
            'role': 'user',
            'content': message  # Store original message without context
        })
        
        # Prepare messages with context for API
        api_messages = self.conversation_manager.current_conversation[:-1] + [{
            'role': 'user',
            'content': full_message
        }]
        
        # Get response
        response_text = ""
        
        try:
            if stream:
                response = self.client.chat(
                    model=self.model,
                    messages=api_messages,
                    stream=True
                )
                
                for chunk in response:
                    content = chunk['message']['content']
                    print(content, end='', flush=True)
                    response_text += content
                print()
            else:
                response = self.client.chat(
                    model=self.model,
                    messages=api_messages
                )
                response_text = response['message']['content']
                print(response_text)
            
            # Add assistant response
            self.conversation_manager.current_conversation.append({
                'role': 'assistant',
                'content': response_text
            })
            
            return response_text
        
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def handle_command(self, command: str):
        """Handle special commands"""
        parts = command.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else None
        
        if cmd == '/quit' or cmd == '/exit':
            return False
        
        elif cmd == '/reset':
            self.conversation_manager.current_conversation = []
            print("Conversation reset")
        
        elif cmd == '/save':
            self.conversation_manager.save_conversation(arg)
        
        elif cmd == '/load':
            if arg:
                self.conversation_manager.load_conversation(arg)
            else:
                print("Usage: /load <conversation_name>")
        
        elif cmd == '/list':
            convs = self.conversation_manager.list_conversations()
            if convs:
                print("\nSaved conversations:")
                for conv in convs:
                    print(f"  {conv['id']} - {conv['message_count']} messages - {conv['created_at']}")
            else:
                print("No saved conversations")
        
        elif cmd == '/delete':
            if arg:
                self.conversation_manager.delete_conversation(arg)
            else:
                print("Usage: /delete <conversation_name>")
        
        elif cmd == '/model':
            if arg:
                self.model = arg
                print(f"Switched to model: {arg}")
            else:
                print(f"Current model: {self.model}")
        
        elif cmd == '/rag':
            if self.rag_system:
                stats = self.rag_system.get_stats()
                print(f"RAG Status: {'Enabled' if self.config.get('rag_enabled') else 'Disabled'}")
                print(f"Total chunks: {stats['total_chunks']}")
            else:
                print("RAG not initialized")
        
        elif cmd == '/memory':
            if not arg:
                # Show current memory
                if self.memory_manager.memory_content:
                    print(f"\n=== Current Memory ({self.memory_manager.memory_file}) ===")
                    print(self.memory_manager.memory_content)
                    print("=" * 60)
                else:
                    print("No memory stored yet")
            else:
                # Parse subcommands
                subparts = arg.split(maxsplit=1)
                subcmd = subparts[0].lower()
                subarg = subparts[1] if len(subparts) > 1 else None
                
                if subcmd == 'add' or subcmd == 'append':
                    if subarg:
                        self.memory_manager.append_memory(subarg)
                    else:
                        print("Usage: /memory add <text>")
                
                elif subcmd == 'update' or subcmd == 'set':
                    if subarg:
                        self.memory_manager.update_memory(subarg)
                    else:
                        print("Usage: /memory update <text>")
                
                elif subcmd == 'clear':
                    confirm = input("Clear all memory? (yes/no): ")
                    if confirm.lower() == 'yes':
                        self.memory_manager.clear_memory()
                    else:
                        print("Cancelled")
                
                elif subcmd == 'show':
                    if self.memory_manager.memory_content:
                        print(f"\n=== Current Memory ({self.memory_manager.memory_file}) ===")
                        print(self.memory_manager.memory_content)
                        print("=" * 60)
                    else:
                        print("No memory stored yet")
                
                elif subcmd == 'file':
                    print(f"Memory file: {self.memory_manager.memory_file}")
                
                else:
                    print(f"""
Memory commands:
  /memory              - Show current memory
  /memory add <text>   - Append to memory
  /memory update <text> - Replace entire memory
  /memory clear        - Clear all memory
  /memory show         - Show current memory
  /memory file         - Show memory file location
                    """)
        
        elif cmd == '/help':
            print("""
Available commands:
  /quit, /exit     - Exit the CLI
  /reset           - Clear conversation history
  /save [name]     - Save current conversation
  /load <name>     - Load a saved conversation
  /list            - List all saved conversations
  /delete <name>   - Delete a conversation
  /model [name]    - Show or change the model
  /rag             - Show RAG statistics
  /help            - Show this help message
            """)
        
        else:
            print(f"Unknown command: {cmd}. Type /help for available commands.")
        
        return True

def main():
    parser = argparse.ArgumentParser(
        description='Ollama CLI with advanced RAG and conversation management'
    )
    parser.add_argument('--model', help='Model to use')
    parser.add_argument('--rag-dir', action='append', help='Directory for RAG (can be used multiple times)')
    parser.add_argument('--index-only', action='store_true', help='Index documents and exit')
    parser.add_argument('--message', '-m', help='Single message to send')
    parser.add_argument('--no-stream', action='store_true', help='Disable streaming')
    parser.add_argument('--config', help='Path to config file')
    parser.add_argument('--memory-file', help='Path to memory file (default: ./OLLAMA.md)')
    
    args = parser.parse_args()
    
    # Config path
    config_path = Path(args.config) if args.config else Path.home() / ".ollama-cli" / "config.json"
    
    # Memory file path
    memory_file = Path(args.memory_file) if args.memory_file else Path.cwd() / "OLLAMA.md"
    
    # Initialize CLI
    cli = OllamaCLI(config_path, memory_file)
    
    # Override model if specified
    if args.model:
        cli.model = args.model
    
    # Setup RAG if directories specified
    if args.rag_dir:
        cli.setup_rag(args.rag_dir)
    elif cli.config.get('rag_directories'):
        cli.setup_rag(cli.config['rag_directories'])
    
    # Index only mode
    if args.index_only:
        print("Indexing complete")
        return
    
    # Single message mode
    if args.message:
        cli.chat(args.message, stream=not args.no_stream)
        return
    
    # Interactive mode
    print(f"Ollama CLI (model: {cli.model})")
    print(f"RAG: {'Enabled' if cli.config.get('rag_enabled') else 'Disabled'}")
    print(f"Memory: {cli.memory_manager.memory_file}")
    print("Type /help for available commands")
    print("-" * 60)
    
    while True:
        try:
            user_input = input("\n> ").strip()
            
            if not user_input:
                continue
            
            if user_input.startswith('/'):
                if not cli.handle_command(user_input):
                    break
            else:
                cli.chat(user_input, stream=not args.no_stream)
        
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except EOFError:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
```

### 2.6 Background RAG Indexer

Create `~/ollama-cli/rag-indexer.py`:

```python
#!/usr/bin/env python3
"""
Background service to watch directories and automatically index new/modified documents
"""
import time
import json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import sys
import os

# Add the ollama-cli directory to path
sys.path.insert(0, str(Path.home() / "ollama-cli"))

try:
    from ollama_cli import DocumentLoader, RAGSystem
except ImportError:
    # If the main script is named differently
    print("Error: Could not import from ollama_cli. Make sure ollama-cli.py exists.")
    sys.exit(1)


class DocumentChangeHandler(FileSystemEventHandler):
    """Handle file system events for document changes"""
    
    def __init__(self, rag_system: RAGSystem, debounce_seconds=5):
        self.rag_system = rag_system
        self.debounce_seconds = debounce_seconds
        self.pending_files = set()
        self.last_process_time = 0
    
    def on_created(self, event):
        if not event.is_directory:
            self.pending_files.add(Path(event.src_path))
    
    def on_modified(self, event):
        if not event.is_directory:
            self.pending_files.add(Path(event.src_path))
    
    def process_pending(self):
        """Process pending files after debounce period"""
        current_time = time.time()
        
        if self.pending_files and (current_time - self.last_process_time) > self.debounce_seconds:
            print(f"\nProcessing {len(self.pending_files)} changed files...")
            
            documents = []
            for file_path in self.pending_files:
                if file_path.exists():
                    docs = DocumentLoader.load_document(file_path)
                    if docs:
                        documents.extend(docs)
                        print(f"Loaded: {file_path.name}")
            
            if documents:
                print(f"Indexing {len(documents)} documents...")
                self.rag_system.index_documents(documents)
                print("Indexing complete")
            
            self.pending_files.clear()
            self.last_process_time = current_time


def main():
    config_path = Path.home() / ".ollama-cli" / "config.json"
    
    if not config_path.exists():
        print(f"Config file not found: {config_path}")
        print("Please run ollama-cli first to create the configuration")
        sys.exit(1)
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    rag_directories = config.get('rag_directories', [])
    
    if not rag_directories:
        print("No RAG directories configured")
        print(f"Edit {config_path} and add directories to 'rag_directories'")
        sys.exit(0)
    
    # Initialize RAG system
    storage_dir = Path.home() / ".ollama-cli"
    rag_system = RAGSystem(storage_dir / "rag" / "chroma")
    
    # Create observer
    observer = Observer()
    event_handler = DocumentChangeHandler(rag_system)
    
    # Watch all configured directories
    for rag_dir in rag_directories:
        path = Path(rag_dir).expanduser()
        if path.exists():
            observer.schedule(event_handler, str(path), recursive=True)
            print(f"Watching: {path}")
        else:
            print(f"Warning: Directory not found: {path}")
    
    observer.start()
    print("\nRAG Indexer running. Press Ctrl+C to stop.")
    
    try:
        while True:
            time.sleep(1)
            event_handler.process_pending()
    except KeyboardInterrupt:
        observer.stop()
        print("\nStopping RAG indexer...")
    
    observer.join()


if __name__ == "__main__":
    main()
```

Make both scripts executable:
```bash
chmod +x ~/ollama-cli/ollama-cli.py
chmod +x ~/ollama-cli/ollama-tui.py
chmod +x ~/ollama-cli/rag-indexer.py
```

### 2.7 Create Wrapper Scripts (No virtualenv needed!)

Create `~/ollama-cli/ollama-code`:
```bash
#!/usr/bin/env bash
cd ~/ollama-cli
exec python ollama-cli.py "$@"
```

Create `~/ollama-cli/ollama-tui`:
```bash
#!/usr/bin/env bash
cd ~/ollama-cli
exec python ollama-tui.py "$@"
```

Create `~/ollama-cli/ollama-index`:
```bash
#!/usr/bin/env bash
cd ~/ollama-cli
exec python rag-indexer.py "$@"
```

Make executable and link:
```bash
chmod +x ~/ollama-cli/ollama-code ~/ollama-cli/ollama-tui ~/ollama-cli/ollama-index
sudo ln -s ~/ollama-cli/ollama-code /usr/local/bin/ollama-code
sudo ln -s ~/ollama-cli/ollama-tui /usr/local/bin/ollama-tui
sudo ln -s ~/ollama-cli/ollama-index /usr/local/bin/ollama-index
```

## Part 3: Configuration

### 3.1 Configure RAG Directories

Edit `~/.ollama-cli/config.json`:

```json
{
  "default_model": "llama3.2",
  "rag_enabled": true,
  "rag_directories": [
    "~/Documents/knowledge-base",
    "~/projects/documentation",
    "~/notes"
  ],
  "temperature": 0.7,
  "max_tokens": 2048,
  "stream": true,
  "context_window": 4096
}
```

### 3.2 Create Your First Memory

The `OLLAMA.md` file works like Gemini's memory system. It stores persistent information that the assistant will always have access to in your conversations.

```bash
cd ~/my-project

# Create initial memory
cat > OLLAMA.md << 'EOF'
# Ollama Memory

## Project Information
- This is a web application built with React and FastAPI
- Database: PostgreSQL
- Deployed on AWS

## Preferences
- Use TypeScript for all new frontend code
- Follow PEP 8 for Python code
- Write tests for all new features

## Important Context
- The authentication system uses JWT tokens
- API endpoints are prefixed with /api/v1/
- Environment variables are in .env.example
EOF

# Now when you chat, the assistant will know this information
ollama-code
```

### 3.3 Initial RAG Indexing

```bash
# Index all configured directories
ollama-code --index-only

# Or index specific directories
ollama-code --rag-dir ~/Documents --rag-dir ~/projects --index-only
```

### 3.4 Start Background Indexer

```bash
# Start manually
ollama-index

# Or enable the systemd service (if configured in NixOS)
systemctl --user enable ollama-rag-indexer
systemctl --user start ollama-rag-indexer
systemctl --user status ollama-rag-indexer
```

## Part 4: Open WebUI Setup

### 4.1 Access Open WebUI

After applying the NixOS configuration, Open WebUI will be available at:
```
http://localhost:8080
```

### 4.2 First Time Setup

1. Navigate to `http://localhost:8080`
2. Create an admin account (first user becomes admin)
3. Log in
4. Go to Settings → Connections
5. Verify Ollama connection at `http://127.0.0.1:11434`

### 4.3 Configure RAG in Open WebUI

1. Go to Admin Panel → Documents
2. Upload documents or connect to document sources
3. Enable RAG for conversations
4. Configure embedding model (will use Ollama)

### 4.4 Custom Open WebUI Configuration

If you need more control, create `/etc/nixos/modules/open-webui.nix`:

```nix
{ config, pkgs, ... }:

{
  services.open-webui = {
    enable = true;
    port = 8080;
    host = "127.0.0.1";
    
    environment = {
      OLLAMA_BASE_URL = "http://127.0.0.1:11434";
      WEBUI_AUTH = "True";
      WEBUI_SECRET_KEY = "your-secret-key-here";
      
      # Enable RAG
      DOCS_DIR = "/var/lib/open-webui/docs";
      ENABLE_RAG = "True";
      
      # Vector DB settings
      VECTOR_DB = "chroma";
      CHROMA_PERSIST_DIRECTORY = "/var/lib/open-webui/chroma";
      
      # Optional: Enable additional features
      ENABLE_SIGNUP = "False";  # Disable public signups
      ENABLE_RAG_WEB_SEARCH = "True";
      ENABLE_IMAGE_GENERATION = "False";
    };
  };
  
  # Ensure directories exist
  systemd.tmpfiles.rules = [
    "d /var/lib/open-webui 0750 open-webui open-webui"
    "d /var/lib/open-webui/docs 0750 open-webui open-webui"
    "d /var/lib/open-webui/chroma 0750 open-webui open-webui"
  ];
}
```

Import this in your main configuration:
```nix
imports = [
  ./modules/open-webui.nix
];
```

## Part 5: Usage Examples

### 5.1 CLI Usage

```bash
# Interactive mode (uses OLLAMA.md in current directory)
ollama-code

# Use a specific memory file
ollama-code --memory-file ~/projects/myapp/OLLAMA.md

# With specific model
ollama-code --model codellama

# Single query (with memory context)
ollama-code -m "Explain the codebase structure"

# With RAG
ollama-code --rag-dir ~/my-project

# Multiple RAG directories
ollama-code --rag-dir ~/docs --rag-dir ~/code --rag-dir ~/notes
```

### 5.2 CLI Commands

Within the interactive session:
```
> /help              # Show all commands
> /memory            # Show current memory
> /memory add <text> # Add to memory
> /memory update <text> # Replace memory
> /memory clear      # Clear memory
> /save my-session   # Save conversation
> /load my-session   # Load saved conversation
> /list              # List all saved conversations
> /model llama3.2    # Switch model
> /rag               # Show RAG stats
> /reset             # Clear history
> /quit              # Exit
```

### 5.3 Memory System Usage

**Basic Memory Commands:**
```bash
# View current memory
> /memory

# Add information to memory (appends)
> /memory add Remember that I prefer tabs over spaces

# Update entire memory (replaces)
> /memory update Project: E-commerce site
Tech stack: Next.js, Prisma, PostgreSQL
Coding style: Functional components, TypeScript strict mode

# Show memory
> /memory show

# Clear all memory
> /memory clear

# Show memory file location
> /memory file
```

**Per-Project Memory:**
Each directory can have its own `OLLAMA.md` file:

```bash
# Work project
cd ~/projects/work-app
ollama-code  # Uses ~/projects/work-app/OLLAMA.md

# Personal project
cd ~/projects/personal-site
ollama-code  # Uses ~/projects/personal-site/OLLAMA.md
```

**What to Store in Memory:**
- Project structure and architecture
- Coding preferences and standards
- Important context about the codebase
- Team conventions
- Deployment procedures
- Known issues or gotchas
- Dependencies and their purposes
- API keys location (not the keys themselves!)

**Example OLLAMA.md:**
```markdown
# Ollama Memory

## Project: TaskMaster Pro

### Tech Stack
- Frontend: React 18 + TypeScript + Vite
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL 15
- Cache: Redis
- Deployment: Docker + Kubernetes

### Code Style
- Use functional components with hooks
- Prefer named exports over default exports
- ESLint + Prettier for formatting
- Write unit tests for all utilities
- Integration tests for API endpoints

### Architecture Notes
- API follows REST principles
- Authentication via JWT (httpOnly cookies)
- Real-time updates via WebSocket
- File uploads go to S3
- Background tasks use Celery

### Important Context
- User sessions expire after 24 hours
- Maximum file upload size: 10MB
- Rate limiting: 100 requests/minute per user
- Database migrations managed by Alembic

### Common Commands
- `make dev` - Start development server
- `make test` - Run test suite
- `make migrate` - Apply database migrations
- `make deploy` - Deploy to staging

### Known Issues
- Safari has WebSocket reconnection issues
- Large exports can timeout (use async jobs)
- Redis cache needs periodic cleanup
```

### 5.4 Workflow Examples

**Code Review Workflow:**
```bash
# Index your project
ollama-code --rag-dir ~/projects/myapp --index-only

# Start session with RAG
ollama-code --model codellama

> Analyze the authentication flow in this codebase
> What security improvements would you recommend?
> /save auth-review
```

**Documentation Workflow:**
```bash
# Index documentation
ollama-code --rag-dir ~/docs --index-only

# Query with context
ollama-code

> How do I configure the API endpoints?
> Show me examples of error handling
```

**Research Workflow:**
```bash
# Index research papers and notes
ollama-code --rag-dir ~/research

> Summarize the main findings about topic X
> How does paper A compare to paper B?
> /save research-session-2024
```

## Part 6: Advanced Features

### 6.1 Custom Document Parsers

To add support for more file types, edit the `DocumentLoader` class:

```python
# Add to SUPPORTED_EXTENSIONS
'.custom': YourCustomLoader,
```

### 6.2 Conversation Templates

Create reusable conversation templates in `~/.ollama-cli/templates/`:

```json
{
  "name": "code-review",
  "messages": [
    {
      "role": "system",
      "content": "You are an expert code reviewer. Analyze code for bugs, security issues, and best practices."
    }
  ]
}
```

### 6.3 Multi-Model Comparison

Create `~/ollama-cli/compare-models.py`:

```python
#!/usr/bin/env python3
"""Compare responses from multiple models"""
import asyncio
import ollama
from typing import List

async def query_model(client, model: str, prompt: str):
    """Query a single model"""
    try:
        response = client.chat(
            model=model,
            messages=[{'role': 'user', 'content': prompt}]
        )
        return model, response['message']['content']
    except Exception as e:
        return model, f"Error: {e}"

async def compare_models(models: List[str], prompt: str):
    """Compare responses from multiple models"""
    client = ollama.Client()
    
    print(f"Querying {len(models)} models...\n")
    
    tasks = [query_model(client, model, prompt) for model in models]
    results = await asyncio.gather(*tasks)
    
    for model, response in results:
        print(f"{'='*60}")
        print(f"Model: {model}")
        print(f"{'='*60}")
        print(response)
        print(f"\n")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: compare-models.py 'prompt' model1 model2 [model3...]")
        sys.exit(1)
    
    prompt = sys.argv[1]
    models = sys.argv[2:]
    
    asyncio.run(compare_models(models, prompt))
```

Usage:
```bash
chmod +x ~/ollama-cli/compare-models.py
python ~/ollama-cli/compare-models.py "Explain recursion" llama3.2 codellama mistral
```

### 6.4 RAG Quality Metrics

Add to `ollama-cli.py` to track RAG performance:

```python
class RAGMetrics:
    """Track RAG retrieval quality"""
    
    def __init__(self):
        self.queries = []
        self.retrievals = []
    
    def log_retrieval(self, query: str, docs_retrieved: int, relevance_score: float):
        self.queries.append(query)
        self.retrievals.append({
            'query': query,
            'docs_retrieved': docs_retrieved,
            'relevance_score': relevance_score,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_stats(self):
        if not self.retrievals:
            return {}
        
        return {
            'total_queries': len(self.queries),
            'avg_docs_retrieved': sum(r['docs_retrieved'] for r in self.retrievals) / len(self.retrievals),
            'avg_relevance': sum(r['relevance_score'] for r in self.retrievals) / len(self.retrievals)
        }
```

## Part 7: Integration with Development Tools

### 7.1 Git Commit Message Generator

Create `~/ollama-cli/git-commit-msg.sh`:

```bash
#!/usr/bin/env bash
# Generate commit messages from git diff

DIFF=$(git diff --cached)

if [ -z "$DIFF" ]; then
    echo "No staged changes found"
    exit 1
fi

PROMPT="Generate a concise git commit message for these changes. Follow conventional commits format (type(scope): message):

$DIFF

Generate only the commit message, nothing else."

ollama-code -m "$PROMPT" --no-stream | head -1
```

Usage:
```bash
chmod +x ~/ollama-cli/git-commit-msg.sh
git add .
git commit -m "$(~/ollama-cli/git-commit-msg.sh)"
```

### 7.2 Code Documentation Generator

Create `~/ollama-cli/gen-docs.sh`:

```bash
#!/usr/bin/env bash
# Generate documentation for code files

if [ -z "$1" ]; then
    echo "Usage: gen-docs.sh <file>"
    exit 1
fi

FILE="$1"
CODE=$(cat "$FILE")

PROMPT="Generate comprehensive documentation for this code. Include:
- Overview
- Function/class descriptions
- Parameters and return values
- Usage examples

Code:
\`\`\`
$CODE
\`\`\`"

ollama-code --model codellama -m "$PROMPT"
```

### 7.3 VSCode Integration

Create `.vscode/tasks.json` in your project:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Ask Ollama",
      "type": "shell",
      "command": "ollama-code",
      "args": [
        "--rag-dir",
        "${workspaceFolder}",
        "-m",
        "${input:prompt}"
      ],
      "presentation": {
        "reveal": "always",
        "panel": "new"
      }
    },
    {
      "label": "Explain Current File",
      "type": "shell",
      "command": "cat ${file} | ollama-code -m 'Explain this code in detail'",
      "presentation": {
        "reveal": "always"
      }
    }
  ],
  "inputs": [
    {
      "id": "prompt",
      "type": "promptString",
      "description": "What do you want to ask?"
    }
  ]
}
```

## Part 8: Performance Optimization

### 8.1 Model Caching

Create `~/ollama-cli/model-manager.sh`:

```bash
#!/usr/bin/env bash
# Manage and optimize Ollama models

case "$1" in
    list)
        ollama list
        ;;
    
    preload)
        # Preload commonly used models
        echo "Preloading models..."
        ollama pull llama3.2
        ollama pull codellama
        ollama pull mistral
        ;;
    
    cleanup)
        # Remove unused models
        echo "Available models:"
        ollama list
        echo ""
        read -p "Enter model name to remove: " MODEL
        ollama rm "$MODEL"
        ;;
    
    info)
        if [ -z "$2" ]; then
            echo "Usage: model-manager.sh info <model>"
            exit 1
        fi
        ollama show "$2"
        ;;
    
    *)
        echo "Usage: model-manager.sh {list|preload|cleanup|info}"
        exit 1
        ;;
esac
```

### 8.2 ChromaDB Optimization

Add to `~/.ollama-cli/config.json`:

```json
{
  "rag_settings": {
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "max_chunks_per_query": 5,
    "similarity_threshold": 0.7,
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
  }
}
```

### 8.3 Batch Processing

Create `~/ollama-cli/batch-process.py`:

```python
#!/usr/bin/env python3
"""Process multiple queries in batch"""
import json
import sys
from pathlib import Path
from ollama_cli import OllamaCLI

def batch_process(queries_file: Path, output_file: Path):
    """Process queries from file"""
    with open(queries_file, 'r') as f:
        queries = json.load(f)
    
    config_path = Path.home() / ".ollama-cli" / "config.json"
    cli = OllamaCLI(config_path)
    
    results = []
    
    for i, query in enumerate(queries):
        print(f"Processing query {i+1}/{len(queries)}")
        response = cli.chat(query['prompt'], stream=False)
        
        results.append({
            'query': query,
            'response': response
        })
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"Results saved to {output_file}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: batch-process.py <queries.json> <output.json>")
        sys.exit(1)
    
    batch_process(Path(sys.argv[1]), Path(sys.argv[2]))
```

Example queries file:
```json
[
  {"id": 1, "prompt": "Explain the main architecture"},
  {"id": 2, "prompt": "What are the security considerations?"},
  {"id": 3, "prompt": "How do I deploy this?"}
]
```

## Part 9: Monitoring and Maintenance

### 9.1 Health Check Script

Create `~/ollama-cli/health-check.sh`:

```bash
#!/usr/bin/env bash
# Check health of Ollama services

echo "=== Ollama Health Check ==="
echo ""

# Check Ollama service
echo "1. Ollama Service:"
if systemctl is-active --quiet ollama; then
    echo "   ✓ Running"
else
    echo "   ✗ Not running"
fi

# Check Open WebUI
echo ""
echo "2. Open WebUI:"
if systemctl is-active --quiet open-webui; then
    echo "   ✓ Running"
    if curl -s http://localhost:8080 > /dev/null; then
        echo "   ✓ Accessible"
    else
        echo "   ✗ Not accessible"
    fi
else
    echo "   ✗ Not running"
fi

# Check RAG indexer
echo ""
echo "3. RAG Indexer:"
if systemctl --user is-active --quiet ollama-rag-indexer; then
    echo "   ✓ Running"
else
    echo "   ✗ Not running"
fi

# Check disk space
echo ""
echo "4. Disk Space:"
MODELS_SIZE=$(du -sh ~/.ollama 2>/dev/null | cut -f1)
RAG_SIZE=$(du -sh ~/.ollama-cli/rag 2>/dev/null | cut -f1)
echo "   Models: $MODELS_SIZE"
echo "   RAG DB: $RAG_SIZE"

# Check available models
echo ""
echo "5. Available Models:"
ollama list

echo ""
echo "=== End Health Check ==="
```

### 9.2 Backup Script

Create `~/ollama-cli/backup.sh`:

```bash
#!/usr/bin/env bash
# Backup conversations and RAG database

BACKUP_DIR="$HOME/ollama-cli-backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

echo "Creating backup in $BACKUP_DIR"

# Backup conversations
cp -r ~/.ollama-cli/conversations "$BACKUP_DIR/"
echo "✓ Conversations backed up"

# Backup RAG database
cp -r ~/.ollama-cli/rag "$BACKUP_DIR/"
echo "✓ RAG database backed up"

# Backup config
cp ~/.ollama-cli/config.json "$BACKUP_DIR/"
echo "✓ Config backed up"

# Create archive
tar -czf "$BACKUP_DIR.tar.gz" -C "$(dirname $BACKUP_DIR)" "$(basename $BACKUP_DIR)"
rm -rf "$BACKUP_DIR"

echo "✓ Backup completed: $BACKUP_DIR.tar.gz"
```

### 9.3 Log Rotation

Add to NixOS configuration:

```nix
services.logrotate = {
  enable = true;
  settings = {
    "/var/log/ollama/*.log" = {
      frequency = "daily";
      rotate = 7;
      compress = true;
      delaycompress = true;
      missingok = true;
      notifempty = true;
    };
  };
};
```

## Part 10: Troubleshooting

### 10.1 Common Issues

**Ollama not responding:**
```bash
systemctl status ollama
journalctl -u ollama -f
sudo systemctl restart ollama
```

**RAG indexing fails:**
```bash
# Check permissions
ls -la ~/.ollama-cli/rag

# Clear and rebuild
rm -rf ~/.ollama-cli/rag/chroma
ollama-code --rag-dir ~/docs --index-only
```

**Open WebUI connection issues:**
```bash
# Check Ollama is accessible
curl http://localhost:11434/api/tags

# Restart Open WebUI
sudo systemctl restart open-webui

# Check logs
journalctl -u open-webui -f
```

**Out of memory:**
```bash
# Use smaller models
ollama pull llama3.2:7b  # Instead of 70b

# Or use quantized models
ollama pull llama3.2:7b-q4_0
```

### 10.2 Performance Issues

**Slow responses:**
- Use GPU acceleration (CUDA/ROCm)
- Switch to smaller/quantized models
- Reduce RAG chunk size
- Limit conversation history

**High disk usage:**
```bash
# Clean up old models
ollama rm unused-model

# Compress RAG database
cd ~/.ollama-cli/rag/chroma
# Implement custom compression if needed
```

### 10.3 Debug Mode

Add to `ollama-cli.py`:

```python
import logging

# Enable debug logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Path.home() / '.ollama-cli' / 'debug.log'),
        logging.StreamHandler()
    ]
)
```

Run with debug output:
```bash
ollama-code --debug -m "test query"
```

## Part 11: Security Considerations

### 11.1 Secure Open WebUI

```nix
services.open-webui = {
  environment = {
    WEBUI_AUTH = "True";
    ENABLE_SIGNUP = "False";  # Disable public registration
    WEBUI_SECRET_KEY = "generate-a-strong-secret-key";
  };
};

# Use reverse proxy with SSL
services.nginx = {
  enable = true;
  virtualHosts."ollama.yourdomain.com" = {
    enableACME = true;
    forceSSL = true;
    locations."/" = {
      proxyPass = "http://127.0.0.1:8080";
      proxyWebsockets = true;
    };
  };
};
```

### 11.2 Restrict Access

```nix
# Only allow local access
services.ollama.listenAddress = "127.0.0.1:11434";

# Or use firewall rules
networking.firewall = {
  allowedTCPPorts = [ ];  # Don't expose Ollama externally
};
```

### 11.3 Data Privacy

- Keep sensitive documents in encrypted directories
- Use separate RAG databases for different projects
- Regularly backup and encrypt backups
- Clear conversation history for sensitive topics

## Part 12: Quick Reference

### Essential Commands

```bash
# Start interactive session
ollama-code

# With RAG
ollama-code --rag-dir ~/docs

# Single query
ollama-code -m "your question"

# Different model
ollama-code --model codellama

# Index documents
ollama-code --rag-dir ~/docs --index-only

# Start background indexer
ollama-index

# Health check
~/ollama-cli/health-check.sh

# Backup
~/ollama-cli/backup.sh
```

### Service Management

```bash
# Ollama
sudo systemctl status ollama
sudo systemctl restart ollama

# Open WebUI
sudo systemctl status open-webui
sudo systemctl restart open-webui

# RAG Indexer
systemctl --user status ollama-rag-indexer
systemctl --user restart ollama-rag-indexer
```

### Web Interfaces

- **Open WebUI**: http://localhost:8080
- **Ollama API**: http://localhost:11434

## Part 13: Next Steps

1. **Customize prompts** for your specific use cases
2. **Train on domain-specific data** using RAG
3. **Integrate with CI/CD** for automated code review
4. **Create custom plugins** for Open WebUI
5. **Set up monitoring** with Prometheus/Grafana
6. **Implement caching** for common queries
7. **Add speech-to-text** for voice input
8. **Create mobile apps** using Ollama API

## Additional Resources

- Ollama Documentation: https://ollama.ai/docs
- Open WebUI GitHub: https://github.com/open-webui/open-webui
- ChromaDB Docs: https://docs.trychroma.com
- LangChain: https://python.langchain.com
- NixOS Wiki: https://nixos.wiki

---

This setup provides a complete, production-ready Ollama environment on NixOS with advanced features comparable to commercial AI assistants!
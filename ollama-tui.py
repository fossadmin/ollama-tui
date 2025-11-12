#!/usr/bin/env python3
"""
Ollama CLI TUI - Modern terminal interface for Ollama with RAG and Memory
Enhanced with syntax highlighting, file upload, and image display
"""
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional, List
import json
import base64

from textual import work
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import (
    Header, Footer, Input, RichLog, Button, Static, 
    TabbedContent, TabPane, DirectoryTree, Markdown, Label, TextArea
)
from textual.binding import Binding
from textual.reactive import reactive
from textual.screen import Screen

from rich.syntax import Syntax
from rich.console import Console
from rich.markdown import Markdown as RichMarkdown

import ollama
import chromadb
from chromadb.config import Settings


class CodeViewer(ScrollableContainer):
    """Widget to display code with syntax highlighting"""
    
    def __init__(self, code: str, language: str = "python"):
        super().__init__()
        self.code = code
        self.language = language
    
    def compose(self) -> ComposeResult:
        syntax = Syntax(self.code, self.language, theme="monokai", line_numbers=True)
        yield Static(syntax)


class FileUploadDialog(Screen):
    """Dialog for uploading files"""
    
    BINDINGS = [
        Binding("escape", "dismiss", "Cancel"),
    ]
    
    def compose(self) -> ComposeResult:
        with Vertical():
            yield Label("Select a file to upload:", classes="dialog-title")
            yield DirectoryTree("./", id="file-tree")
            with Horizontal():
                yield Button("Upload", variant="primary", id="upload-btn")
                yield Button("Cancel", variant="default", id="cancel-btn")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel-btn":
            self.dismiss(None)
        elif event.button.id == "upload-btn":
            tree = self.query_one(DirectoryTree)
            if tree.cursor_node:
                file_path = Path(tree.cursor_node.data.path)
                if file_path.is_file():
                    self.dismiss(file_path)
    
    def action_dismiss(self) -> None:
        self.dismiss(None)


class ImageViewer(Container):
    """Widget to display images (using ASCII art or sixel if supported)"""
    
    def __init__(self, image_path: Path):
        super().__init__()
        self.image_path = image_path
    
    def compose(self) -> ComposeResult:
        # For now, just show the path. Full image display requires terminal support
        yield Label(f"Image: {self.image_path.name}")
        yield Label(f"Path: {self.image_path}")
        yield Label("(Full image display requires sixel-capable terminal)")


class StatusBar(Static):
    """Status bar showing model and connection info"""
    model = reactive("llama3.2")
    rag_enabled = reactive(False)
    memory_file = reactive("OLLAMA.md")
    
    def render(self) -> str:
        rag_status = "✓" if self.rag_enabled else "✗"
        return f"Model: {self.model} | RAG: {rag_status} | Memory: {self.memory_file}"


class MessageLog(RichLog):
    """Custom message log with auto-scroll and syntax highlighting"""
    
    def on_mount(self) -> None:
        self.can_focus = False
    
    def add_user_message(self, message: str) -> None:
        """Add a user message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold cyan]{timestamp} You:[/bold cyan] {message}")
    
    def add_assistant_message(self, message: str) -> None:
        """Add an assistant message with markdown and code highlighting"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold green]{timestamp} Assistant:[/bold green]")
        
        # Parse and highlight code blocks
        self._render_message_with_code(message)
    
    def _render_message_with_code(self, message: str) -> None:
        """Render message with code block highlighting"""
        lines = message.split('\n')
        in_code_block = False
        code_lines = []
        language = "python"
        
        for line in lines:
            if line.startswith('```'):
                if in_code_block:
                    # End of code block - render it
                    code = '\n'.join(code_lines)
                    syntax = Syntax(code, language, theme="monokai", line_numbers=True)
                    self.write(syntax)
                    code_lines = []
                    in_code_block = False
                else:
                    # Start of code block
                    in_code_block = True
                    # Extract language if specified
                    lang = line[3:].strip()
                    if lang:
                        language = lang
            elif in_code_block:
                code_lines.append(line)
            else:
                # Regular text
                self.write(line)
        
        # Handle unclosed code block
        if code_lines:
            code = '\n'.join(code_lines)
            syntax = Syntax(code, language, theme="monokai", line_numbers=True)
            self.write(syntax)
    
    def add_system_message(self, message: str) -> None:
        """Add a system message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold yellow]{timestamp} System:[/bold yellow] {message}")
    
    def add_error_message(self, message: str) -> None:
        """Add an error message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold red]{timestamp} Error:[/bold red] {message}")
    
    def add_file_message(self, file_path: Path) -> None:
        """Add a message about an uploaded file"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold blue]{timestamp} File:[/bold blue] {file_path.name}")
        
        # Try to show file content with syntax highlighting
        if file_path.suffix in ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.rs', '.go']:
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                
                language = {
                    '.py': 'python',
                    '.js': 'javascript',
                    '.ts': 'typescript',
                    '.java': 'java',
                    '.cpp': 'cpp',
                    '.c': 'c',
                    '.rs': 'rust',
                    '.go': 'go'
                }.get(file_path.suffix, 'python')
                
                # Show first 30 lines
                lines = content.split('\n')[:30]
                preview = '\n'.join(lines)
                if len(content.split('\n')) > 30:
                    preview += '\n... (truncated)'
                
                syntax = Syntax(preview, language, theme="monokai", line_numbers=True)
                self.write(syntax)
            except Exception as e:
                self.write(f"[dim]Could not preview file: {e}[/dim]")


class MemoryViewer(ScrollableContainer):
    """Widget to view and edit memory"""
    
    def __init__(self, memory_file: Path):
        super().__init__()
        self.memory_file = memory_file
    
    def compose(self) -> ComposeResult:
        if self.memory_file.exists():
            with open(self.memory_file, 'r') as f:
                content = f.read()
            yield Markdown(content)
        else:
            yield Label("No memory file found. Create one with /memory add")


class RAGBrowser(Container):
    """Widget to browse RAG documents"""
    
    def compose(self) -> ComposeResult:
        yield Label("RAG Documents", classes="section-title")
        storage_dir = Path.home() / ".ollama-cli" / "rag"
        if storage_dir.exists():
            yield DirectoryTree(str(storage_dir))
        else:
            yield Label("RAG not initialized")


class ConversationList(ScrollableContainer):
    """List of saved conversations"""
    
    def compose(self) -> ComposeResult:
        yield Label("Saved Conversations", classes="section-title")
        storage_dir = Path.home() / ".ollama-cli" / "conversations"
        if storage_dir.exists():
            conversations = list(storage_dir.glob("*.json"))
            if conversations:
                for conv_file in sorted(conversations, reverse=True):
                    yield Button(conv_file.stem, id=f"conv_{conv_file.stem}")
            else:
                yield Label("No saved conversations")
        else:
            yield Label("No saved conversations")


class OllamaRAGSystem:
    """RAG system for document retrieval"""
    
    def __init__(self):
        storage_dir = Path.home() / ".ollama-cli" / "rag"
        storage_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            self.chroma_client = chromadb.Client(Settings(
                persist_directory=str(storage_dir / "chroma")
            ))
            self.collection = self.chroma_client.get_collection("documents")
            self.enabled = True
        except:
            self.enabled = False
    
    def retrieve(self, query: str, n_results: int = 3) -> tuple:
        """Retrieve relevant documents"""
        if not self.enabled:
            return [], []
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if results['documents'] and results['documents'][0]:
                return results['documents'][0], results['metadatas'][0]
            return [], []
        except Exception as e:
            return [], []


class MemoryManager:
    """Manage OLLAMA.md memory"""
    
    def __init__(self, memory_file: Path):
        self.memory_file = memory_file
        self.memory_content = self.load_memory()
    
    def load_memory(self) -> str:
        if self.memory_file.exists():
            with open(self.memory_file, 'r') as f:
                return f.read()
        return ""
    
    def get_context(self) -> str:
        if self.memory_content:
            return f"\n[PERSISTENT MEMORY]\n{self.memory_content}\n[END MEMORY]\n\n"
        return ""


class OllamaTUI(App):
    """Ollama CLI TUI Application"""
    
    CSS = """
    Screen {
        background: $surface;
    }
    
    #chat-container {
        height: 1fr;
        border: solid $primary;
    }
    
    #input-container {
        height: auto;
        dock: bottom;
        background: $panel;
        padding: 1;
    }
    
    MessageLog {
        height: 1fr;
        border: solid $accent;
        background: $surface;
        padding: 1;
    }
    
    Input {
        width: 1fr;
    }
    
    StatusBar {
        dock: top;
        height: 1;
        background: $accent;
        color: $text;
        padding: 0 1;
    }
    
    .section-title {
        background: $primary;
        color: $text;
        padding: 0 1;
        text-style: bold;
    }
    
    Button {
        margin: 0 1;
    }
    
    #sidebar {
        width: 30;
        border-right: solid $primary;
    }
    
    .dialog-title {
        background: $primary;
        padding: 1;
        text-style: bold;
    }
    
    FileUploadDialog {
        align: center middle;
    }
    
    FileUploadDialog > Vertical {
        width: 60;
        height: 30;
        background: $surface;
        border: solid $primary;
    }
    """
    
    BINDINGS = [
        Binding("ctrl+q", "quit", "Quit", show=True),
        Binding("ctrl+s", "save_conversation", "Save", show=True),
        Binding("ctrl+l", "clear_conversation", "Clear", show=True),
        Binding("ctrl+m", "toggle_memory", "Memory", show=True),
        Binding("ctrl+u", "upload_file", "Upload", show=True),
        Binding("f1", "show_help", "Help", show=True),
    ]
    
    def __init__(self):
        super().__init__()
        self.model = "llama3.2"
        self.conversation_history = []
        self.client = ollama.Client()
        self.uploaded_files = []
        
        # Initialize memory
        self.memory_file = Path.cwd() / "OLLAMA.md"
        self.memory_manager = MemoryManager(self.memory_file)
        
        # Initialize RAG
        self.rag_system = OllamaRAGSystem()
    
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield StatusBar(id="status")
        
        with Horizontal():
            # Sidebar with tabs
            with TabbedContent(id="sidebar"):
                with TabPane("Memory"):
                    yield MemoryViewer(self.memory_file)
                
                with TabPane("RAG"):
                    yield RAGBrowser()
                
                with TabPane("History"):
                    yield ConversationList()
            
            # Main chat area
            with Vertical(id="chat-container"):
                yield MessageLog(id="message-log")
                
                with Horizontal(id="input-container"):
                    yield Input(placeholder="Type your message... (or /help for commands)", id="chat-input")
                    yield Button("📎", id="upload-button", tooltip="Upload file (Ctrl+U)")
                    yield Button("Send", variant="primary", id="send-button")
        
        yield Footer()
    
    def on_mount(self) -> None:
        """Initialize on mount"""
        self.query_one("#chat-input", Input).focus()
        
        # Update status bar
        status = self.query_one(StatusBar)
        status.model = self.model
        status.rag_enabled = self.rag_system.enabled
        status.memory_file = str(self.memory_file.name)
        
        # Welcome message
        log = self.query_one(MessageLog)
        log.add_system_message("Welcome to Ollama TUI!")
        log.add_system_message(f"Model: {self.model}")
        log.add_system_message(f"RAG: {'Enabled' if self.rag_system.enabled else 'Disabled'}")
        log.add_system_message(f"Memory: {self.memory_file}")
        log.add_system_message("Type /help for available commands")
        log.add_system_message("Press Ctrl+U to upload files")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""
        if event.button.id == "send-button":
            self.send_message()
        elif event.button.id == "upload-button":
            self.action_upload_file()
        elif event.button.id and event.button.id.startswith("conv_"):
            conv_name = event.button.id.replace("conv_", "")
            self.load_conversation(conv_name)
    
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key in input"""
        self.send_message()
    
    def action_upload_file(self) -> None:
        """Show file upload dialog"""
        def handle_file(file_path: Optional[Path]) -> None:
            if file_path:
                log = self.query_one(MessageLog)
                log.add_file_message(file_path)
                self.uploaded_files.append(file_path)
        
        self.push_screen(FileUploadDialog(), handle_file)
    
    def send_message(self) -> None:
        """Send the current message"""
        input_widget = self.query_one("#chat-input", Input)
        message = input_widget.value.strip()
        
        if not message:
            return
        
        input_widget.value = ""
        
        # Check for commands
        if message.startswith('/'):
            self.handle_command(message)
        else:
            self.process_message(message)
    
    def handle_command(self, command: str) -> None:
        """Handle slash commands"""
        log = self.query_one(MessageLog)
        parts = command.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else None
        
        if cmd == '/help':
            help_text = """
Available commands:
  /help           - Show this help
  /model <name>   - Switch model
  /save [name]    - Save conversation
  /clear          - Clear conversation
  /memory         - Show memory
  /rag            - Show RAG status
  /files          - List uploaded files
  /clearfiles     - Clear uploaded files
  /quit           - Exit application

Keyboard shortcuts:
  Ctrl+Q - Quit
  Ctrl+S - Save conversation
  Ctrl+L - Clear conversation
  Ctrl+M - Toggle memory view
  Ctrl+U - Upload file
  F1 - Show help

Features:
  - Syntax highlighting for code blocks
  - File upload and preview
  - Image display (in capable terminals)
  - Markdown rendering
"""
            log.add_system_message(help_text)
        
        elif cmd == '/model':
            if arg:
                self.model = arg
                status = self.query_one(StatusBar)
                status.model = self.model
                log.add_system_message(f"Switched to model: {arg}")
            else:
                log.add_system_message(f"Current model: {self.model}")
        
        elif cmd == '/save':
            name = arg or datetime.now().strftime("%Y%m%d_%H%M%S")
            self.save_conversation(name)
            log.add_system_message(f"Conversation saved: {name}")
        
        elif cmd == '/clear':
            self.conversation_history = []
            log.clear()
            log.add_system_message("Conversation cleared")
        
        elif cmd == '/memory':
            if self.memory_manager.memory_content:
                log.add_system_message(f"Memory:\n{self.memory_manager.memory_content}")
            else:
                log.add_system_message("No memory stored")
        
        elif cmd == '/rag':
            status = "Enabled" if self.rag_system.enabled else "Disabled"
            log.add_system_message(f"RAG Status: {status}")
        
        elif cmd == '/files':
            if self.uploaded_files:
                log.add_system_message("Uploaded files:")
                for f in self.uploaded_files:
                    log.add_system_message(f"  - {f.name}")
            else:
                log.add_system_message("No files uploaded")
        
        elif cmd == '/clearfiles':
            self.uploaded_files = []
            log.add_system_message("Uploaded files cleared")
        
        elif cmd == '/quit':
            self.exit()
        
        else:
            log.add_error_message(f"Unknown command: {cmd}")
    
    @work(thread=True)
    def process_message(self, message: str) -> None:
        """Process a user message (runs in thread)"""
        log = self.query_one(MessageLog)
        
        # Add user message to log
        self.call_from_thread(log.add_user_message, message)
        
        try:
            # Get memory context
            memory_context = self.memory_manager.get_context()
            
            # Get RAG context
            rag_context = ""
            if self.rag_system.enabled:
                docs, metadatas = self.rag_system.retrieve(message)
                if docs:
                    rag_context = "Context from documents:\n"
                    for doc, meta in zip(docs[:2], metadatas[:2]):
                        source = meta.get('source', 'unknown')
                        rag_context += f"\n[From {Path(source).name}]\n{doc[:200]}...\n"
                    rag_context += "\n---\n\n"
            
            # Add uploaded files context
            file_context = ""
            if self.uploaded_files:
                file_context = "\n[UPLOADED FILES]\n"
                for file_path in self.uploaded_files:
                    try:
                        with open(file_path, 'r') as f:
                            content = f.read()[:1000]  # First 1000 chars
                        file_context += f"\nFile: {file_path.name}\n{content}\n"
                    except:
                        file_context += f"\nFile: {file_path.name} (binary)\n"
                file_context += "[END FILES]\n\n"
            
            # Build full message
            full_message = memory_context + rag_context + file_context + message
            
            # Add to conversation history
            self.conversation_history.append({
                'role': 'user',
                'content': message
            })
            
            # Prepare messages for API
            api_messages = self.conversation_history[:-1] + [{
                'role': 'user',
                'content': full_message
            }]
            
            # Get response with streaming
            response_text = ""
            response = self.client.chat(
                model=self.model,
                messages=api_messages,
                stream=True
            )
            
            for chunk in response:
                content = chunk['message']['content']
                response_text += content
            
            # Add complete response to log
            self.call_from_thread(log.add_assistant_message, response_text)
            
            # Add to conversation history
            self.conversation_history.append({
                'role': 'assistant',
                'content': response_text
            })
        
        except Exception as e:
            self.call_from_thread(log.add_error_message, f"Error: {str(e)}")
    
    def save_conversation(self, name: str) -> None:
        """Save current conversation"""
        storage_dir = Path.home() / ".ollama-cli" / "conversations"
        storage_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = storage_dir / f"{name}.json"
        
        data = {
            "id": name,
            "created_at": datetime.now().isoformat(),
            "messages": self.conversation_history
        }
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_conversation(self, name: str) -> None:
        """Load a saved conversation"""
        storage_dir = Path.home() / ".ollama-cli" / "conversations"
        file_path = storage_dir / f"{name}.json"
        
        if not file_path.exists():
            log = self.query_one(MessageLog)
            log.add_error_message(f"Conversation not found: {name}")
            return
        
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        self.conversation_history = data['messages']
        
        # Replay conversation in log
        log = self.query_one(MessageLog)
        log.clear()
        log.add_system_message(f"Loaded conversation: {name}")
        
        for msg in self.conversation_history:
            if msg['role'] == 'user':
                log.add_user_message(msg['content'])
            elif msg['role'] == 'assistant':
                log.add_assistant_message(msg['content'])
    
    def action_save_conversation(self) -> None:
        """Save conversation action"""
        name = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.save_conversation(name)
        log = self.query_one(MessageLog)
        log.add_system_message(f"Conversation saved: {name}")
    
    def action_clear_conversation(self) -> None:
        """Clear conversation action"""
        self.conversation_history = []
        log = self.query_one(MessageLog)
        log.clear()
        log.add_system_message("Conversation cleared")
    
    def action_toggle_memory(self) -> None:
        """Toggle memory view"""
        sidebar = self.query_one("#sidebar", TabbedContent)
        sidebar.active = "tab-1"  # Memory tab
    
    def action_show_help(self) -> None:
        """Show help"""
        self.handle_command('/help')


def main():
    """Main entry point"""
    app = OllamaTUI()
    app.run()


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Ollama CLI TUI - Modern terminal interface for Ollama with RAG and Memory
"""
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional, List
import json

from textual import work
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import (
    Header, Footer, Input, RichLog, Button, Static, 
    TabbedContent, TabPane, DirectoryTree, Markdown, Label
)
from textual.binding import Binding
from textual.reactive import reactive

import ollama
import chromadb
from chromadb.config import Settings


class StatusBar(Static):
    """Status bar showing model and connection info"""
    model = reactive("llama3.2")
    rag_enabled = reactive(False)
    memory_file = reactive("OLLAMA.md")
    
    def render(self) -> str:
        rag_status = "✓" if self.rag_enabled else "✗"
        return f"Model: {self.model} | RAG: {rag_status} | Memory: {self.memory_file}"


class MessageLog(RichLog):
    """Custom message log with auto-scroll"""
    
    def on_mount(self) -> None:
        self.can_focus = False
    
    def add_user_message(self, message: str) -> None:
        """Add a user message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold cyan]{timestamp} You:[/bold cyan] {message}")
    
    def add_assistant_message(self, message: str) -> None:
        """Add an assistant message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold green]{timestamp} Assistant:[/bold green] {message}")
    
    def add_system_message(self, message: str) -> None:
        """Add a system message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold yellow]{timestamp} System:[/bold yellow] {message}")
    
    def add_error_message(self, message: str) -> None:
        """Add an error message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.write(f"[bold red]{timestamp} Error:[/bold red] {message}")


class MemoryViewer(ScrollableContainer):
    """Widget to view and edit memory"""
    
    def __init__(self, memory_file: Path):
        super().__init__()
        self.memory_file = memory_file
    
    def compose(self) -> ComposeResult:
        if self.memory_file.exists():
            with open(self.memory_file, 'r') as f:
                content = f.read()
            yield Markdown(content)
        else:
            yield Label("No memory file found. Create one with /memory add")


class RAGBrowser(Container):
    """Widget to browse RAG documents"""
    
    def compose(self) -> ComposeResult:
        yield Label("RAG Documents", classes="section-title")
        storage_dir = Path.home() / ".ollama-cli" / "rag"
        if storage_dir.exists():
            yield DirectoryTree(str(storage_dir))
        else:
            yield Label("RAG not initialized")


class ConversationList(ScrollableContainer):
    """List of saved conversations"""
    
    def compose(self) -> ComposeResult:
        yield Label("Saved Conversations", classes="section-title")
        storage_dir = Path.home() / ".ollama-cli" / "conversations"
        if storage_dir.exists():
            conversations = list(storage_dir.glob("*.json"))
            if conversations:
                for conv_file in sorted(conversations, reverse=True):
                    yield Button(conv_file.stem, id=f"conv_{conv_file.stem}")
            else:
                yield Label("No saved conversations")
        else:
            yield Label("No saved conversations")


class OllamaRAGSystem:
    """RAG system for document retrieval"""
    
    def __init__(self):
        storage_dir = Path.home() / ".ollama-cli" / "rag"
        storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.chroma_client = chromadb.Client(Settings(
            persist_directory=str(storage_dir / "chroma")
        ))
        
        try:
            self.collection = self.chroma_client.get_collection("documents")
            self.enabled = True
        except:
            self.enabled = False
    
    def retrieve(self, query: str, n_results: int = 3) -> tuple:
        """Retrieve relevant documents"""
        if not self.enabled:
            return [], []
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if results['documents'] and results['documents'][0]:
                return results['documents'][0], results['metadatas'][0]
            return [], []
        except Exception as e:
            return [], []


class MemoryManager:
    """Manage OLLAMA.md memory"""
    
    def __init__(self, memory_file: Path):
        self.memory_file = memory_file
        self.memory_content = self.load_memory()
    
    def load_memory(self) -> str:
        if self.memory_file.exists():
            with open(self.memory_file, 'r') as f:
                return f.read()
        return ""
    
    def get_context(self) -> str:
        if self.memory_content:
            return f"\n[PERSISTENT MEMORY]\n{self.memory_content}\n[END MEMORY]\n\n"
        return ""


class OllamaTUI(App):
    """Ollama CLI TUI Application"""
    
    CSS = """
    Screen {
        background: $surface;
    }
    
    #chat-container {
        height: 1fr;
        border: solid $primary;
    }
    
    #input-container {
        height: auto;
        dock: bottom;
        background: $panel;
        padding: 1;
    }
    
    MessageLog {
        height: 1fr;
        border: solid $accent;
        background: $surface;
        padding: 1;
    }
    
    Input {
        width: 1fr;
    }
    
    StatusBar {
        dock: top;
        height: 1;
        background: $accent;
        color: $text;
        padding: 0 1;
    }
    
    .section-title {
        background: $primary;
        color: $text;
        padding: 0 1;
        text-style: bold;
    }
    
    Button {
        margin: 0 1;
    }
    
    #sidebar {
        width: 30;
        border-right: solid $primary;
    }
    """
    
    BINDINGS = [
        Binding("ctrl+q", "quit", "Quit", show=True),
        Binding("ctrl+s", "save_conversation", "Save", show=True),
        Binding("ctrl+l", "clear_conversation", "Clear", show=True),
        Binding("ctrl+m", "toggle_memory", "Memory", show=True),
        Binding("f1", "show_help", "Help", show=True),
    ]
    
    def __init__(self):
        super().__init__()
        self.model = "llama3.2"
        self.conversation_history = []
        self.client = ollama.Client()
        
        # Initialize memory
        self.memory_file = Path.cwd() / "OLLAMA.md"
        self.memory_manager = MemoryManager(self.memory_file)
        
        # Initialize RAG
        self.rag_system = OllamaRAGSystem()
    
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield StatusBar(id="status")
        
        with Horizontal():
            # Sidebar with tabs
            with TabbedContent(id="sidebar"):
                with TabPane("Memory"):
                    yield MemoryViewer(self.memory_file)
                
                with TabPane("RAG"):
                    yield RAGBrowser()
                
                with TabPane("History"):
                    yield ConversationList()
            
            # Main chat area
            with Vertical(id="chat-container"):
                yield MessageLog(id="message-log")
                
                with Horizontal(id="input-container"):
                    yield Input(placeholder="Type your message... (or /help for commands)", id="chat-input")
                    yield Button("Send", variant="primary", id="send-button")
        
        yield Footer()
    
    def on_mount(self) -> None:
        """Initialize on mount"""
        self.query_one("#chat-input", Input).focus()
        
        # Update status bar
        status = self.query_one(StatusBar)
        status.model = self.model
        status.rag_enabled = self.rag_system.enabled
        status.memory_file = str(self.memory_file.name)
        
        # Welcome message
        log = self.query_one(MessageLog)
        log.add_system_message("Welcome to Ollama TUI!")
        log.add_system_message(f"Model: {self.model}")
        log.add_system_message(f"RAG: {'Enabled' if self.rag_system.enabled else 'Disabled'}")
        log.add_system_message(f"Memory: {self.memory_file}")
        log.add_system_message("Type /help for available commands")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""
        if event.button.id == "send-button":
            self.send_message()
        elif event.button.id and event.button.id.startswith("conv_"):
            conv_name = event.button.id.replace("conv_", "")
            self.load_conversation(conv_name)
    
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key in input"""
        self.send_message()
    
    def send_message(self) -> None:
        """Send the current message"""
        input_widget = self.query_one("#chat-input", Input)
        message = input_widget.value.strip()
        
        if not message:
            return
        
        input_widget.value = ""
        
        # Check for commands
        if message.startswith('/'):
            self.handle_command(message)
        else:
            self.process_message(message)
    
    def handle_command(self, command: str) -> None:
        """Handle slash commands"""
        log = self.query_one(MessageLog)
        parts = command.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else None
        
        if cmd == '/help':
            help_text = """
Available commands:
  /help           - Show this help
  /model <name>   - Switch model
  /save [name]    - Save conversation
  /clear          - Clear conversation
  /memory         - Show memory
  /rag            - Show RAG status
  /quit           - Exit application

Keyboard shortcuts:
  Ctrl+Q - Quit
  Ctrl+S - Save conversation
  Ctrl+L - Clear conversation
  Ctrl+M - Toggle memory view
  F1 - Show help
"""
            log.add_system_message(help_text)
        
        elif cmd == '/model':
            if arg:
                self.model = arg
                status = self.query_one(StatusBar)
                status.model = self.model
                log.add_system_message(f"Switched to model: {arg}")
            else:
                log.add_system_message(f"Current model: {self.model}")
        
        elif cmd == '/save':
            name = arg or datetime.now().strftime("%Y%m%d_%H%M%S")
            self.save_conversation(name)
            log.add_system_message(f"Conversation saved: {name}")
        
        elif cmd == '/clear':
            self.conversation_history = []
            log.clear()
            log.add_system_message("Conversation cleared")
        
        elif cmd == '/memory':
            if self.memory_manager.memory_content:
                log.add_system_message(f"Memory:\n{self.memory_manager.memory_content}")
            else:
                log.add_system_message("No memory stored")
        
        elif cmd == '/rag':
            status = "Enabled" if self.rag_system.enabled else "Disabled"
            log.add_system_message(f"RAG Status: {status}")
        
        elif cmd == '/quit':
            self.exit()
        
        else:
            log.add_error_message(f"Unknown command: {cmd}")
    
    @work(thread=True)
    def process_message(self, message: str) -> None:
        """Process a user message (runs in thread)"""
        log = self.query_one(MessageLog)
        
        # Add user message to log
        self.call_from_thread(log.add_user_message, message)
        
        try:
            # Get memory context
            memory_context = self.memory_manager.get_context()
            
            # Get RAG context
            rag_context = ""
            if self.rag_system.enabled:
                docs, metadatas = self.rag_system.retrieve(message)
                if docs:
                    rag_context = "Context from documents:\n"
                    for doc, meta in zip(docs[:2], metadatas[:2]):
                        source = meta.get('source', 'unknown')
                        rag_context += f"\n[From {Path(source).name}]\n{doc[:200]}...\n"
                    rag_context += "\n---\n\n"
            
            # Build full message
            full_message = memory_context + rag_context + message
            
            # Add to conversation history
            self.conversation_history.append({
                'role': 'user',
                'content': message
            })
            
            # Prepare messages for API
            api_messages = self.conversation_history[:-1] + [{
                'role': 'user',
                'content': full_message
            }]
            
            # Get response with streaming
            response_text = ""
            response = self.client.chat(
                model=self.model,
                messages=api_messages,
                stream=True
            )
            
            # Create a buffer for the response
            buffer = ""
            
            for chunk in response:
                content = chunk['message']['content']
                buffer += content
                
                # Update display every 10 characters or on newline
                if len(buffer) > 10 or '\n' in buffer:
                    response_text += buffer
                    # We can't update RichLog incrementally easily, so we'll show full response at end
                    buffer = ""
            
            # Add any remaining buffer
            response_text += buffer
            
            # Add complete response to log
            self.call_from_thread(log.add_assistant_message, response_text)
            
            # Add to conversation history
            self.conversation_history.append({
                'role': 'assistant',
                'content': response_text
            })
        
        except Exception as e:
            self.call_from_thread(log.add_error_message, f"Error: {str(e)}")
    
    def save_conversation(self, name: str) -> None:
        """Save current conversation"""
        storage_dir = Path.home() / ".ollama-cli" / "conversations"
        storage_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = storage_dir / f"{name}.json"
        
        data = {
            "id": name,
            "created_at": datetime.now().isoformat(),
            "messages": self.conversation_history
        }
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_conversation(self, name: str) -> None:
        """Load a saved conversation"""
        storage_dir = Path.home() / ".ollama-cli" / "conversations"
        file_path = storage_dir / f"{name}.json"
        
        if not file_path.exists():
            log = self.query_one(MessageLog)
            log.add_error_message(f"Conversation not found: {name}")
            return
        
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        self.conversation_history = data['messages']
        
        # Replay conversation in log
        log = self.query_one(MessageLog)
        log.clear()
        log.add_system_message(f"Loaded conversation: {name}")
        
        for msg in self.conversation_history:
            if msg['role'] == 'user':
                log.add_user_message(msg['content'])
            elif msg['role'] == 'assistant':
                log.add_assistant_message(msg['content'])
    
    def action_save_conversation(self) -> None:
        """Save conversation action"""
        name = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.save_conversation(name)
        log = self.query_one(MessageLog)
        log.add_system_message(f"Conversation saved: {name}")
    
    def action_clear_conversation(self) -> None:
        """Clear conversation action"""
        self.conversation_history = []
        log = self.query_one(MessageLog)
        log.clear()
        log.add_system_message("Conversation cleared")
    
    def action_toggle_memory(self) -> None:
        """Toggle memory view"""
        sidebar = self.query_one("#sidebar", TabbedContent)
        sidebar.active = "tab-1"  # Memory tab
    
    def action_show_help(self) -> None:
        """Show help"""
        self.handle_command('/help')


def main():
    """Main entry point"""
    app = OllamaTUI()
    app.run()


if __name__ == "__main__":
    main()

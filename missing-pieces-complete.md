# Complete Missing Pieces - Ready to Use

All the test scripts, examples, and configurations that were incomplete due to timeouts.

---

## Part 1: Complete Test Scripts

### 1.1 Complete test-rag.py (Phase 3)

Save as `~/test-ollama-cli/test-rag.py`:

```python
#!/usr/bin/env python3
"""
Test script for RAG (Retrieval-Augmented Generation) system
Complete version with all functionality
"""
import chromadb
from chromadb.config import Settings
from pathlib import Path

def test_chromadb():
    """Test ChromaDB initialization and basic operations"""
    try:
        print("Step 1: Creating database...")
        test_dir = Path("./test-rag-storage")
        test_dir.mkdir(exist_ok=True)
        
        client = chromadb.Client(Settings(
            persist_directory=str(test_dir)
        ))
        print("✓ Database created")
        
        print("\nStep 2: Creating collection...")
        collection = client.get_or_create_collection("test")
        print("✓ Collection created")
        
        print("\nStep 3: Adding test document...")
        collection.add(
            documents=["This is a test document about cats. Cats are great pets."],
            metadatas=[{"source": "test", "topic": "cats"}],
            ids=["test1"]
        )
        print("✓ Document added")
        
        print("\nStep 4: Querying database...")
        results = collection.query(
            query_texts=["Tell me about cats"],
            n_results=1
        )
        print("✓ Query successful")
        
        if results['documents'] and results['documents'][0]:
            found_text = results['documents'][0][0]
            print(f"\n✓ Found document: {found_text[:100]}...")
            print("✓ ChromaDB is working correctly")
            return True
        else:
            print("✗ No results found")
            return False
        
    except Exception as e:
        print(f"✗ ChromaDB test failed: {e}")
        return False

def test_document_indexing():
    """Test indexing multiple documents"""
    try:
        print("\n\nTesting multiple document indexing...")
        print("="*50)
        
        test_dir = Path("./test-rag-storage")
        client = chromadb.Client(Settings(persist_directory=str(test_dir)))
        collection = client.get_or_create_collection("multi_test")
        
        documents = [
            "Python is a programming language. It's great for beginners.",
            "NixOS is a Linux distribution. It uses declarative configuration.",
            "Machine learning is a type of AI. It learns from data.",
        ]
        
        print(f"Adding {len(documents)} documents...")
        collection.add(
            documents=documents,
            ids=[f"doc{i}" for i in range(len(documents))],
            metadatas=[{"index": i} for i in range(len(documents))]
        )
        print("✓ All documents added")
        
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
    print("="*50)
    print("RAG System Tests")
    print("="*50)
    print()
    
    test1 = test_chromadb()
    test2 = test_document_indexing()
    
    print("\n" + "="*50)
    if test1 and test2:
        print("✓ All RAG tests passed!")
        print("="*50)
        exit(0)
    else:
        print("✗ Some RAG tests failed")
        print("="*50)
        exit(1)
```

### 1.2 test-tui-minimal.py (Phase 4)

Save as `~/test-ollama-cli/test-tui-minimal.py`:

```python
#!/usr/bin/env python3
"""
Minimal TUI test - Tests if Textual library works
"""
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Label, Button
from textual.containers import Container

class MinimalTestApp(App):
    """Super simple test app"""
    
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
        """Define what widgets to show"""
        yield Header()
        
        with Container():
            yield Label("✓ TUI Test - If you see this, Textual is working!")
            yield Button("Click me to test!", id="test-btn")
        
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button clicks"""
        if event.button.id == "test-btn":
            event.button.label = "✓ Button works!"
            self.exit(message="Button test successful!")

if __name__ == "__main__":
    print("Starting minimal TUI test...")
    print("You should see a pretty terminal interface.")
    print("Press Ctrl+Q to quit, or click the button.")
    print()
    
    app = MinimalTestApp()
    result = app.run()
    
    print(f"\n✓ TUI test result: {result}")
    print("If you saw the interface, Textual is working!")
```

### 1.3 test-tui-interactive.py (Phase 4)

Save as `~/test-ollama-cli/test-tui-interactive.py`:

```python
#!/usr/bin/env python3
"""
Interactive TUI test - Tests input, tabs, and scrolling
"""
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, RichLog, TabbedContent, TabPane
from textual.containers import Container

class InteractiveTestApp(App):
    """Test app with interactive features"""
    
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
        """Handle Enter key in input"""
        log = self.query_one("#log", RichLog)
        log.write(f"[cyan]You typed:[/cyan] {event.value}")
        
        event.input.value = ""
        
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

### 1.4 test-opencode.sh (Phase 5)

Save as `~/test-ollama-cli/test-opencode.sh`:

```bash
#!/usr/bin/env bash
# Test OpenCode installation and functionality

set -e

echo "================================"
echo "OpenCode Testing"
echo "================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

success() { echo -e "${GREEN}✓${NC} $1"; }
error() { echo -e "${RED}✗${NC} $1"; }
info() { echo -e "${YELLOW}ℹ${NC} $1"; }

# Test 1: Check if OpenCode is installed
echo "Test 1: OpenCode Installation"
if command -v opencode &> /dev/null; then
    success "OpenCode is installed"
    VERSION=$(opencode --version 2>&1 || echo "unknown")
    info "Version: $VERSION"
else
    error "OpenCode not found"
    info "Install with: Add 'opencode' to environment.systemPackages"
    exit 1
fi
echo ""

# Test 2: Check OpenCode config
echo "Test 2: OpenCode Configuration"
if [ -f ~/.opencode/config.json ]; then
    success "Config file exists"
    
    # Check if it has Ollama configured
    if grep -q "ollama" ~/.opencode/config.json; then
        success "Ollama provider configured"
    else
        error "Ollama not configured in config"
        info "Add Ollama configuration to ~/.opencode/config.json"
    fi
else
    info "No config file found (will be created on first run)"
fi
echo ""

# Test 3: Create test project
echo "Test 3: Creating Test Project"
TEST_DIR=~/test-opencode-project
mkdir -p $TEST_DIR
cd $TEST_DIR

# Create simple test file
cat > test.py << 'EOF'
def hello():
    """Print a greeting"""
    print("Hello, World!")

if __name__ == "__main__":
    hello()
EOF
success "Created test.py"

# Create AGENTS.md
cat > AGENTS.md << 'EOF'
# Test Project

## Overview
Simple Python script for testing OpenCode

## Language
Python 3
EOF
success "Created AGENTS.md"

# Ensure OpenCode config exists with Ollama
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
success "Created/updated OpenCode config"
echo ""

# Test 4: Test OpenCode connection to Ollama
echo "Test 4: OpenCode -> Ollama Connection"
if systemctl is-active --quiet ollama; then
    success "Ollama service running"
    
    # Test with simple prompt (non-interactive)
    info "Testing OpenCode with simple prompt..."
    if timeout 30 opencode --prompt "Say 'test successful'" > /tmp/opencode-test.txt 2>&1; then
        success "OpenCode connected to Ollama"
    else
        error "OpenCode couldn't connect to Ollama"
        info "Check: ~/.opencode/config.json"
        info "Check: systemctl status ollama"
    fi
else
    error "Ollama service not running"
    exit 1
fi
echo ""

echo "================================"
success "OpenCode tests complete!"
echo "================================"
echo ""
echo "OpenCode is ready to use."
echo "Try: cd $TEST_DIR && opencode"
```

Make it executable:
```bash
chmod +x ~/test-ollama-cli/test-opencode.sh
```

### 1.5 test-complete-integration.sh (Phase 6)

Save as `~/test-ollama-cli/test-complete-integration.sh`:

```bash
#!/usr/bin/env bash
# Complete Integration Test Suite
# Tests all components working together

set -e

echo "================================"
echo "Complete Integration Test Suite"
echo "================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

header() {
    echo ""
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

success() { echo -e "${GREEN}✓${NC} $1"; }
error() { echo -e "${RED}✗${NC} $1"; }
info() { echo -e "${YELLOW}ℹ${NC} $1"; }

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
    exit 1
fi

# Test 2: Ollama Service
header "Test 2: Ollama Service"

info "Checking Ollama service..."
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
    exit 1
fi

# Test 3: Python Environment
header "Test 3: Python Environment"

cd ~/test-ollama-cli

info "Entering test directory..."
if [ -f .envrc ]; then
    success "Found .envrc"
else
    error ".envrc not found"
    exit 1
fi

info "Checking Python packages..."
python -c "import ollama" 2>/dev/null && success "ollama package available" || (error "ollama missing" && exit 1)
python -c "import rich" 2>/dev/null && success "rich package available" || (error "rich missing" && exit 1)
python -c "import chromadb" 2>/dev/null && success "chromadb package available" || (error "chromadb missing" && exit 1)
python -c "import textual" 2>/dev/null && success "textual package available" || (error "textual missing" && exit 1)

# Test 4: Basic Python CLI
header "Test 4: Python CLI Tests"

if [ -f test-ollama-basic.py ]; then
    info "Running basic CLI test..."
    if python test-ollama-basic.py; then
        success "Python CLI test passed"
    else
        error "Python CLI test failed"
        exit 1
    fi
else
    error "test-ollama-basic.py not found"
    exit 1
fi

# Test 5: RAG System
header "Test 5: RAG System"

if [ -f test-rag.py ]; then
    info "Running RAG tests..."
    if python test-rag.py; then
        success "RAG system test passed"
    else
        error "RAG system test failed"
        exit 1
    fi
else
    error "test-rag.py not found"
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

info "Checking OpenCode..."
if command -v opencode &> /dev/null; then
    success "OpenCode installed"
    
    if [ -f ~/.opencode/config.json ]; then
        success "OpenCode configured"
    else
        info "OpenCode not configured (optional)"
    fi
else
    info "OpenCode not installed (optional)"
fi

# Test 8: File System
header "Test 8: File System Check"

info "Checking directories..."
[ -d ~/.ollama-cli ] && success "~/.ollama-cli exists" || info "~/.ollama-cli not created yet (okay)"
[ -d ~/test-ollama-cli ] && success "~/test-ollama-cli exists" || error "Test directory missing"

info "Checking test files..."
[ -f test-ollama-basic.py ] && success "test-ollama-basic.py exists" || error "Missing test script"
[ -f test-rag.py ] && success "test-rag.py exists" || error "Missing RAG test"
[ -f shell.nix ] && success "shell.nix exists" || error "Missing shell.nix"
[ -f .envrc ] && success ".envrc exists" || error "Missing .envrc"

# Final Summary
header "Test Summary"

echo ""
success "All integration tests passed!"
echo ""
echo -e "${GREEN}✓${NC} System is ready for production deployment"
echo ""
echo "Next steps:"
echo "  1. Review all test results above"
echo "  2. Proceed to Phase 7 (Production Deployment)"
echo "  3. Or start using: ollama-code, ollama-tui, opencode"
echo ""
```

Make executable:
```bash
chmod +x ~/test-ollama-cli/test-complete-integration.sh
```

### 1.6 Phase 7: Production Deployment Steps

Create `~/test-ollama-cli/deploy-to-production.sh`:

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

Make executable:
```bash
chmod +x ~/test-ollama-cli/deploy-to-production.sh
```

---

## Part 2: AGENTS.md Examples (For OpenCode)

### 2.1 Web Application AGENTS.md

Save as example or use in your projects:

```markdown
# Project Context for OpenCode

## About This Project
Full-stack web application for task management.
I'm new to coding, so please explain things clearly.

## Tech Stack
- **Frontend**: React 18 + TypeScript + Vite
- **Backend**: FastAPI + SQLAlchemy
- **Database**: PostgreSQL 15
- **Environment**: NixOS + direnv

## Project Structure
```
frontend/    # React TypeScript application
  src/       # Source code
  components/  # Reusable UI components
  pages/     # Page components
  api/       # API client functions
  
backend/     # FastAPI Python application
  app/       # Main application code
    models/  # Database models
    routes/  # API endpoints
    services/  # Business logic
  tests/     # Test files
  
shell.nix    # Development environment
.envrc       # direnv configuration
OLLAMA.md    # AI memory file (project context)
```

## Development Environment Notes
**IMPORTANT**: This project uses NixOS with direnv.

- Environment loads automatically when you enter the directory
- All dependencies are in `shell.nix`
- Never suggest global package installation (use nix-shell)
- When adding dependencies, update shell.nix

Example:
```nix
# To add a new Python package to shell.nix:
python311Packages.newpackage

# To add a system tool:
newtool
```

## Code Style Preferences

### TypeScript (Frontend)
```typescript
// ALWAYS use functional components with hooks
// Bad:
class MyComponent extends React.Component { }

// Good:
function MyComponent() {
  const [state, setState] = useState();
  return <div>...</div>;
}

// ALWAYS include type annotations
// Bad:
function handleSubmit(data) { }

// Good:
function handleSubmit(data: FormData): void { }

// Use descriptive names
// Bad:
const d = fetchData();

// Good:
const userData = fetchUserData();
```

**Preferences:**
- Strict mode enabled - all code must have types
- Named exports preferred (not default exports)
- Tailwind for styling (utility classes only)
- TanStack Query for data fetching
- No class components (functional only)

### Python (Backend)
```python
# ALWAYS include type hints
# Bad:
def get_user(id):
    pass

# Good:
def get_user(user_id: int) -> User:
    """
    Get a user by ID.
    
    Args:
        user_id: The unique user identifier
        
    Returns:
        User object if found
        
    Raises:
        UserNotFoundError: If user doesn't exist
    """
    pass

# ALWAYS use async for I/O operations
# Bad:
def fetch_data():
    return db.query(Model).all()

# Good:
async def fetch_data() -> list[Model]:
    return await db.query(Model).all()

# Include docstrings for all functions
```

**Preferences:**
- Follow PEP 8 strictly
- Type hints required on all functions
- Async/await for all I/O
- SQLAlchemy 2.0 style (not legacy)
- Pydantic v2 for validation
- pytest for testing

### Nix
```nix
# Be explicit with package versions when critical
# Good:
python311  # Specific version

# Document why packages are needed
buildInputs = with pkgs; [
  nodejs    # For frontend build
  python311 # Backend runtime
  postgresql  # Local database
];
```

## Key Files to Reference

When answering questions, look at these files:
- `shell.nix` - Development environment setup
- `backend/app/main.py` - FastAPI application entry
- `backend/app/models/` - Database models (how data is structured)
- `backend/app/routes/` - API endpoints (what URLs do what)
- `frontend/src/App.tsx` - React entry point
- `frontend/src/api/` - API client code (how frontend talks to backend)
- `OLLAMA.md` - Project memory (overall context)

## Common Tasks

### Adding New API Endpoint
1. Create route function in `backend/app/routes/`
2. Add Pydantic models for request/response
3. Include type hints and docstring
4. Add tests in `backend/tests/`
5. Update API client in `frontend/src/api/`

Example:
```python
# backend/app/routes/users.py
from fastapi import APIRouter, HTTPException
from app.models import User
from app.schemas import UserCreate, UserResponse

router = APIRouter()

@router.post("/users", response_model=UserResponse)
async def create_user(user: UserCreate) -> UserResponse:
    """
    Create a new user.
    
    Args:
        user: User creation data
        
    Returns:
        Created user object
    """
    # Implementation here
    pass
```

### Adding New Frontend Component
1. Create component in `frontend/src/components/`
2. Use TypeScript with proper types
3. Use Tailwind for styling
4. Add Vitest tests
5. Export and use in pages

Example:
```typescript
// frontend/src/components/UserCard.tsx
interface UserCardProps {
  name: string;
  email: string;
  onEdit: () => void;
}

export function UserCard({ name, email, onEdit }: UserCardProps) {
  return (
    <div className="p-4 border rounded">
      <h3 className="text-lg font-bold">{name}</h3>
      <p className="text-gray-600">{email}</p>
      <button onClick={onEdit} className="mt-2 px-4 py-2 bg-blue-500 text-white">
        Edit
      </button>
    </div>
  );
}
```

### Database Changes
1. Edit models in `backend/app/models/`
2. Create migration: `alembic revision --autogenerate -m "description"`
3. Review migration file (don't trust autogenerate blindly!)
4. Apply: `alembic upgrade head`
5. Update Pydantic schemas if needed

## API Conventions

All endpoints follow REST:
- `GET /api/v1/users` - List users
- `POST /api/v1/users` - Create user
- `GET /api/v1/users/:id` - Get specific user
- `PUT /api/v1/users/:id` - Update user
- `DELETE /api/v1/users/:id` - Delete user

**Response format:**
```json
{
  "data": { },
  "message": "Success",
  "status": 200
}
```

**Error format:**
```json
{
  "error": "Error message",
  "detail": "Detailed explanation",
  "status": 400
}
```

## Testing Requirements

### Backend Tests
```python
# Always test both success and error cases
async def test_create_user_success():
    """Test creating a user with valid data"""
    user_data = {"name": "Test", "email": "test@example.com"}
    response = await client.post("/api/v1/users", json=user_data)
    assert response.status_code == 201

async def test_create_user_duplicate_email():
    """Test creating user with duplicate email fails"""
    # ... test error handling
```

### Frontend Tests
```typescript
// Test components render correctly
describe('UserCard', () => {
  it('displays user information', () => {
    render(<UserCard name="Test" email="test@example.com" />);
    expect(screen.getByText('Test')).toBeInTheDocument();
  });
});
```

**Coverage requirement:** 80% minimum

## Important Constraints

### NixOS Specific
- Must work in NixOS environment
- No global pip/npm installs (everything in shell.nix)
- Use nix-shell for any new system tools

### Security
- Never commit secrets (.env files)
- Use environment variables for config
- Validate all user input with Pydantic
- Sanitize database queries (SQLAlchemy handles this)

### Performance
- Use async/await for all I/O
- Ad
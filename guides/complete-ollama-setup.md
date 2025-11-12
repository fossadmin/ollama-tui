# Complete NixOS Ollama Setup with OpenCode + Custom CLI

All-in-one configuration with example files for NixOS + direnv workflows.

## Part 1: Complete NixOS Configuration

### `/etc/nixos/configuration.nix`

```nix
{ config, pkgs, ... }:

{
  # Enable Ollama service
  services.ollama = {
    enable = true;
    acceleration = "cuda"; # or "rocm" for AMD, or null for CPU
    listenAddress = "127.0.0.1:11434";
  };

  # Enable Open WebUI (optional)
  services.open-webui = {
    enable = true;
    port = 8080;
    environment = {
      OLLAMA_BASE_URL = "http://127.0.0.1:11434";
      WEBUI_AUTH = "True";
    };
  };

  # Enable direnv
  programs.direnv = {
    enable = true;
    nix-direnv.enable = true;
  };

  # System packages
  environment.systemPackages = with pkgs; [
    # AI Tools
    opencode
    
    # Development tools
    git
    ripgrep
    curl
    jq
    
    # Python for custom CLI
    python311
    python311Packages.pip
    
    # Editors
    vim
    neovim
  ];

  # Background RAG indexer service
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

Apply with:
```bash
sudo nixos-rebuild switch
```

## Part 2: Custom Ollama CLI Setup

### `~/ollama-cli/shell.nix`

```nix
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  name = "ollama-cli-env";
  
  buildInputs = with pkgs; [
    python311
    python311Packages.pip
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
    
    git
    ripgrep
    poppler_utils
    pandoc
  ];
  
  shellHook = ''
    mkdir -p scripts storage logs
    export PYTHONPATH="${pkgs.python311}/lib/python3.11/site-packages:$PYTHONPATH"
    export OLLAMA_HOST="http://127.0.0.1:11434"
    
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
    "similarity_threshold": 0.7
  }
}
EOF
      echo "Created default config at ~/.ollama-cli/config.json"
    fi
    
    echo "Ollama CLI environment loaded"
    echo "Available commands: ollama-code, ollama-index"
  '';
  
  OLLAMA_HOST = "http://127.0.0.1:11434";
}
```

### `~/ollama-cli/.envrc`

```bash
use nix
```

Then:
```bash
cd ~/ollama-cli
direnv allow
```

## Part 3: OpenCode Configuration

### `~/.opencode/config.json`

```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2",
    "options": {
      "temperature": 0.7,
      "top_p": 0.9,
      "num_ctx": 4096
    }
  },
  "editor": "vim",
  "theme": "dark",
  "auto_approve": false,
  "max_iterations": 10,
  "context_files": [
    "shell.nix",
    "flake.nix",
    ".envrc",
    "AGENTS.md",
    "OLLAMA.md"
  ]
}
```

### Alternative Configs for Different Use Cases

**Fast Development (`~/.opencode/config-fast.json`):**
```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2:7b-q4_0",
    "options": {
      "temperature": 0.5,
      "num_ctx": 2048
    }
  },
  "auto_approve": true,
  "theme": "dark"
}
```

**Code-Focused (`~/.opencode/config-code.json`):**
```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "codellama",
    "options": {
      "temperature": 0.3,
      "top_p": 0.95,
      "num_ctx": 8192
    }
  },
  "editor": "nvim",
  "auto_approve": false
}
```

**High Quality (`~/.opencode/config-quality.json`):**
```json
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2:70b",
    "options": {
      "temperature": 0.8,
      "top_p": 0.95,
      "num_ctx": 8192,
      "num_predict": 4096
    }
  },
  "auto_approve": false,
  "max_iterations": 15
}
```

## Part 4: Example OLLAMA.md Files

### Example 1: NixOS Web Application Project (For Beginners)

**`~/projects/webapp/OLLAMA.md`:**

```markdown
# Ollama Memory - Web Application Project

## About Me
I'm new to coding and learning web development. Please:
- Explain concepts in simple terms
- Include comments in all code
- Break down complex tasks into steps
- Suggest learning resources when relevant

## Project Overview
A full-stack web application for task management. This is my learning project to understand how web apps work.

## Development Environment
- **OS**: NixOS with flakes enabled
- **Package Management**: direnv + nix-shell for reproducible dev environments
  - What this means: All my tools are automatically available when I enter the project folder
- **Shell**: Located in `shell.nix` (this file lists all the tools I need)
- **Environment**: Automatically loaded via `.envrc` (tells direnv to load shell.nix)

## Tech Stack
- **Frontend**: React 18 + TypeScript + Vite
  - React: JavaScript library for building user interfaces
  - TypeScript: JavaScript with type checking (catches errors early)
  - Vite: Fast build tool that makes development faster
  
- **Backend**: FastAPI + SQLAlchemy 2.0
  - FastAPI: Python framework for building APIs (how frontend talks to backend)
  - SQLAlchemy: Tool for working with databases in Python
  
- **Database**: PostgreSQL 15
  - PostgreSQL: Database system that stores our data
  
- **Cache**: Redis 7
  - Redis: Fast in-memory storage for temporary data
  
- **Container**: Docker with NixOS base images
  - Docker: Packages everything so it runs the same everywhere

## NixOS Development Setup
```nix
# shell.nix structure (this file defines our development environment)
- Python 3.11 with FastAPI, SQLAlchemy (backend tools)
- Node.js 20 with pnpm (frontend tools)
- PostgreSQL client tools (to work with database)
- Redis client tools (to work with cache)
- Development utilities (watchexec, entr) (auto-reload when code changes)
```

## Directory Structure
```
.
├── shell.nix           # Lists all development tools we need
├── flake.nix          # NixOS package manager config (optional but recommended)
├── .envrc             # Tells direnv to load shell.nix automatically
├── frontend/          # React application (user interface)
│   ├── src/           # Source code for frontend
│   ├── package.json   # Lists JavaScript packages we need
│   └── vite.config.ts # Vite build tool configuration
├── backend/           # FastAPI application (server code)
│   ├── app/           # Main application code
│   ├── alembic/       # Database migrations (how we update database structure)
│   └── pyproject.toml # Lists Python packages we need
├── docker/            # Docker configurations
└── docs/              # Documentation
```

## Coding Standards

### Python (Backend) - For Beginners
```python
# ALWAYS include type hints - they help catch errors
def add_user(name: str, email: str) -> int:
    """
    Add a new user to the database.
    
    Args:
        name: The user's full name
        email: The user's email address
    
    Returns:
        The new user's ID number
    """
    # Implementation here
    pass

# Use descriptive variable names
user_count = 10  # Good - clear what this is
x = 10  # Bad - not clear

# Always handle errors
try:
    result = do_something()
except Exception as error:
    print(f"Something went wrong: {error}")
```

**Python Guidelines:**
- Follow PEP 8 style guide (Python's official style rules)
- Use type hints for all functions (helps catch bugs)
- Use async/await for all I/O operations (makes code faster)
- SQLAlchemy 2.0 style (not the old legacy style)
- Pydantic v2 for data validation (checks data is correct format)
- Test with pytest + pytest-asyncio (automated testing)

### TypeScript (Frontend) - For Beginners
```typescript
// ALWAYS specify types - helps prevent bugs
interface User {
  id: number;           // User's unique ID
  name: string;         // User's name
  email: string;        // User's email
}

// Use descriptive function names
function createNewUser(name: string, email: string): User {
  // Implementation here
}

// Add comments for complex logic
// Calculate total price including tax
const totalPrice = basePrice * (1 + taxRate);
```

**TypeScript Guidelines:**
- Strict TypeScript mode enabled (catches more errors)
- Functional components with hooks only (modern React style)
- Use Zustand for state management (simpler than Redux)
- TanStack Query for server state (handles API calls)
- Tailwind CSS for styling (utility-first CSS)
- Vitest for testing (fast test runner)

### Nix - For Beginners
```nix
# Nix is declarative - you describe what you want, not how to get it
{ pkgs ? import <nixpkgs> {} }:  # Import package repository

pkgs.mkShell {
  # List packages we need
  buildInputs = with pkgs; [
    python311     # Python version 3.11
    nodejs        # JavaScript runtime
    postgresql    # Database
  ];
  
  # Commands to run when entering this environment
  shellHook = ''
    echo "Development environment loaded!"
  '';
}
```

**Nix Guidelines:**
- Pin all dependencies with exact versions (ensures reproducibility)
- Use overlays for custom packages (advanced - don't worry about this yet)
- Document all derivations (explain what each part does)
- Keep shell.nix and flake.nix in sync

## Development Workflow
```bash
# Step 1: Enter the project directory
cd ~/projects/webapp

# Step 2: Environment loads automatically (thanks to direnv!)
# You'll see: "direnv: loading ~/projects/webapp/.envrc"

# Step 3: Start the database and cache
docker-compose up -d postgres redis

# Step 4: Apply database migrations (update database structure)
alembic upgrade head

# Step 5: Start the backend server (Python API)
uvicorn app.main:app --reload
# --reload means it restarts when you change code

# Step 6: In a new terminal, start the frontend
cd frontend
pnpm dev
# This starts the React development server
```

## Important Context

### Authentication
```python
# How login works in this app:
# 1. User sends username + password
# 2. Server checks if correct
# 3. Server sends back a JWT token
# 4. Browser stores token in a cookie
# 5. Browser sends token with every request

# Token details:
- JWT tokens stored in httpOnly cookies (more secure)
- Access token: expires after 15 minutes (short-lived for security)
- Refresh token: expires after 7 days (used to get new access token)
- Token refresh endpoint: `/api/v1/auth/refresh` (gets new access token)
```

### API Design
```
# How our API is organized:

/api/v1/               # All endpoints start with this
├── /users             # User-related endpoints
│   ├── GET  /users          # List all users
│   ├── POST /users          # Create new user
│   ├── GET  /users/:id      # Get specific user
│   └── PUT  /users/:id      # Update user
├── /tasks             # Task-related endpoints
└── /auth              # Authentication endpoints
    ├── POST /auth/login     # Log in
    ├── POST /auth/logout    # Log out
    └── POST /auth/refresh   # Refresh token
```

**API Conventions:**
- RESTful design (standard way to structure APIs)
- Proper HTTP status codes:
  - 200: Success
  - 201: Created something new
  - 400: Bad request (user error)
  - 401: Unauthorized (not logged in)
  - 404: Not found
  - 500: Server error
- Pagination: `?page=1&limit=20` (show 20 items per page)
- Filtering: Query parameters like `?status=active`
- Sorting: `?sort_by=created_at&order=desc` (newest first)

### Database
```bash
# Database migrations - how we update the database structure

# When you change a model (data structure), you need to:

# Step 1: Auto-generate a migration
alembic revision --autogenerate -m "add user email field"
# This creates a file in backend/alembic/versions/

# Step 2: Review the migration file
# IMPORTANT: Always check what it generated!
# Sometimes auto-generate makes mistakes

# Step 3: Apply the migration
alembic upgrade head
# This actually changes the database

# Step 4: If something goes wrong, you can undo
alembic downgrade -1  # Go back one migration
```

**Database Best Practices:**
- Always create migrations for schema changes
- Never edit the database directly
- Test migrations on development database first
- Keep migrations small and focused

### Environment Variables
```bash
# How we handle configuration and secrets

# Development: .env.development (checked into git, no secrets)
DATABASE_URL=postgresql://localhost/myapp_dev
DEBUG=true
LOG_LEVEL=debug

# Production: .env.production.example (template only, real values elsewhere)
DATABASE_URL=<use-agenix-secret>
DEBUG=false
LOG_LEVEL=info

# Secrets: Use NixOS secrets management (agenix or sops-nix)
# NEVER commit real passwords or API keys to git!
```

**Load Order:** System > .env.production > .env.development

## Deployment
```bash
# How we deploy this app:

# Step 1: Build container with Nix
nix build .#dockerImage
# This creates a Docker image with everything needed

# Step 2: Deploy to NixOS server via nixops
# nixops is a tool for deploying to NixOS servers

# Step 3: Configuration in deployment.nix
# This file describes how to set up the server

# Step 4: Secrets managed with agenix
# agenix encrypts secrets so they're safe in git

# Step 5: Automatic rollback on failure
# If deployment fails, automatically goes back to previous version
```

## Common Commands
```bash
# Development commands (what you'll use daily):

# Enter development environment
nix-shell              # Manual entry
# OR just cd into directory (with direnv)

# Update all dependencies
nix flake update       # Updates all packages to latest versions

# Build the project
nix build             # Creates a build in ./result/

# Backend commands:
pytest                # Run all tests
alembic upgrade head  # Apply database migrations
uvicorn app.main:app --reload  # Start dev server

# Frontend commands:
pnpm install          # Install JavaScript packages
pnpm dev             # Start development server
pnpm build           # Build for production
pnpm test            # Run tests

# Database commands:
psql $DATABASE_URL   # Connect to database (opens SQL prompt)
alembic revision --autogenerate  # Create new migration
alembic history      # See all migrations
alembic current      # See current migration

# Docker commands:
docker-compose up -d  # Start services in background
docker-compose logs -f postgres  # View database logs
docker-compose down   # Stop all services
```

## Known Issues and Solutions

### WebSocket connections may timeout after 5 minutes
**Problem**: Real-time features stop working after a while
**Solution**: Use heartbeat (send ping every 30 seconds)
**Code example**:
```javascript
// In frontend code
setInterval(() => {
  websocket.send('ping');
}, 30000); // Every 30 seconds
```

### Large file uploads need nginx configuration for >10MB
**Problem**: Uploads over 10MB fail
**Solution**: Update nginx config:
```nginx
client_max_body_size 50M;  # Allow up to 50MB
```

### PostgreSQL full-text search requires specific indices
**Problem**: Searching text in database is slow
**Solution**: Add GIN index:
```sql
CREATE INDEX idx_posts_search ON posts USING GIN(to_tsvector('english', content));
```

### Redis persistence needs to be enabled in production
**Problem**: Cache data lost on restart
**Solution**: Enable RDB snapshots in redis.conf:
```
save 900 1      # Save after 900 seconds if 1 key changed
save 300 10     # Save after 300 seconds if 10 keys changed
```

## Testing Requirements

### What to test:
1. **Unit tests**: Test individual functions
2. **Integration tests**: Test API endpoints work correctly
3. **E2E tests**: Test full user workflows (login → create task → logout)

### Testing commands:
```bash
# Backend tests
pytest                           # Run all tests
pytest -v                       # Verbose output (shows each test)
pytest --cov                    # Show code coverage
pytest tests/test_users.py      # Run specific test file

# Frontend tests
pnpm test                       # Run all tests
pnpm test --coverage           # Show code coverage
pnpm test Header.test.tsx      # Run specific test
```

### Coverage Requirements:
- Minimum 80% code coverage
- All critical paths must be tested
- Test both success and error cases

## Code Review Checklist
Before submitting code, check:
- [ ] Type hints on all Python functions
- [ ] TypeScript types on all frontend functions
- [ ] Error handling for all external calls (APIs, database, etc.)
- [ ] Database queries use proper indexes (for speed)
- [ ] Frontend components are properly typed
- [ ] Tests added for new features
- [ ] Documentation updated (README, comments)
- [ ] Environment variables documented in .env.example
- [ ] Migration created if database schema changed
- [ ] No sensitive data (passwords, keys) in code
- [ ] Code has explanatory comments for complex parts

## Learning Resources

### For Python/FastAPI:
- FastAPI Tutorial: https://fastapi.tiangolo.com/tutorial/
- Python Type Hints: https://docs.python.org/3/library/typing.html
- SQLAlchemy 2.0: https://docs.sqlalchemy.org/

### For React/TypeScript:
- React Docs: https://react.dev/learn
- TypeScript Handbook: https://www.typescriptlang.org/docs/handbook/
- Tailwind CSS: https://tailwindcss.com/docs

### For NixOS:
- Nix Pills: https://nixos.org/guides/nix-pills/
- NixOS Manual: https://nixos.org/manual/nixos/stable/
- Zero to Nix: https://zero-to-nix.com/

## Questions to Ask AI Assistant

When working on this project, good questions to ask:
- "Explain how [specific function/component] works"
- "What's the best way to [specific task]?"
- "Can you add comments to this code explaining each part?"
- "What could go wrong with this approach?"
- "How do I test this feature?"
- "What's a simpler way to write this?"

Remember: There are no stupid questions! Always ask if something is unclear.
```

### Example 2: NixOS System Configuration (Learning NixOS)

```markdown
# Ollama Memory - Web Application Project

## Project Overview
A full-stack web application for task management built with modern NixOS development practices.

## Development Environment
- **OS**: NixOS with flakes enabled
- **Package Management**: direnv + nix-shell for reproducible dev environments
- **Shell**: Located in `shell.nix`
- **Environment**: Automatically loaded via `.envrc`

## Tech Stack
- **Frontend**: React 18 + TypeScript + Vite
- **Backend**: FastAPI + SQLAlchemy 2.0
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Container**: Docker with NixOS base images

## NixOS Development Setup
```nix
# shell.nix structure
- Python 3.11 with FastAPI, SQLAlchemy
- Node.js 20 with pnpm
- PostgreSQL client tools
- Redis client tools
- Development utilities (watchexec, entr)
```

## Directory Structure
```
.
├── shell.nix           # Development environment
├── flake.nix          # Nix flake (if using flakes)
├── .envrc             # direnv configuration
├── frontend/          # React application
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── backend/           # FastAPI application
│   ├── app/
│   ├── alembic/       # Database migrations
│   └── pyproject.toml
├── docker/            # Docker configurations
└── docs/              # Documentation
```

## Coding Standards

### Python (Backend)
- Follow PEP 8 style guide
- Use type hints for all functions
- Async/await for all I/O operations
- SQLAlchemy 2.0 style (not legacy)
- Pydantic v2 for data validation
- Test with pytest + pytest-asyncio

### TypeScript (Frontend)
- Strict TypeScript mode enabled
- Functional components with hooks only
- Use Zustand for state management
- TanStack Query for server state
- Tailwind CSS for styling
- Vitest for testing

### Nix
- Pin all dependencies with exact versions
- Use overlays for custom packages
- Document all derivations
- Keep shell.nix and flake.nix in sync

## Development Workflow
1. Enter dev environment: `cd project && direnv allow` (automatic with direnv)
2. Start database: `docker-compose up -d postgres redis`
3. Run migrations: `alembic upgrade head`
4. Start backend: `uvicorn app.main:app --reload`
5. Start frontend: `cd frontend && pnpm dev`

## Important Context

### Authentication
- JWT tokens stored in httpOnly cookies
- Access token: 15 minutes expiry
- Refresh token: 7 days expiry
- Token refresh endpoint: `/api/v1/auth/refresh`

### API Design
- All endpoints prefixed with `/api/v1/`
- RESTful conventions
- Use proper HTTP status codes
- Pagination: `?page=1&limit=20`
- Filtering: Query parameters
- Sorting: `?sort_by=created_at&order=desc`

### Database
- Migrations in `backend/alembic/versions/`
- Always create migration for schema changes
- Use `alembic revision --autogenerate -m "description"`
- Review auto-generated migrations before applying

### Environment Variables
- Development: `.env.development` (checked in, no secrets)
- Production: `.env.production.example` (template only)
- Secrets: Use NixOS secrets management (agenix/sops-nix)
- Load order: System > .env.production > .env.development

## Deployment
- Container built with Nix: `nix build .#dockerImage`
- Deployed to NixOS server via nixops
- Configuration in `deployment.nix`
- Secrets managed with agenix
- Automatic rollback on failure

## Common Commands
```bash
# Development
nix-shell              # Enter dev environment (or use direnv)
nix flake update       # Update dependencies
nix build             # Build the project

# Backend
pytest                # Run tests
alembic upgrade head  # Apply migrations
uvicorn app.main:app --reload  # Dev server

# Frontend
pnpm install          # Install dependencies
pnpm dev             # Dev server
pnpm build           # Production build
pnpm test            # Run tests

# Database
psql $DATABASE_URL   # Connect to database
alembic revision --autogenerate  # Create migration
```

## Known Issues
- WebSocket connections may timeout after 5 minutes (use heartbeat)
- Large file uploads need nginx configuration for >10MB
- PostgreSQL full-text search requires specific indices
- Redis persistence needs to be enabled in production

## Testing Requirements
- Unit tests for all business logic
- Integration tests for API endpoints
- E2E tests for critical user flows
- Minimum 80% code coverage
- All tests must pass before merge

## Code Review Checklist
- [ ] Type hints on all Python functions
- [ ] Error handling for all external calls
- [ ] Database queries use proper indexes
- [ ] Frontend components are properly typed
- [ ] Tests added for new features
- [ ] Documentation updated
- [ ] Environment variables documented
- [ ] Migration created if schema changed
```

### Example 2: NixOS System Configuration Project

**`~/projects/nixos-config/OLLAMA.md`:**

```markdown
# Ollama Memory - NixOS System Configuration

## Project Overview
Personal NixOS system configuration managed as a git repository with flakes.

## Development Environment
- **OS**: NixOS 24.05
- **Flakes**: Enabled
- **Home Manager**: Integrated
- **Secrets**: agenix for encryption

## Repository Structure
```
.
├── flake.nix              # Main flake configuration
├── flake.lock            # Locked dependencies
├── hosts/                # Per-host configurations
│   ├── desktop/
│   │   ├── configuration.nix
│   │   └── hardware-configuration.nix
│   └── laptop/
│       ├── configuration.nix
│       └── hardware-configuration.nix
├── modules/              # Reusable NixOS modules
│   ├── common.nix
│   ├── desktop.nix
│   ├── development.nix
│   └── services/
├── home/                 # Home Manager configurations
│   ├── common.nix
│   └── programs/
├── pkgs/                 # Custom packages
└── secrets/              # agenix encrypted secrets
```

## Coding Standards for Nix

### General Rules
- Use `lib.mkOption` for all module options
- Provide descriptions for all options
- Use types from `lib.types`
- Prefer explicit imports over `with pkgs;`
- Keep lines under 100 characters
- Use nixpkgs-fmt for formatting

### Module Structure
```nix
{ config, lib, pkgs, ... }:

with lib;

{
  options = {
    # Define options here
  };

  config = mkIf config.enable {
    # Implementation here
  };
}
```

### Naming Conventions
- Module options: camelCase (e.g., `enableService`)
- File names: kebab-case (e.g., `my-module.nix`)
- Package names: kebab-case (e.g., `my-package`)
- Derivation attributes: camelCase

## Common Patterns

### Creating a Service Module
```nix
{ config, lib, pkgs, ... }:

with lib;

let
  cfg = config.services.myservice;
in {
  options.services.myservice = {
    enable = mkEnableOption "My Service";
    
    port = mkOption {
      type = types.port;
      default = 8080;
      description = "Port to listen on";
    };
  };

  config = mkIf cfg.enable {
    systemd.services.myservice = {
      # Service configuration
    };
  };
}
```

### Using Home Manager
```nix
{ config, pkgs, ... }:

{
  programs.git = {
    enable = true;
    userName = "Your Name";
    userEmail = "you@example.com";
    extraConfig = {
      init.defaultBranch = "main";
    };
  };
}
```

## Workflow

### Making Changes
1. Edit configuration files
2. Check syntax: `nix flake check`
3. Build without activation: `nixos-rebuild build --flake .`
4. Test: `nixos-rebuild test --flake .` (temporary)
5. Apply: `sudo nixos-rebuild switch --flake .`
6. Commit changes: `git commit -am "description"`

### Adding New Software
- System-wide: Add to `environment.systemPackages`
- User-level: Add to Home Manager
- Custom package: Create in `pkgs/` directory

### Managing Secrets
```bash
# Add new secret
agenix -e secrets/mysecret.age

# Use in configuration
age.secrets.mysecret.file = ./secrets/mysecret.age;
```

## Important Notes

### Flake Inputs
- nixpkgs: Main package repository
- home-manager: User environment management
- agenix: Secret encryption
- Update: `nix flake update`
- Update specific input: `nix flake lock --update-input nixpkgs`

### Testing Changes
- Always test in VM first for major changes
- Use `nixos-rebuild build-vm --flake .`
- Keep generations for easy rollback
- Document breaking changes

### Performance
- Use binary cache: `nix.settings.substituters`
- Enable flakes: `nix.settings.experimental-features`
- Garbage collect regularly: `nix-collect-garbage -d`

## Common Commands
```bash
# Rebuild system
sudo nixos-rebuild switch --flake .

# Update flake inputs
nix flake update

# Build specific host
nixos-rebuild switch --flake .#hostname

# Test in VM
nixos-rebuild build-vm --flake .

# Check flake
nix flake check

# Show generations
nixos-rebuild list-generations

# Rollback
sudo nixos-rebuild switch --rollback

# Garbage collection
nix-collect-garbage -d
sudo nix-collect-garbage -d  # System-wide
```

## Installed Tools
- Editors: neovim, vscode
- Shell: zsh with oh-my-zsh
- Terminal: kitty
- Development: direnv, git, docker
- AI: ollama, opencode
```

### Example 3: Python CLI Tool Project

**`~/projects/cli-tool/OLLAMA.md`:**

```markdown
# Ollama Memory - Python CLI Tool

## Project Overview
A command-line tool for data processing built with Python and packaged with Nix.

## Development Environment
- **NixOS**: Using shell.nix for reproducible environment
- **direnv**: Automatic environment loading
- **Python**: 3.11 with Poetry for dependency management

## Tech Stack
- Python 3.11
- Click for CLI interface
- Rich for terminal output
- Pydantic for data validation
- SQLite for local database

## shell.nix Configuration
```nix
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    python311
    poetry
    sqlite
  ];
  
  shellHook = ''
    export PROJECT_ROOT=$(pwd)
    poetry install
  '';
}
```

## Coding Standards
- Type hints required for all functions
- Docstrings in Google style
- Use pathlib instead of os.path
- Error handling with custom exceptions
- Click for all CLI commands
- Rich for pretty terminal output

## Testing
- pytest for all tests
- pytest-cov for coverage (minimum 80%)
- Use fixtures for common setup
- Mock external dependencies

## Project Structure
```
.
├── shell.nix
├── .envrc
├── pyproject.toml
├── src/
│   └── mytool/
│       ├── __init__.py
│       ├── cli.py
│       ├── core.py
│       └── utils.py
└── tests/
    └── test_core.py
```
```

## Part 5: Example AGENTS.md Files for OpenCode

### Example 1: Web Application AGENTS.md

**`~/projects/webapp/AGENTS.md`:**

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
- Add database indexes for frequently queried fields
- Use pagination for large result sets
- Cache expensive operations

## Questions to Ask AI Assistant

When working on this project, good questions to ask:
- "Explain how [specific function/component] works"
- "What's the best way to [specific task]?"
- "Can you add comments to this code explaining each part?"
- "What could go wrong with this approach?"
- "How do I test this feature?"
- "What's a simpler way to write this?"

Remember: There are no stupid questions! Always ask if something is unclear.
```

### Example 2: NixOS System Configuration

**`~/projects/nixos-config/AGENTS.md`:**

```markdown
# NixOS Configuration Project Context

## Overview
Personal NixOS system configuration with flakes and Home Manager.

## Structure
```
flake.nix           - Main flake configuration
hosts/              - Per-host configurations
modules/            - Reusable NixOS modules
home/              - Home Manager configs
pkgs/              - Custom packages
```

## Coding Style for Nix

### Module Format
```nix
{ config, lib, pkgs, ... }:

with lib;

{
  options = {
    # Use mkOption with types and descriptions
  };

  config = mkIf condition {
    # Configuration here
  };
}
```

### Preferences
- Explicit imports over `with pkgs;` in new code
- Use `lib.mkOption` for configurable options
- Always provide option descriptions
- Use proper types from `lib.types`
- Format with nixpkgs-fmt

## Development Workflow
1. Make changes to .nix files
2. Check: `nix flake check`
3. Build: `nixos-rebuild build --flake .`
4. Test: `nixos-rebuild test --flake .`
5. Apply: `sudo nixos-rebuild switch --flake .`

## Important Files
- `flake.nix` - Main entry point
- `modules/common.nix` - Shared configuration
- `modules/desktop.nix` - Desktop environment
- `home/common.nix` - Home Manager base

## When Adding Features
- Create module in `modules/` if reusable
- Add to appropriate host in `hosts/`
- Update flake.nix if adding new input
- Test on non-critical system first

## Common Patterns

### Service Module
Create in `modules/services/myservice.nix`:
- Use `mkEnableOption` for enable option
- Provide sensible defaults
- Add systemd service configuration
- Document all options

### Home Manager Program
Create in `home/programs/myprogram.nix`:
- Configure program declaratively
- Set environment variables if needed
- Add shell aliases if appropriate

## Testing Changes
- Use `build-vm` for major changes
- Keep multiple generations for rollback
- Test in user session before system-wide

## Constraints
- Must be reproducible (pin all versions)
- No impure environment variables
- Document breaking changes
- Update flake.lock regularly

## Current System
- Desktop: GNOME 45
- Shell: zsh
- Editor: neovim
- Terminal: kitty
```

### Example 3: Python Library

**`~/projects/py-library/AGENTS.md`:**

```markdown
# Python Library Project Context

## Overview
A Python library for data validation with Nix packaging.

## Environment
- NixOS development environment
- direnv for automatic activation
- Poetry for dependency management
- Python 3.11

## Structure
```
shell.nix       - Development environment
.envrc          - direnv configuration
pyproject.toml  - Poetry configuration
src/mylib/      - Library source code
tests/          - Test suite
```

## Development Setup
Environment automatically loads via direnv.
All dependencies in shell.nix and pyproject.toml.

## Coding Standards
- Type hints on all public functions
- Google-style docstrings
- Use pathlib for file operations
- Rich for terminal output
- Pydantic for data validation

## Testing
- pytest with coverage
- Fixtures in conftest.py
- Mock external dependencies
- Aim for 90%+ coverage

## Key Files
- `src/mylib/__init__.py` - Public API
- `src/mylib/core.py` - Core functionality
- `tests/test_core.py` - Main tests

## When Adding Features
1. Write tests first (TDD)
2. Implement feature
3. Add type hints
4. Write docstring
5. Update README if public API changed

## NixOS Considerations
- Add new Python deps to shell.nix
- Use nix-shell for system dependencies
- Don't suggest pip install globally
- Document any new system packages needed

## Constraints
- Must work in NixOS environment
- Type checking must pass (mypy)
- All tests must pass
- Docstrings required for public API
```

## Part 6: Quick Start Workflow

### Initial Setup

```bash
# 1. Apply NixOS configuration
sudo nixos-rebuild switch

# 2. Setup custom Ollama CLI
cd ~/ollama-cli
direnv allow

# 3. Configure OpenCode
mkdir -p ~/.opencode
cat > ~/.opencode/config.json << 'EOF'
{
  "provider": "ollama",
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "model": "llama3.2"
  }
}
EOF

# 4. Pull models
ollama pull llama3.2
ollama pull codellama

# 5. Start using!
cd ~/projects/myproject
opencode  # Use OpenCode
# or
ollama-code  # Use custom CLI
```

### Per-Project Setup

```bash
# Create new project
mkdir ~/projects/newproject
cd ~/projects/newproject

# Create shell.nix for direnv
cat > shell.nix << 'EOF'
{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    # Add your dependencies here
  ];
}
EOF

# Create .envrc
echo "use nix" > .envrc
direnv allow

# Create OLLAMA.md for custom CLI memory
cat > OLLAMA.md << 'EOF'
# Ollama Memory

## Project: New Project
Tech stack: [Your stack here]
EOF

# Create AGENTS.md for OpenCode
cat > AGENTS.md << 'EOF'
# Project Context

## Overview
[Your project description]

## Tech Stack
[Your technologies]
EOF

# Start coding!
opencode
```

## Part 7: Usage Cheatsheet

### OpenCode Commands
```bash
opencode                              # Start interactive
opencode --config ~/.opencode/config-fast.json  # Use specific config
opencode --prompt "Add tests"         # With prompt
```

### Custom CLI Commands
```bash
ollama-code                          # Interactive with OLLAMA.md
ollama-code --rag-dir .              # With RAG
ollama-code -m "question"            # Single query
ollama-code --memory-file OTHER.md   # Different memory file
```

### Inside Sessions
```
/memory add [text]    # Add to memory (custom CLI)
/model codellama      # Switch model
/help                 # Show commands
```

This complete setup gives you:
- ✅ NixOS declarative configuration
- ✅ OpenCode for interactive coding
- ✅ Custom CLI for RAG and memory
- ✅ direnv for reproducible environments
- ✅ Example configs for common scenarios
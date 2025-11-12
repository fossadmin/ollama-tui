final: prev: {

  # Ollama TUI package
  ollama-tui = final.callPackage ../packages/ollama-tui.nix {};

  # Ollama CLI package
  ollama-cli = final.callPackage ../packages/ollama-cli.nix {};

  # Python environment with Ollama tools
  python3WithOllama = final.python3.withPackages (ps: with ps; [
    textual
    rich
    ollama
    chromadb
    pytest
  ]);

  # Development shell for Ollama projects
  ollama-dev-shell = final.callPackage ../shell.nix {};
}
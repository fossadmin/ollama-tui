{
  pkgs ? import <nixpkgs> { },
}:

let
  python-packages =
    python-env: with python-env; [
      textual
      rich
      ollama
      chromadb
      pytest
    ];

  python-env = pkgs.python3.withPackages python-packages;

in
pkgs.mkShell {
  # Tools for development
  packages = [
    python-env
    pkgs.uv
    pkgs.ruff
    pkgs.statix
    pkgs.prettier
    pkgs.nodePackages.markdownlint-cli2
    pkgs.bat
  ];

  # Set environment variables
  shellHook = ''
    export PYTHONPATH="$PWD"
    echo "Nix development environment loaded."
    echo "Python environment with textual, ollama, and chromadb is active."
  '';
}

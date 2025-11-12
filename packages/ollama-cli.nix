{ lib, python3Packages, makeWrapper }:

python3Packages.buildPythonApplication rec {
  pname = "ollama-cli";
  version = "0.1.0";

  # For now, this is a placeholder since we don't have a separate CLI script
  # In a real implementation, this would build the CLI tools
  src = builtins.path {
    path = ./../..;
    name = "ollama-cli-src";
  };

  nativeBuildInputs = [ makeWrapper ];

  propagatedBuildInputs = with python3Packages; [
    ollama
    chromadb
  ];

  # Placeholder build - in reality this would build actual CLI scripts
  installPhase = ''
    mkdir -p $out/bin
    # Placeholder for actual CLI implementation
    echo "#!/bin/sh
    echo 'Ollama CLI tools - placeholder implementation'
    echo 'Use nix develop for full development environment'
    " > $out/bin/ollama-code
    chmod +x $out/bin/ollama-code
  '';

  meta = with lib; {
    description = "Ollama CLI tools with RAG capabilities";
    homepage = "https://github.com/your-repo/ollama-nixos-setup";
    license = licenses.mit;
    maintainers = [ ];
    platforms = platforms.all;
  };
}
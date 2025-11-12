{ lib, python3Packages, fetchFromGitHub }:

python3Packages.buildPythonApplication rec {
  pname = "ollama-tui";
  version = "0.1.0";

  src = ./../../ollama-tui.py;

  propagatedBuildInputs = with python3Packages; [
    textual
    rich
    ollama
    chromadb
  ];

  # Since we're using a single file, we need to handle it differently
  format = "other";

  installPhase = ''
    mkdir -p $out/bin
    cp ${src} $out/bin/ollama-tui
    chmod +x $out/bin/ollama-tui
  '';

  meta = with lib; {
    description = "Modern terminal interface for Ollama with RAG and Memory";
    homepage = "https://github.com/your-repo/ollama-nixos-setup";
    license = licenses.mit;
    maintainers = [ ];
    platforms = platforms.all;
  };
}
{ config, lib, pkgs, ... }:

with lib;

let
  cfg = config.programs.ollama-cli;
in
{
  options.programs.ollama-cli = {
    enable = mkEnableOption "Ollama CLI tools";

    package = mkOption {
      type = types.package;
      default = pkgs.ollama;
      description = "The Ollama package to use.";
    };

    enableTUI = mkOption {
      type = types.bool;
      default = true;
      description = "Install the Ollama TUI.";
    };

    enableScripts = mkOption {
      type = types.bool;
      default = true;
      description = "Install convenience scripts.";
    };

    configDir = mkOption {
      type = types.str;
      default = "${config.home.homeDirectory}/.ollama-cli";
      description = "Directory for Ollama CLI configuration and data.";
    };
  };

  config = mkIf cfg.enable {
    # Install packages
    home.packages = with pkgs; [
      cfg.package
      # Additional CLI tools would be added here
    ] ++ (optionals cfg.enableTUI [
      # TUI package would be added here
    ]);

    # Create convenience scripts
    home.file = mkIf cfg.enableScripts {
      ".local/bin/ollama-tui" = {
        executable = true;
        text = ''
          #!/bin/sh
          # Wrapper script for Ollama TUI
          exec ${pkgs.python3}/bin/python3 ${./../../ollama-tui.py} "$@"
        '';
      };

      ".local/bin/ollama-code" = {
        executable = true;
        text = ''
          #!/bin/sh
          # Wrapper script for Ollama CLI with RAG
          # Note: This would need the actual CLI script
          echo "Ollama CLI not yet packaged. Use nix develop to access development version."
        '';
      };
    };

    # Create config directory
    home.file."${cfg.configDir}/.keep" = {
      text = "";
    };

    # Set environment variables
    home.sessionVariables = {
      OLLAMA_CONFIG = cfg.configDir;
    };
  };
}
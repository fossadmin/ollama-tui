{ config, lib, pkgs, ... }:

with lib;

let
  cfg = config.services.ollama;
in
{
  options.services.ollama = {
    enable = mkEnableOption "Ollama AI model service";

    package = mkOption {
      type = types.package;
      default = pkgs.ollama;
      description = "The Ollama package to use.";
    };

    acceleration = mkOption {
      type = types.nullOr (types.enum [ "cuda" "rocm" "cpu" ]);
      default = null;
      description = "Acceleration to use for Ollama. null for CPU, 'cuda' for NVIDIA, 'rocm' for AMD.";
    };

    listenAddress = mkOption {
      type = types.str;
      default = "127.0.0.1:11434";
      description = "Address and port to listen on.";
    };

    models = mkOption {
      type = types.listOf types.str;
      default = [];
      description = "List of models to pull on startup.";
    };

    openFirewall = mkOption {
      type = types.bool;
      default = false;
      description = "Whether to open the firewall for Ollama.";
    };
  };

  config = mkIf cfg.enable {
    # Enable Ollama service
    services.ollama = {
      inherit (cfg) package listenAddress models;
      acceleration = if cfg.acceleration == "cpu" then null else cfg.acceleration;
    };

    # Open firewall if requested
    networking.firewall.allowedTCPPorts = mkIf cfg.openFirewall (
      let
        port = builtins.elemAt (builtins.split ":" cfg.listenAddress) 2;
      in
      [ (builtins.fromJSON port) ]
    );

    # Pull models on startup if specified
    systemd.services.ollama-pull-models = mkIf (cfg.models != []) {
      description = "Pull Ollama models";
      wantedBy = [ "multi-user.target" ];
      after = [ "ollama.service" ];
      requires = [ "ollama.service" ];

      serviceConfig = {
        Type = "oneshot";
        User = "ollama";
        ExecStart = builtins.concatStringsSep "\n" (
          map (model: "${cfg.package}/bin/ollama pull ${model}") cfg.models
        );
        RemainAfterExit = true;
      };
    };
  };
}
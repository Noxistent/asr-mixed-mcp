{
  description = "Local ASR MCP server (faster-whisper) for OpenCode";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
      pkgsFor = system: import nixpkgs { inherit system; };
    in
    {
      overlays.default = final: prev:
        let
          pkg = self.packages.${prev.stdenv.hostPlatform.system}.default;
        in
        {
          asr-local = pkg;
          asr-local-server = pkg;
          asr-local-batch = pkg;
        };

      packages = forAllSystems (system:
        let
          pkgs = pkgsFor system;
          libPath = pkgs.lib.makeLibraryPath [
            pkgs.stdenv.cc.cc.lib
            pkgs.zlib
          ];
          src = pkgs.lib.fileset.toSource {
            root = ./.;
            fileset = pkgs.lib.fileset.unions [
              ./asr_core.py
              ./server.py
              ./asr_batch.py
            ];
          };
          mkWrapper = name: pyFile: pkgs.writeShellScriptBin name ''
            set -euo pipefail
            VENV="''${XDG_CACHE_HOME:-$HOME/.cache}/asr-local/venv"
            PYBIN="${pkgs.python312}/bin/python"
            DEPS=(faster-whisper==1.2.1 av==18.1.1 mcp==2.3.0)
            STAMP="$VENV/.stamp"
            WANT="$PYBIN|''${DEPS[*]}"
            export PATH="${pkgs.uv}/bin:${pkgs.ccache}/bin:${pkgs.python312}/bin:$PATH"
            export LD_LIBRARY_PATH="${libPath}''${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
            if [ ! -x "$VENV/bin/python" ] || [ "$(cat "$STAMP" 2>/dev/null)" != "$WANT" ]; then
              rm -rf "$VENV"
              mkdir -p "$(dirname "$VENV")"
              ${pkgs.uv}/bin/uv venv --python "$PYBIN" "$VENV"
              ${pkgs.uv}/bin/uv pip install --python "$VENV/bin/python" "''${DEPS[@]}"
              printf '%s\n' "$WANT" > "$STAMP"
            fi
            exec "$VENV/bin/python" "${src}/${pyFile}" "$@"
          '';
          server = mkWrapper "asr-local-server" "server.py";
          batch = mkWrapper "asr-local-batch" "asr_batch.py";
          asr-local = pkgs.symlinkJoin {
            name = "asr-local";
            paths = [ server batch ];
            meta.mainProgram = "asr-local-server";
          };
        in
        {
          default = asr-local;
          asr-local = asr-local;
        });

      apps = forAllSystems (system: {
        default = {
          type = "app";
          program = "${self.packages.${system}.default}/bin/asr-local-server";
        };
        server = {
          type = "app";
          program = "${self.packages.${system}.default}/bin/asr-local-server";
        };
        batch = {
          type = "app";
          program = "${self.packages.${system}.default}/bin/asr-local-batch";
        };
      });

      devShells = forAllSystems (system:
        let
          pkgs = pkgsFor system;
        in
        {
          default = pkgs.mkShell {
            packages = [ pkgs.uv pkgs.python312 ];
          };
        });
    };
}

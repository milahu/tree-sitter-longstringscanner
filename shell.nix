{
  pkgs ? import <nixpkgs> { }
}:

pkgs.mkShell {
  buildInputs = with pkgs; [
    tree-sitter
    (python3.withPackages (pp: with pp; [
      # tree-sitter
      (pp.callPackage ./nix/tree-sitter { })
    ]))
  ];
}

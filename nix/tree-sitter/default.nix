{
  lib,
  stdenv,
  buildPythonPackage,
  fetchPypi,
  fetchFromGitHub,
  pkgs,

  # build-system
  setuptools,
  pytestCheckHook,

  # tests
  tree-sitter-python,
  tree-sitter-rust,
  tree-sitter-html,
  tree-sitter-javascript,
  tree-sitter-json,
}:

buildPythonPackage rec {
  pname = "tree-sitter";
  version = "0.25.1";
  pyproject = true;

  src =
  if true then
  fetchFromGitHub {
    owner = "tree-sitter";
    repo = "py-tree-sitter";
    rev = "89a7e2a7eb744d722ace681fe24ba94fd0176c75";
    hash = "sha256-DyZJDY7ozyw7GPbO5Bl62wPcERiB06FtiwY17DeEYQU=";
    fetchSubmodules = true;
  }
  else
  fetchPypi {
    inherit pname version;
    hash = "sha256-zXYa0OTR/IiksbgIO64G1PlzrPb18pu/E+qWCcHeycE=";
  };

  # see https://github.com/tree-sitter/py-tree-sitter/issues/330#issuecomment-2629403946
  patches = lib.optionals (stdenv.hostPlatform.isAarch64 && stdenv.hostPlatform.isLinux) [
    ./segfault-patch.diff
  ];

  build-system = [ setuptools ];

  buildInputs = [
    pkgs.tree-sitter # not needed for the pypi release
  ];

  nativeCheckInputs = [
    pytestCheckHook
    tree-sitter-python
    tree-sitter-rust
    tree-sitter-html
    tree-sitter-javascript
    tree-sitter-json
  ];

  pythonImportsCheck = [ "tree_sitter" ];

  preCheck = ''
    # https://github.com/NixOS/nixpkgs/issues/255262#issuecomment-1721265871
    rm -r tree_sitter
  '';

  /*
  # FIXME better
  checkPhase = ''
    runHook preCheck
    pytest
    runHook postCheck
  '';
  */

  disabledTests = [
    # test fails in nix sandbox
    "test_dot_graphs"
  ];

  meta = {
    description = "Python bindings to the Tree-sitter parsing library";
    homepage = "https://github.com/tree-sitter/py-tree-sitter";
    changelog = "https://github.com/tree-sitter/py-tree-sitter/releases/tag/v${version}";
    license = lib.licenses.mit;
    maintainers = with lib.maintainers; [ fab ];
  };
}

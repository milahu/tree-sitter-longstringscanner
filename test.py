#!/usr/bin/env python3

import os
import sys
import re
import time
from ctypes import c_void_p, CDLL, PYFUNCTYPE, pythonapi, py_object, c_char_p
from typing import Optional, Tuple
import subprocess
import random

import tree_sitter



# helper functions to build and load a parser
# https://github.com/tree-sitter/py-tree-sitter/issues/327#issuecomment-3311599897

def build_tree_sitter_language(lib_path: str, source_path: str):
    if os.path.exists(lib_path):
        return
    if not os.path.exists(source_path):
        raise FileNotFoundError(source_path)
    args = ["tree-sitter", "generate", "--abi", str(tree_sitter.LANGUAGE_VERSION)]
    subprocess.run(args, cwd=source_path, check=True)
    # args = ["tree-sitter", "build"]
    args = ["tree-sitter", "build", "--debug"]
    subprocess.run(args, cwd=source_path, check=True)
    if not os.path.exists(lib_path):
        raise RuntimeError(f"failed to build {lib_path}")

def load_tree_sitter_language(lib_path: str, name: str = None):
    "load a tree-sitter language from its parser.so file"
    if name is None:
        name = os.path.basename(lib_path)
        name = re.sub(r"\.(so|dylib|dll)$", "", name)
    # note: there is no tree_sitter.__version__
    # https://github.com/tree-sitter/py-tree-sitter/issues/413
    # but maybe we can use tree_sitter.LANGUAGE_VERSION
    # to switch these branches without try/except blocks
    excs = []
    # Strategy A: the "traditional" constructor Language(lib_path, name)
    # if ? <= tree_sitter.LANGUAGE_VERSION <= ?:
    try:
        lang = tree_sitter.Language(lib_path, name)
        # print("load_tree_sitter_language: strategy A")
        return lang
    except Exception as exc:
        excs.append(exc)
    # Strategy B: some packaged languages expose a module like 'tree_sitter_<name>'
    # that exposes a function language() which returns a pointer/handle we can
    # pass to Language(...)
    # if ? <= tree_sitter.LANGUAGE_VERSION <= ?:
    try:
        module_name = f"tree_sitter_{name}"
        lang_mod = __import__(module_name)
        if hasattr(lang_mod, "language"):
            ptr = lang_mod.language()
            # In newer py-tree-sitter, Language(ptr) expects the raw pointer
            lang = tree_sitter.Language(ptr)
            # print("load_tree_sitter_language: strategy B")
            return lang
    except Exception as exc:
        excs.append(exc)
    # Strategy C: load the .so with ctypes and call the exported symbol
    # tree_sitter_<name>() to obtain a TSLanguage* pointer, then pass it into
    # Language(ptr).
    # if ? <= tree_sitter.LANGUAGE_VERSION:
    try:
        cdll = CDLL(os.path.abspath(lib_path))
        func_name = f"tree_sitter_{name}"
        if not hasattr(cdll, func_name):
            # sometimes grammar authors compile with an alternate exported name
            alt = func_name + "_language"
            if hasattr(cdll, alt):
                func_name = alt
        func = getattr(cdll, func_name)
        func.restype = c_void_p
        ptr = func()
        PyCapsule_New = PYFUNCTYPE(py_object, c_void_p, c_char_p, c_void_p)(("PyCapsule_New", pythonapi))
        ptr = PyCapsule_New(ptr, b"tree_sitter.Language", None)
        lang = tree_sitter.Language(ptr)
        # print("load_tree_sitter_language: strategy C")
        return lang
    except Exception as exc:
        excs.append(exc)
    raise RuntimeError(f"Failed to load tree-sitter language from {lib_path}: {excs}")

def create_tree_sitter_parser(language):
    excs = []
    try:
        parser = tree_sitter.Parser(language)
        return parser
    except Exception as exc:
        excs.append(exc)
    try:
        parser = tree_sitter.Parser()
        parser.set_language(language)
        return parser
    except Exception as exc:
        excs.append(exc)
    raise RuntimeError(f"Failed to create tree-sitter parser from {language}: {excs}")



# https://github.com/tree-sitter/py-tree-sitter/blob/master/examples/walk_tree.py
from tree_sitter import Language, Parser, Tree, Node
def print_tree(tree: Tree, source: bytes) -> None:
    cursor = tree.walk()
    visited_children = False
    depth = 0
    while True:
        if not visited_children:
            # yield cursor.node
            node = cursor.node
            node_source = source[node.start_byte:min(node.end_byte, (node.start_byte + 100))]
            print((depth * "  ") + node.type + ": " + repr(node_source))
            if cursor.goto_first_child():
                depth += 1
            else:
                visited_children = True
        elif cursor.goto_next_sibling():
            visited_children = False
        elif cursor.goto_parent():
            depth -= 1
        else:
            break

def main():
    build_tree_sitter_language("longstringscanner.so", ".")
    lang = load_tree_sitter_language("longstringscanner.so")
    parser = create_tree_sitter_parser(lang)

    """
    # debug
    src = b"10:" + (b"\x00" * 10) # this works
    src = b"10000:" + (b"\x00" * 10_000) # this works
    src = b"50000:" + (b"\x00" * 50_000) # this works
    src = b"100000:" + (b"\x00" * 100_000) # this works
    src = b"256000:" + (bytes(range(256)) * 1000) # this works
    src = b"100000:" + random.randbytes(100_000) # this breaks, but random bytes are non-deterministic
    src = b"100000:" + (random.randbytes(100) * 1000) # this breaks, but random bytes are non-deterministic
    src = b"100000:" + (random.randbytes(50) * 2000) # this breaks, but random bytes are non-deterministic
    src = b"100000:" + (random.randbytes(40) * 2500) # this works
    src = b"100000:" + (random.randbytes(20) * 5000) # this works
    src = b"100000:" + (random.randbytes(10) * 10_000) # this works
    """
    randbytes_50 = b'\xd8\xba\xa5A\xc6\xa6Z1m\x94\xc8\xe0"_\x83\xcd\xd7\xb1fY\xf6>Q6LH<,\x9d\xb1\x8f\xb4\xe8\xa2/NX\x19#,\xdbvp\xab\x19?\xfe\x11_\x9b'
    src = b"100000:" + (randbytes_50 * 2000) # this breaks
    # this breaks at len = 6000
    r"""
    STRING_VALUE 79: len = 6002, lexer->lookahead = \x5f
    STRING_VALUE 79: len = 6001, lexer->lookahead = \xff
    STRING_VALUE 78: len = 6000, lexer->eof(lexer) == true
    tree_sitter_longstringscanner_external_scanner_deserialize: len = 6000
    STRING_LENGTH_PREFIX 51: lexer->lookahead = \x3a
    tree_sitter_longstringscanner_external_scanner_deserialize: len = 100000
    STRING_LENGTH_PREFIX 51: lexer->lookahead = \xff
    """

    # this fails because tree-sitter tries to decode utf8 text
    # but the input is invalid utf8
    # tree = parser.parse(src)
    # fix: set encoding=None
    # NOTE this requires https://github.com/tree-sitter/py-tree-sitter/pull/415
    tree = parser.parse(src, encoding=None)

    r"""
    def source_cb(pos, _):
        sys.stdout.flush()
        print(f"source_cb: pos={pos}")
        sys.stdout.flush()
        return None if pos > 0 else src
    tree = parser.parse(source_cb, encoding=None)
    """

    print_tree(tree, src)

if __name__ == "__main__":
    main()

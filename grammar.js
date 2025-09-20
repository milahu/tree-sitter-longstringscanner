/**
 * @file Longstringscanner grammar for tree-sitter
 * @author Milan Hauth <milahu@gmail.com>
 * @license MIT
 * based on https://github.com/Samasaur1/tree-sitter-bencode
 */

/// <reference types="tree-sitter-cli/dsl" />
// @ts-check

module.exports = grammar({
  name: "longstringscanner",

  externals: $ => [ $._string_length_prefix, $.string_value ],

  rules: {
    source_file: $ => $.string,

    string: $ => seq(
      field('length_prefix', $._string_length_prefix),
      field('colon_separator', ":"),
      field('value', $.string_value)
    ),
  }
});

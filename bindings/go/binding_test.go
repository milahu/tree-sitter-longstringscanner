package tree_sitter_longstringscanner_test

import (
	"testing"

	tree_sitter "github.com/tree-sitter/go-tree-sitter"
	tree_sitter_longstringscanner "github.com/tree-sitter/tree-sitter-longstringscanner/bindings/go"
)

func TestCanLoadGrammar(t *testing.T) {
	language := tree_sitter.NewLanguage(tree_sitter_longstringscanner.Language())
	if language == nil {
		t.Errorf("Error loading long string scanner grammar")
	}
}

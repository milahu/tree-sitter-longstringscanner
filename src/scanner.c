// based on https://github.com/Samasaur1/tree-sitter-longstringscanner

#include "tree_sitter/parser.h"
#include "tree_sitter/alloc.h"
#include "tree_sitter/array.h"
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <ctype.h> // isprint

enum TokenType {
    STRING_LENGTH_PREFIX,
    STRING_VALUE
};

void * tree_sitter_longstringscanner_external_scanner_create() {
    int *len = ts_malloc(sizeof(int));
    *len = -1;

    return len;
}

void tree_sitter_longstringscanner_external_scanner_destroy(void *payload) {
    ts_free(payload);
}

unsigned tree_sitter_longstringscanner_external_scanner_serialize(
  void *payload,
  char *buffer
) {
    int len = *(int*)payload;
    printf("tree_sitter_longstringscanner_external_scanner_serialize: len = %d\n", len);
    memcpy(buffer, payload, sizeof(int));
    return sizeof(int);
}

void tree_sitter_longstringscanner_external_scanner_deserialize(
  void *payload,
  const char *buffer,
  unsigned length
) {
    if (length != sizeof(int)) {
        *(int*)payload = -1;
        printf("tree_sitter_longstringscanner_external_scanner_deserialize: len = -1\n");
        return;
    }
    int len = *(int*)payload;
    printf("tree_sitter_longstringscanner_external_scanner_deserialize: len = %d\n", len);
    memcpy(payload, buffer, sizeof(int));
}

bool tree_sitter_longstringscanner_external_scanner_scan(
  void *payload,
  TSLexer *lexer,
  const bool *valid_symbols
) {
    if (valid_symbols[STRING_LENGTH_PREFIX]) {
        // printf("STRING_LENGTH_PREFIX 51: lexer->lookahead = %c\n", lexer->lookahead);
        printf("STRING_LENGTH_PREFIX 51: lexer->lookahead = \\x%02x\n", lexer->lookahead & 0xff);
        if (lexer->lookahead < '0' || lexer->lookahead > '9') {
            // This covers EOF bc it will return 0
            return false;
        }
        int len = lexer->lookahead - '0';
        printf("STRING_LENGTH_PREFIX 57: len = %d\n", len);
        lexer->advance(lexer, false);
        while (lexer->lookahead >= '0' && lexer->lookahead <= '9') {
            // printf("STRING_LENGTH_PREFIX 60: lexer->lookahead = %c\n", lexer->lookahead);
            printf("STRING_LENGTH_PREFIX 60: lexer->lookahead = \\x%02x\n", lexer->lookahead & 0xff);
            int digit = lexer->lookahead - '0';
            len *= 10;
            len += digit;
            printf("STRING_LENGTH_PREFIX 64: len = %d\n", len);
            lexer->advance(lexer, false);
        }
        // printf("STRING_LENGTH_PREFIX 67: lexer->lookahead = %c\n", lexer->lookahead);
        printf("STRING_LENGTH_PREFIX 67: lexer->lookahead = \\x%02x\n", lexer->lookahead & 0xff);
        *(int*)payload = len;
        lexer->result_symbol = STRING_LENGTH_PREFIX;
        return true;
    // #if false
    #if true
    } else if (valid_symbols[STRING_VALUE]) {
        // printf("STRING_VALUE 72: lexer->lookahead = %c\n", lexer->lookahead);
        int *len_ptr = (int*)payload;
        int len = *len_ptr;
        if (len >= 0) {
            while (len > 0) {
                if (lexer->eof(lexer)) {
                    // end of file or end of chunk
                    // no, reading lexer->lookahead causes a segfault
                    // printf("STRING_VALUE 78: len = %d, lexer->eof(lexer) == true, lexer->lookahead = \\x%02x\n", len, lexer->lookahead);
                    printf("STRING_VALUE 78: len = %d, lexer->eof(lexer) == true\n", len);
                    *len_ptr = len; // store len for the next chunk
                    return false;
                }
                // printf("STRING_VALUE 79: lexer->lookahead = %c\n", lexer->lookahead);
                // FIXME segfault
                /*
                if (isprint(lexer->lookahead))
                    // printf("STRING_VALUE 79: len = %d, lexer->lookahead = %c\n", len, lexer->lookahead);
                    printf("STRING_VALUE 79: len = %d\n", len);
                else
                    printf("STRING_VALUE 79: len = %d, lexer->lookahead = \\x%02x\n", len, lexer->lookahead & 0xff);
                */
                printf("STRING_VALUE 79: len = %d, lexer->lookahead = \\x%02x\n", len, lexer->lookahead & 0xff);
                lexer->advance(lexer, false);
                --len;
            }
            *len_ptr = -1;
            printf("STRING_VALUE 104: len = %d, lexer->result_symbol = STRING_VALUE\n", len);
            lexer->result_symbol = STRING_VALUE;
            return true;
        } else {
            // invalid length; we should never reach this case
            printf("STRING_VALUE 109: len = %d, invalid length\n", len);
            return false;
        }
    #else
    } else if (valid_symbols[STRING_VALUE]) {
        int *len_ptr = (int*)payload;
        int len = *len_ptr;

        if (len >= 0) {
            while (len > 0) {
                if (lexer->eof(lexer)) {
                    // Stop here, but keep current len in payload.
                    *len_ptr = len;
                    return false;
                }
                lexer->advance(lexer, false);
                --len;
            }
            // Finished consuming
            *len_ptr = -1;
            lexer->result_symbol = STRING_VALUE;
            return true;
        }
        return false;

    #endif // #if false
    } else {
        return false;
    }
}

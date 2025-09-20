import XCTest
import SwiftTreeSitter
import TreeSitterLongstringscanner

final class TreeSitterLongstringscannerTests: XCTestCase {
    func testCanLoadGrammar() throws {
        let parser = Parser()
        let language = Language(language: tree_sitter_longstringscanner())
        XCTAssertNoThrow(try parser.setLanguage(language),
                         "Error loading long string scanner grammar")
    }
}

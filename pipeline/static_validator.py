import os
import sys
from tree_sitter import Parser
import tree_sitter_language_pack as tslp
import rapidfuzz

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class StaticValidator:
    def __init__(self):
        self.parsers = {}
        # Initialize parsers for supported languages
        # tree_sitter_languages simplifies getting the Language object
        for lang in config.LANGUAGES:
            try:
                # Map config language name to tree-sitter name
                ts_lang_name = lang.lower()
                if lang == "C++": ts_lang_name = "cpp"
                
                language = tslp.get_language(ts_lang_name)
                parser = Parser(language) 
                self.parsers[lang] = parser
            except Exception as e:
                print(f"Warning: Could not initialize parser for {lang}: {e}")

    def parse(self, code, language):
        if language not in self.parsers:
            return None, None
        tree = self.parsers[language].parse(bytes(code, "utf8"))
        return tree, tree.root_node

    def validate_type_1(self, code1, code2, language):
        """
        Type 1: Exact match ignoring whitespace/comments.
        Implementation: Tokenize and compare sequence.
        Since tree-sitter gives AST, we can traverse leaves.
        """
        t1, n1 = self.parse(code1, language)
        t2, n2 = self.parse(code2, language)
        if not t1 or not t2: return False

        tokens1 = self._get_tokens(n1)
        tokens2 = self._get_tokens(n2)
        
        return tokens1 == tokens2

    def validate_type_2(self, code1, code2, language):
        """
        Type 2: Structurally identical, allows renaming.
        Implementation: Compare AST structure, ignoring identifier names/literals.
        """
        t1, n1 = self.parse(code1, language)
        t2, n2 = self.parse(code2, language)
        if not t1 or not t2: return False

        return self._compare_structure(n1, n2)

    def validate_type_3(self, code1, code2, language, threshold=0.70):
        """
        Type 3: Similarity >= threshold.
        Implementation: Jaccard similarity of tokens.
        """
        t1, n1 = self.parse(code1, language)
        t2, n2 = self.parse(code2, language)
        if not t1 or not t2: return False

        tokens1 = set(self._get_tokens(n1))
        tokens2 = set(self._get_tokens(n2))
        
        intersection = len(tokens1.intersection(tokens2))
        union = len(tokens1.union(tokens2))
        
        if union == 0: return False
        
        similarity = intersection / union
        return similarity >= threshold

    def _get_tokens(self, node):
        tokens = []
        if node.child_count == 0:
            # Leaf node
            tokens.append(node.type) # Use type for structural, or text for exact?
            # For Type 1 we want content, but ignoring comments/whitespace.
            # Tree-sitter 'type' is good for structure. 'text' is content.
            # Let's use a hybrid or specific traversal if needed.
            # For this simple impl, let's use node type + text for literals/keywords
            pass
        
        # Iterative or recursive walk to get leaf texts
        # tree-sitter cursor is efficient
        cursor = node.walk()
        visited_children = False
        while True:
            if not visited_children:
                if cursor.node.child_count == 0:
                    # Leaf
                    if cursor.node.type not in ["comment", "string_literal"]: # Filter comments?
                         tokens.append(cursor.node.text.decode('utf8'))
                
                if cursor.goto_first_child():
                    continue
            
            if cursor.goto_next_sibling():
                visited_children = False
            elif cursor.goto_parent():
                visited_children = True
            else:
                break
        return tokens

    def _compare_structure(self, n1, n2):
        if n1.type != n2.type:
            return False
        if n1.child_count != n2.child_count:
            return False
        
        for i in range(n1.child_count):
            if not self._compare_structure(n1.children[i], n2.children[i]):
                return False
        return True

if __name__ == "__main__":
    validator = StaticValidator()
    # Test logic
    pass

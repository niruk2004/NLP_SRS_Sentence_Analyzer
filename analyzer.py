import spacy
import language_tool_python
from simplifier import simplify_sentence

nlp = spacy.load("en_core_web_sm")
tool = language_tool_python.LanguageTool('en-US')

# Finite verb POS tags (Penn tags): include VB for imperatives
# VB -> BASE VERB , VBD -> PAST TENSE , VBP -> Present tense (non 3rd person singular) , VBZ -> Present Tense (3rd person singular)
FINITE_VERB_TAGS = {"VBD", "VBP", "VBZ", "VB"}

# Dependency labels that often indicate subordinate/relative clauses
# Basically describes the grammatical relationship between tokens. It helps identify clause boundaries and subordinate structures.
CLAUSAL_DEPS = {"ccomp", "advcl", "relcl", "xcomp", "acl", "parataxis", "csubj", "csubjpass"}


#if the token has an explicit child that means it is likely the start of a new clause
def _has_subject(token):
    """Return True if token has an explicit subject child."""
    for ch in token.children:
        if ch.dep_ in ("nsubj", "nsubjpass", "expl"):
            return True
    return False

def get_parse_tree_depth(doc):
    """
    Compute the maximum dependency tree depth for the given spaCy Doc.
    Depth = longest path from ROOT to any token.
    """
    def token_depth(token):
        if not list(token.children):
            return 1
        return 1 + max(token_depth(child) for child in token.children)
    
    # In spaCy, usually one ROOT per sentence
    
    roots = [token for token in doc if token.dep_ == "ROOT"]
    if not roots:
        return 0
    return max(token_depth(root) for root in roots)

def analyze_sentence(sentence, min_len=5, max_len=25):
    """
    Analyze a single sentence with improved clause-counting heuristics.
    Returns a dict with Sentence, Word Count, Clauses, Length Issue, Grammar Issues, Suggested Simplification.
    """
    doc = nlp(sentence)
    words = [token for token in doc if token.is_alpha]
    word_count = len(words)

    # -------------------
    # Improved clause counting (conservative)
    # -------------------
    clause_heads = set()

    # 1) Count main finite verbs that are clause heads:
    for token in doc:
        if token.pos_ == "VERB" and token.tag_ in FINITE_VERB_TAGS:
            # skip auxiliaries only
            if token.dep_ in ("aux", "auxpass"):
                continue

            # If token is ROOT, count it (main clause or imperative)
            if token.dep_ == "ROOT":
                clause_heads.add(token.i)
                continue

            # If the verb has its own subject, count it as a separate clause
            if _has_subject(token):
                clause_heads.add(token.i)
                continue

            # If token is a clausal dependency (subordinate / relative), and is a verb, count it
            if token.dep_ in CLAUSAL_DEPS:
                clause_heads.add(token.i)
                continue

            # For conjunct verbs (conjoined to another verb), only count if it has its own subject
            if token.dep_ == "conj":
                # count only if this conj has explicit subject (i.e., not sharing subject)
                if _has_subject(token):
                    clause_heads.add(token.i)
                # else: shared-subject conj → do not count as new clause

    # 2) Also capture clausal markers whose head may not be a verb token (rare)
    for token in doc:
        if token.dep_ in CLAUSAL_DEPS and token.pos_ != "VERB":
            # add head if it is a verb
            if token.head.pos_ == "VERB" and token.head.tag_ in FINITE_VERB_TAGS:
                clause_heads.add(token.head.i)

    clause_count = len(clause_heads)

    # Fallback: if we found nothing but sentence contains a verb token, treat as 1 clause
    if clause_count == 0:
        any_finite = any((t.pos_ == "VERB" and t.tag_ in FINITE_VERB_TAGS) for t in doc)
        if any_finite:
            clause_count = 1

    # -------------------
    # Length evaluation
    # -------------------
    if word_count < min_len:
        length_issue = "Too short"
    elif word_count > max_len:
        length_issue = "Too long"
    else:
        length_issue = "No issue"

    # Grammar and punctuation via LanguageTool
    matches = tool.check(sentence)
    grammar_issues = len(matches)

    # --- Parse Depth ---
    parse_depth = get_parse_tree_depth(doc)

    # --- Complexity Metric ---
    complexity = round((0.4 * clause_count) + (0.4 * (parse_depth / 10)) + (0.2 * (word_count / 20)), 2)

    # Suggestion left as placeholder (call simplifier externally)
    suggestion = ""

    if complexity>1.0:
        suggestion = simplify_sentence(sentence)  # or call your rule-based simplifier here

    if suggestion == sentence.strip():
        suggestion = ""

    return {
        "Sentence": sentence.strip(),
        "Word Count": word_count,
        "Clauses": clause_count,
        "Parse Depth": parse_depth,
        "Complexity": complexity,
        "Length Issue": length_issue,
        "Grammar Issues": grammar_issues,
        "Suggested Simplification": suggestion
    }

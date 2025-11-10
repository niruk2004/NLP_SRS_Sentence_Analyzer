import pandas as pd
import language_tool_python

# Load your report CSV
df = pd.read_csv("output/report2.csv")

# Initialize grammar checker
tool = language_tool_python.LanguageTool('en-US')

# --- THRESHOLDS ---
COMPLEXITY_THRESHOLD = 2.0        # Above this → complex/ambiguous
MIN_LENGTH = 5                    # Below this → too short (incomplete)
MAX_LENGTH = 25                   # Above this → too long (vague or wordy)

# --- Counters ---
complexity_smells = 0
length_smells = 0
grammar_smells = 0

# --- Analysis ---
for _, row in df.iterrows():
    sentence = str(row["Sentence"])
    complexity = row.get("Complexity", 0)
    words = sentence.split()
    length = len(words)

    # 1. Complexity-based bad smell
    if complexity > COMPLEXITY_THRESHOLD:
        complexity_smells += 1

    # 2. Length-based bad smell (too short or too long)
    if length < MIN_LENGTH or length > MAX_LENGTH:
        length_smells += 1

    # 3. Grammar-based bad smell
    matches = tool.check(sentence)
    if len(matches) > 0:
        grammar_smells += 1

# --- Results ---
print("=== Requirement 'Bad Smell' Summary ===")
print(f"Complexity Issues  (> {COMPLEXITY_THRESHOLD}): {complexity_smells}")
print(f"Length Issues      (< {MIN_LENGTH} or > {MAX_LENGTH}): {length_smells}")
print(f"Grammar Issues     (LanguageTool): {grammar_smells}")
print(f"Total Sentences: {len(df)}")

# Optional: print the flagged sentences for inspection
# complex_sentences = df[df["Complexity"] > COMPLEXITY_THRESHOLD]
# print("\nSentences with High Complexity:\n", complex_sentences[["Sentence", "Complexity"]])

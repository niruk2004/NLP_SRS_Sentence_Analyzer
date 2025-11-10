import os
import google.generativeai as genai

# Configure Gemini API key (already set using `setx GOOGLE_API_KEY "your_key"` in PowerShell)
API_KEY = os.getenv("GOOGLE_API_KEY")

# Load the Gemini model if key is available
if API_KEY:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel("gemini-2.5-flash")
else:
    model = None


def simplify_sentence(sentence: str) -> str:
    """
    Simplify requirement-style sentences while preserving their meaning.
    Uses Gemini API if available; otherwise falls back to rule-based simplification.
    """

    if not isinstance(sentence, str) or not sentence.strip():
        return ""

    # --- Try Gemini Simplification First ---
    if model:
        try:
            prompt = f"""
Simplify this sentence for clarity while keeping the original meaning.
Make it concise and suitable for a software requirement specification.

Sentence: "{sentence}"
Simplified:
"""
            response = model.generate_content(prompt)
            simplified = response.text.strip()

            # sanity check: return only if Gemini produced something useful
            if simplified and len(simplified.split()) >= 2:
                return simplified

        except Exception as e:
            print(f"[Simplifier] Gemini API failed, using rule-based simplifier. Error: {e}")

    # --- Fallback: Rule-Based Simplifier ---
    simplified = sentence.strip()

    # Step 1: Normalize spacing and punctuation
    simplified = simplified.replace(" ,", ",").replace(" .", ".")
    simplified = simplified.replace("  ", " ")

    # Step 2: Replace common verbose phrases
    replacements = {
        "shall have the capability to": "shall",
        "has the capability to": "can",
        "have the capability to": "can",
        "for the purpose of": "to",
        "for compliance purposes": "to ensure compliance",
        "in order to": "to",
        "which can be": "",
        "that can be": "",
        "it shall": "shall",
        "by the administrator": "by admin",
        "by the user": "by user",
        "is able to": "can",
        "should have the ability to": "should",
        "must have the ability to": "must",
    }
    for k, v in replacements.items():
        simplified = simplified.replace(k, v)

    # Step 3: Trim redundancy in modal verbs
    simplified = simplified.replace("shall shall", "shall")
    simplified = simplified.replace("should should", "should")

    # Step 4: Light grammatical smoothing
    simplified = simplified.replace(" and it shall", " and shall")
    simplified = simplified.replace(" and it should", " and should")
    simplified = simplified.replace("which", "").strip()

    # Step 5: Optional compression for very long sentences
    words = simplified.split()
    if len(words) > 20:
        simplified = " ".join(words[:20]) + "..."

    # Step 6: Capitalize properly
    simplified = simplified[0].upper() + simplified[1:] if simplified else simplified

    return simplified

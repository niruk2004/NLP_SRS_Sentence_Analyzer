# import pandas as pd

# def read_input_file(path):
#     with open(path, "r", encoding="utf-8") as f:
#         return f.read()

# def save_to_csv(results, output_path):
#     df = pd.DataFrame(results)
#     df.to_csv(output_path, index=False, encoding="utf-8")
#     print(f"\n!!!!!!!!!!!!!!!!!!!!!!!!!!Successfully saved the Analysis to: {output_path}!!!!!!!!!!!!!!!!!!!!!!!!!!!!")





import pandas as pd
import xml.etree.ElementTree as ET

def read_input_file(path):
    """Reads text from a .txt or .xml file and returns a list of sentences."""
    if path.endswith(".xml"):
        try:
            tree = ET.parse(path)
            root = tree.getroot()

            # Collect text content from all elements
            texts = []
            for elem in root.iter():
                if elem.text and elem.text.strip():
                    texts.append(elem.text.strip())

            return texts
        except ET.ParseError as e:
            print(f"❌ XML parsing error: {e}")
            return []
    else:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        # Split into sentences roughly by periods
        return [s.strip() for s in text.split('.') if s.strip()]


def save_to_csv(results, output_path):
    """Saves the list of dictionaries (results) to a CSV file."""
    df = pd.DataFrame(results)
    df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"\n✅ Successfully saved the analysis to: {output_path}")

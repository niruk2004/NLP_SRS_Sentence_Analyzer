from analyzer import analyze_sentence
from utils import read_input_file, save_to_csv
import os
import pandas as pd
from tabulate import tabulate

def main():
    input_path = "input/2005 - phin.xml"  # Can also be .txt
    output_path = "output/report2.csv"

    if not os.path.exists(input_path):
        print(f"❌ Input file not found: {input_path}")
        return

    # --- Step 1: Read sentences from file ---
    sentences = read_input_file(input_path)
    if not sentences:
        print("⚠️ No valid text content found in file.")
        return

    print(f"******* Found {len(sentences)} sentences. Analyzing... *********\n")

    # --- Step 2: Analyze each sentence ---
    results = []
    for sentence in sentences:
        result = analyze_sentence(sentence)
        results.append(result)

    # --- Step 3: Save results ---
    save_to_csv(results, output_path)

    # # --- Step 4: Display summary table ---
    print("\n--------------------------------- Sentence Analysis Summary -----------------------------------------\n")

    df = pd.read_csv(output_path)
    print(tabulate(df, headers='keys', tablefmt='fancy_grid', showindex=False))

    print("\n------------------------------ Done ------------------------------------")

if __name__ == "__main__":
    main()

"""
Main Analysis Module for URL Classification and Content Analysis Tool.

This script reads URLs from a CSV file, classifies them, detects duplicates
and low-value patterns, scores their quality, and exports a comprehensive report.

Usage:
    python analyzer.py

Author: URL Analysis Team
"""

import pandas as pd
import sys
import os

from regex_rules import (
    classify_url,
    check_low_value,
    score_url,
    find_duplicates,
)


# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_CSV = "urls.csv"
OUTPUT_CSV = "report.csv"

# Expected column in the input CSV
URL_COLUMN = "url"


# ============================================================================
# FILE VALIDATION
# ============================================================================

def validate_input_file(filepath: str) -> None:
    """
    Ensure the input CSV file exists and is readable.
    Exits the script with an error message if not found.
    """
    if not os.path.exists(filepath):
        print(f"[ERROR] Input file not found: {filepath}")
        print("Please ensure 'urls.csv' exists in the current directory.")
        sys.exit(1)


# ============================================================================
# MAIN ANALYSIS PIPELINE
# ============================================================================

def analyze_urls(input_path: str, output_path: str) -> None:
    """
    Main pipeline:
      1. Load URLs from CSV
      2. Classify each URL
      3. Detect duplicates
      4. Run low-value checks
      5. Score and rate each URL
      6. Export results to CSV

    Parameters:
        input_path  (str): Path to the input CSV file.
        output_path (str): Path where the report CSV will be written.
    """
    print("=" * 60)
    print("  URL Classification & Content Analysis Tool")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Step 1: Load data
    # ------------------------------------------------------------------
    print(f"\n[1/5] Loading URLs from '{input_path}' ...")
    validate_input_file(input_path)

    try:
        df = pd.read_csv(input_path)
    except Exception as e:
        print(f"[ERROR] Could not read CSV file: {e}")
        sys.exit(1)

    if URL_COLUMN not in df.columns:
        print(f"[ERROR] CSV must contain a column named '{URL_COLUMN}'.")
        sys.exit(1)

    # Drop rows with missing URLs
    initial_count = len(df)
    df = df.dropna(subset=[URL_COLUMN])
    df[URL_COLUMN] = df[URL_COLUMN].astype(str).str.strip()
    # Remove empty strings
    df = df[df[URL_COLUMN] != ""]
    cleaned_count = len(df)
    print(f"       Loaded {cleaned_count} URLs ({initial_count - cleaned_count} empty rows removed).")

    urls = df[URL_COLUMN].tolist()

    # ------------------------------------------------------------------
    # Step 2: Classify URLs
    # ------------------------------------------------------------------
    print("[2/5] Classifying URLs by category ...")
    df["category"] = df[URL_COLUMN].apply(classify_url)

    # Display category distribution
    category_counts = df["category"].value_counts()
    print("       Category distribution:")
    for cat, count in category_counts.items():
        print(f"         - {cat}: {count}")

    # ------------------------------------------------------------------
    # Step 3: Detect duplicates
    # ------------------------------------------------------------------
    print("[3/5] Detecting duplicate URLs ...")
    duplicate_set = find_duplicates(urls)
    df["is_duplicate"] = df[URL_COLUMN].str.lower().str.strip().isin(duplicate_set)
    duplicate_count = df["is_duplicate"].sum()
    print(f"       Found {duplicate_count} duplicate URL(s).")

    # ------------------------------------------------------------------
    # Step 4: Low-value checks
    # ------------------------------------------------------------------
    print("[4/5] Running low-value URL checks ...")
    low_value_results = df[URL_COLUMN].apply(check_low_value)
    df["is_low_value"] = low_value_results.apply(lambda x: x[0])
    df["low_value_reason"] = low_value_results.apply(lambda x: x[1])
    low_value_count = df["is_low_value"].sum()
    print(f"       Identified {low_value_count} low-value URL(s).")

    # ------------------------------------------------------------------
    # Step 5: Score and rate
    # ------------------------------------------------------------------
    print("[5/5] Computing quality scores and ratings ...")
    scoring_results = df.apply(
        lambda row: score_url(
            url=row[URL_COLUMN],
            category=row["category"],
            is_duplicate=row["is_duplicate"],
        ),
        axis=1,
    )
    df["quality_score"] = scoring_results.apply(lambda x: x[0])
    df["quality_rating"] = scoring_results.apply(lambda x: x[1])
    df["reason"] = scoring_results.apply(lambda x: x[2])

    # ------------------------------------------------------------------
    # Step 6: Build final report
    # ------------------------------------------------------------------
    print("\nGenerating final report ...")

    report_df = df[[
        URL_COLUMN,
        "category",
        "is_duplicate",
        "quality_score",
        "quality_rating",
        "reason",
    ]].copy()

    # Rename columns for cleaner output
    report_df.columns = [
        "URL",
        "Category",
        "Duplicate Status",
        "Quality Score",
        "Quality Rating",
        "Reason",
    ]

    # Map boolean duplicate to readable text
    report_df["Duplicate Status"] = report_df["Duplicate Status"].map(
        {True: "Duplicate", False: "Unique"}
    )

    # ------------------------------------------------------------------
    # Export to CSV
    # ------------------------------------------------------------------
    try:
        report_df.to_csv(output_path, index=False)
        print(f"\n{'=' * 60}")
        print(f"  REPORT GENERATED SUCCESSFULLY!")
        print(f"  Output: {os.path.abspath(output_path)}")
        print(f"  Total URLs analyzed: {len(report_df)}")
        print(f"  Categories found  : {category_counts.shape[0]}")
        print(f"  Average quality   : {df['quality_score'].mean():.1f} / 10")
        print(f"{'=' * 60}")
    except Exception as e:
        print(f"[ERROR] Could not write report CSV: {e}")
        sys.exit(1)

    # ------------------------------------------------------------------
    # Summary preview
    # ------------------------------------------------------------------
    print("\n--- Report Preview (first 5 rows) ---")
    print(report_df.head().to_string(index=False))
    print("\n--- Category Summary ---")
    print(category_counts.to_string())
    print("\n--- Quality Rating Summary ---")
    print(report_df["Quality Rating"].value_counts().to_string())


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    analyze_urls(INPUT_CSV, OUTPUT_CSV)

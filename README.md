# URL Classification and Content Analysis Tool

A Python-based tool that reads website URLs from a CSV file, classifies them using regular expressions, detects duplicates and low-value patterns, and generates a quality-scored report.

---

## Project Overview

This tool helps web analysts, SEO specialists, and data quality engineers automate the process of evaluating URL health. It takes a list of URLs, categorizes them, checks for quality issues, and produces a scored report — all with zero manual effort.

Built with **Python**, **Pandas**, and **Regex**, this is a beginner-friendly yet professional-grade project suitable for showcasing skills in data processing, automation, and web analysis.

---

## Features

- **URL Classification** — Classifies URLs into 6 categories using regex:
  - Blog Page, Product Page, Category Page, Login Page, Search Page, Other
- **Duplicate Detection** — Identifies duplicate URLs (case-insensitive).
- **Low-Value Detection** — Flags URLs with:
  - Excessive query parameters (>= 4)
  - Search-result patterns
  - Very long URLs (> 150 characters)
  - Repeated path segments
  - Tracking parameters (utm\_source, gclid, fbclid, etc.)
- **Quality Scoring** — Each URL gets a score from **1–10** based on:
  - URL length
  - Query parameter count
  - Readability / meaningful keywords
  - Duplicate status
  - Category relevance
- **Quality Rating** — Scores mapped to:
  - **Good** (7–10)
  - **Average** (4–6)
  - **Low Value** (1–3)
- **CSV Report Export** — Clean, structured output ready for further analysis.

---

## Technologies Used

| Technology | Purpose |
|-----------|---------|
| Python 3.x | Core programming language |
| Pandas    | Data manipulation and CSV handling |
| re (regex)| URL pattern matching and classification |
| CSV       | Data input / output format |

---

## Project Structure

```
URL-Analyzer/
│
├── urls.csv           # Input: list of URLs to analyze
├── analyzer.py         # Main script — runs the full analysis pipeline
├── regex_rules.py      # Module — classification rules, quality checks, scoring
├── report.csv          # Output: generated report after analysis
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

---

## Installation

### 1. Clone or download the project

```bash
git clone https://github.com/your-username/URL-Analyzer.git
cd URL-Analyzer
```

### 2. (Optional) Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the tool

```bash
python analyzer.py
```

### 5. Check the output

Open `report.csv` in any spreadsheet application or text editor.

---

## Example Input (urls.csv)

```csv
url
https://example.com/blog/how-to-learn-python
https://example.com/products/laptop-12345
https://example.com/category/electronics
https://example.com/login
https://example.com/search?q=python
```

---

## Example Output (report.csv)

| URL | Category | Duplicate Status | Quality Score | Quality Rating | Reason |
|-----|----------|-----------------|--------------|---------------|--------|
| https://example.com/blog/how-to-learn-python | Blog Page | Unique | 8 | Good | Well-defined category: Blog Page; Readable path with meaningful keywords |
| https://example.com/products/laptop-12345 | Product Page | Unique | 8 | Good | Well-defined category: Product Page; Readable path with meaningful keywords |
| https://example.com/category/electronics | Category Page | Unique | 8 | Good | Well-defined category: Category Page; Readable path with meaningful keywords |
| https://example.com/login | Login Page | Unique | 7 | Good | Well-defined category: Login Page |
| https://example.com/search?q=python | Search Page | Unique | 6 | Average | Search-result URL detected |

---

## Customization

- **Modify classification patterns** — Edit `regex_rules.py` to add or change regex patterns.
- **Adjust scoring weights** — Tweak the `score_url()` function in `regex_rules.py`.
- **Change thresholds** — Update values like `max_length` or `threshold` passed to low-value check functions.
- **Add new checks** — Write a new function in `regex_rules.py` and add it to the `check_low_value()` list.

---

## Future Enhancements

- [ ] **Fetch page titles** — Use `requests` + `BeautifulSoup` to validate URL content.
- [ ] **Check HTTP status codes** — Detect broken / dead URLs.
- [ ] **Keyword analysis** — Extract and analyze meaningful keywords from URLs.
- [ ] **Config file** — Move thresholds and patterns to a YAML / JSON config.
- [ ] **CLI arguments** — Accept custom input/output paths via command-line flags.
- [ ] **Visual dashboard** — Generate charts (Matplotlib / Seaborn) for quality distribution.
- [ ] **Batch processing** — Support large file streaming with chunking.
- [ ] **Unit tests** — Add `pytest` test suite for all classification and scoring rules.

---

## License

This project is open-source and available under the MIT License.

---

## Author

**URL Analysis Team** — Built for fresher portfolio demonstration in Software Engineering, Data Quality, and Web Analysis roles.

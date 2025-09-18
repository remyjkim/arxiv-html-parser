# ArXiv HTML Parser

A Python tool to fetch ArXiv papers from their HTML representation and convert them into clean, readable Markdown. This allows for easy reading, offline access, and integration with other text-based workflows.

## Features

- **HTML to Markdown Conversion**: Converts ArXiv papers into well-formatted Markdown.
- **Metadata Extraction**: Extracts title, authors, abstract, and ArXiv ID.
- **Robust Parsing**: Designed to handle different HTML structures found in ArXiv papers.
- **Command-Line Interface**: Easy-to-use CLI for quick extractions.
- **Python Library**: Can be integrated into other Python projects.
- **Respectful Scraping**: Includes a delay between requests to avoid overloading ArXiv servers.

## Installation

You can install the package using uv:

```bash
uv pip install arxiv-html-parser
```

Alternatively, you can install it from the source:

```bash
git clone https://github.com/remyjkim/arxiv-html-parser.git
cd arxiv-html-parser
uv pip install .
```

## Usage

### Command-Line Interface (CLI)

The CLI provides a simple way to extract a paper and save it as a Markdown file.

**Basic Usage**

Extract a paper and print the Markdown to the console:

```bash
arxiv-parser <ARXIV_ID>
```

**Example:**

```bash
arxiv-parser 2503.11926
```

**Save to a File**

Specify an output file:

```bash
arxiv-parser 2503.11926 -o paper.md
```

**Save to a Directory**

Specify an output directory, and the filename will be automatically generated:

```bash
arxiv-parser 2503.11926 --output-dir papers/
```

This will create `papers/arxiv_2503_11926.md`.

### As a Python Library

You can also use `ArxivExtractor` in your own Python scripts for more complex workflows.

**Example:**

```python
from arxiv_extractor import ArxivExtractor

# Initialize the extractor
extractor = ArxivExtractor()

# Specify the ArXiv ID
arxiv_id = "2503.11926"

try:
    # Extract the paper and save it to a Markdown file
    markdown_content = extractor.extract_to_markdown(arxiv_id, f"{arxiv_id}.md")
    print(f"Successfully extracted paper {arxiv_id}")

    # You can also get the paper data as a dictionary
    paper_data = extractor.extract_paper(arxiv_id)
    print(f"Title: {paper_data['title']}")
    print(f"Authors: {paper_data['authors']}")

except Exception as e:
    print(f"An error occurred: {e}")
```

## Development

The `src` directory contains helper scripts for development and testing:

- `test_extractor.py`: Runs tests on a set of papers to ensure the extractor is working correctly.
- `html_analyzer.py`: A utility to analyze the HTML structure of ArXiv papers, which helps in improving the parsing logic.
- `demo.py`: A demonstration script that showcases the features of the `ArxivExtractor`.

To run the tests:

```bash
python src/test_extractor.py
```

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

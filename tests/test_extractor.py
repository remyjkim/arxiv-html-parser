#!/usr/bin/env python3
"""
Test script to evaluate the ArxivExtractor on real ArXiv papers
"""

from arxiv_html_parser.arxiv_extractor import ArxivExtractor
import time

def test_paper_extraction(arxiv_id, expected_title_keywords=None):
    """Test extraction of a specific paper"""
    print(f"\n{'='*60}")
    print(f"Testing ArXiv ID: {arxiv_id}")
    print(f"{'='*60}")
    
    extractor = ArxivExtractor(delay=0.5)  # Reduced delay for testing
    
    try:
        # Extract paper data
        start_time = time.time()
        paper_data = extractor.extract_paper(arxiv_id)
        extraction_time = time.time() - start_time
        
        print(f"Extraction completed in {extraction_time:.2f} seconds")
        print(f"\nTitle: {paper_data['title']}")
        print(f"Authors: {paper_data['authors']}")
        print(f"URL: {paper_data['url']}")
        
        # Check if we found expected keywords in title
        if expected_title_keywords:
            found_keywords = [kw for kw in expected_title_keywords if kw.lower() in paper_data['title'].lower()]
            print(f"Expected keywords found in title: {found_keywords}")
        
        # Show abstract length and preview
        abstract = paper_data['abstract']
        print(f"\nAbstract length: {len(abstract)} characters")
        if abstract:
            print(f"Abstract preview: {abstract[:200]}...")
        else:
            print("No abstract found!")
        
        # Show content length and structure preview
        content = paper_data['content']
        print(f"\nContent length: {len(content)} characters")
        
        # Count sections (rough estimate)
        section_count = content.count('\n## ') + content.count('\n# ')
        print(f"Estimated sections found: {section_count}")
        
        # Show first few lines of content
        content_lines = content.split('\n')[:15]
        print(f"\nFirst few lines of content:")
        for i, line in enumerate(content_lines, 1):
            if line.strip():
                print(f"{i:2d}: {line[:80]}...")
                if i >= 10:  # Limit preview
                    break
        
        # Generate markdown
        markdown = extractor.to_markdown(paper_data)
        print(f"\nTotal markdown length: {len(markdown)} characters")
        
        # Save to file for inspection
        filename = f"{arxiv_id.replace('.', '_')}_test.md"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(markdown)
        print(f"Saved to: {filename}")
        
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def main():
    """Test the extractor on both papers"""
    
    # Test cases with expected keywords to verify title extraction
    test_cases = [
        ("2503.11926", ["Monitoring", "Reasoning", "Models", "Misbehavior"]),
        ("2508.10104", ["DINOv3"]),
    ]
    
    print("Testing ArxivExtractor on real papers...")
    print("This will test parsing logic generalization across different HTML structures")
    
    success_count = 0
    
    for arxiv_id, expected_keywords in test_cases:
        if test_paper_extraction(arxiv_id, expected_keywords):
            success_count += 1
        time.sleep(1)  # Be nice to servers
    
    print(f"\n{'='*60}")
    print(f"SUMMARY: {success_count}/{len(test_cases)} papers extracted successfully")
    print(f"{'='*60}")
    
    if success_count == len(test_cases):
        print("✅ All tests passed! The extractor generalizes well.")
    else:
        print("❌ Some tests failed. Check the error messages above.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Analyze HTML structure of ArXiv papers to understand parsing requirements
"""

import requests
from bs4 import BeautifulSoup
import time
from collections import Counter

def analyze_html_structure(url, paper_name):
    """Analyze the HTML structure of an ArXiv paper"""
    print(f"\n{'='*60}")
    print(f"Analyzing: {paper_name}")
    print(f"URL: {url}")
    print(f"{'='*60}")
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Basic document structure
        print(f"Document title: {soup.title.get_text() if soup.title else 'None'}")
        
        # Find all heading elements
        headings = {}
        for level in range(1, 7):
            h_elements = soup.find_all(f'h{level}')
            if h_elements:
                headings[f'h{level}'] = [h.get_text(strip=True)[:50] for h in h_elements[:5]]
        
        print(f"\nHeading structure:")
        for level, texts in headings.items():
            print(f"  {level}: {len(soup.find_all(level))} found")
            for text in texts[:3]:  # Show first 3
                print(f"    - {text}...")
        
        # Check for common structural elements
        structural_elements = [
            'main', 'article', 'section', 'div', 'nav', 'header', 'footer'
        ]
        
        print(f"\nStructural elements:")
        for elem in structural_elements:
            count = len(soup.find_all(elem))
            if count > 0:
                print(f"  {elem}: {count}")
        
        # Look for content-specific classes
        all_classes = []
        for elem in soup.find_all(class_=True):
            all_classes.extend(elem.get('class'))
        
        class_counter = Counter(all_classes)
        common_classes = class_counter.most_common(10)
        
        print(f"\nMost common CSS classes:")
        for cls, count in common_classes:
            print(f"  {cls}: {count}")
        
        # Look for abstract
        abstract_selectors = [
            '.ltx_abstract', '.abstract', '[class*="abstract"]', '#abstract'
        ]
        
        print(f"\nAbstract detection:")
        for selector in abstract_selectors:
            elements = soup.select(selector)
            if elements:
                abstract_text = elements[0].get_text(strip=True)
                print(f"  {selector}: Found - {len(abstract_text)} chars")
                print(f"    Preview: {abstract_text[:100]}...")
                break
        else:
            # Try text-based search
            text = soup.get_text()
            if 'Abstract' in text:
                print(f"  Text search: 'Abstract' found in document")
            else:
                print(f"  No abstract found with any method")
        
        # Check for math content
        math_elements = soup.find_all(['math', 'span'], class_=lambda x: x and 'math' in ' '.join(x).lower())
        print(f"\nMath elements found: {len(math_elements)}")
        
        # Check for images/figures
        images = soup.find_all('img')
        print(f"Images found: {len(images)}")
        
        # Check document length
        full_text = soup.get_text()
        print(f"\nDocument statistics:")
        print(f"  Total text length: {len(full_text):,} characters")
        print(f"  Estimated words: {len(full_text.split()):,}")
        print(f"  Lines: {len(full_text.split(chr(10))):,}")
        
        # Try to identify the main content area
        content_candidates = [
            ('.ltx_document', 'LaTeX document'),
            ('.ltx_page_main', 'LaTeX main'),
            ('main', 'HTML5 main'),
            ('article', 'HTML5 article'),
            ('.content', 'Content class'),
            ('body', 'Body element')
        ]
        
        print(f"\nMain content area candidates:")
        for selector, description in content_candidates:
            elements = soup.select(selector)
            if elements:
                content_length = len(elements[0].get_text())
                print(f"  {description} ({selector}): {content_length:,} chars")
        
        return True
        
    except Exception as e:
        print(f"ERROR analyzing {paper_name}: {e}")
        return False

def main():
    """Analyze both papers"""
    papers = [
        ("https://arxiv.org/html/2503.11926v1", "Monitoring Reasoning Models"),
        ("https://arxiv.org/html/2508.10104v1", "DINOv3"),
    ]
    
    print("HTML Structure Analysis for ArXiv Papers")
    print("This helps us understand how to improve parsing logic")
    
    for url, name in papers:
        analyze_html_structure(url, name)
        time.sleep(1)  # Be respectful
    
    print(f"\n{'='*60}")
    print("Analysis complete!")
    print("Use this information to improve the ArxivExtractor parsing logic")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()

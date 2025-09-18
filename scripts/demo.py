#!/usr/bin/env python3
"""
Complete example demonstrating the improved ArxivExtractor
that works across different ArXiv HTML structures.
"""

import sys
import os
# Add project root to path to allow importing arxiv_html_parser
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from arxiv_html_parser.arxiv_extractor import ArxivExtractor

def demonstrate_extraction():
    """Demonstrate the ArxivExtractor on both test papers"""
    
    print("🚀 ArxivExtractor - Generalized HTML Parsing Demo")
    print("=" * 60)
    
    # Initialize extractor
    extractor = ArxivExtractor(delay=1.0)  # Be respectful to servers
    
    # Test papers with different structures
    test_papers = [
        {
            "id": "2503.11926",
            "expected_title_keywords": ["Monitoring", "Reasoning", "Models"],
            "description": "AI Safety paper with complex structure"
        },
        {
            "id": "2508.10104", 
            "expected_title_keywords": ["DINOv3"],
            "description": "Computer Vision paper with figures and tables"
        }
    ]
    
    results = []
    
    for paper in test_papers:
        print(f"\n📄 Processing: {paper['description']}")
        print(f"   ArXiv ID: {paper['id']}")
        print("-" * 40)
        
        try:
            # Extract paper data
            paper_data = extractor.extract_paper(paper["id"])
            
            # Validate extraction
            title = paper_data["title"]
            abstract = paper_data["abstract"]
            content = paper_data["content"]
            
            print(f"✅ Title: {title}")
            
            # Check if expected keywords are found
            keywords_found = [kw for kw in paper["expected_title_keywords"] 
                            if kw.lower() in title.lower()]
            print(f"✅ Expected keywords found: {keywords_found}")
            
            print(f"✅ Abstract: {len(abstract)} characters")
            if abstract:
                print(f"   Preview: {abstract[:100]}...")
            
            print(f"✅ Content: {len(content)} characters")
            
            # Count structural elements
            sections = content.count('\n## ') + content.count('\n# ')
            print(f"✅ Sections detected: {sections}")
            
            # Generate markdown
            markdown = extractor.to_markdown(paper_data)
            
            # Save to file
            filename = f"arxiv_{paper['id'].replace('.', '_')}.md"
            output_path = os.path.join("output", filename)
            
            # Create output directory if it doesn't exist
            os.makedirs("output", exist_ok=True)
            
            # Save the markdown
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown)
            
            print(f"✅ Saved to: {output_path}")
            
            results.append({
                "id": paper["id"],
                "success": True,
                "title": title,
                "abstract_length": len(abstract),
                "content_length": len(content),
                "sections": sections,
                "output_file": output_path
            })
            
        except Exception as e:
            print(f"❌ Error processing {paper['id']}: {e}")
            results.append({
                "id": paper["id"],
                "success": False,
                "error": str(e)
            })
    
    # Summary
    print(f"\n📊 EXTRACTION SUMMARY")
    print("=" * 60)
    
    successful = sum(1 for r in results if r["success"])
    total = len(results)
    
    print(f"Success rate: {successful}/{total} papers")
    
    for result in results:
        if result["success"]:
            print(f"\n✅ {result['id']}:")
            print(f"   Title: {result['title'][:50]}...")
            print(f"   Abstract: {result['abstract_length']} chars")
            print(f"   Content: {result['content_length']:,} chars")
            print(f"   Sections: {result['sections']}")
            print(f"   File: {result['output_file']}")
        else:
            print(f"\n❌ {result['id']}: {result['error']}")
    
    # Validation
    if successful == total:
        print(f"\n🎉 SUCCESS! All papers extracted successfully!")
        print("The ArxivExtractor generalizes well across different HTML structures.")
        print("\nKey improvements that enabled this:")
        print("• Enhanced title extraction with fallbacks")
        print("• Regex-based abstract detection")
        print("• Improved content structure preservation")
        print("• Better handling of mathematical notation")
        print("• Robust error handling and edge cases")
    else:
        print(f"\n⚠️  Some extractions failed. Check the errors above.")
    
    return results

def show_usage_examples():
    """Show different ways to use the ArxivExtractor"""
    
    print(f"\n📚 USAGE EXAMPLES")
    print("=" * 60)
    
    print("""
# Basic usage
from arxiv_html_parser.arxiv_extractor import ArxivExtractor
extractor = ArxivExtractor()

# Extract and save directly
extractor.extract_to_markdown("2503.11926", "paper.md")

# Extract data for further processing
paper_data = extractor.extract_paper("2508.10104")
print(f"Title: {paper_data['title']}")
print(f"Authors: {paper_data['authors']}")

# Convert to custom format
markdown = extractor.to_markdown(paper_data)

# Batch processing
papers = ["2503.11926", "2508.10104", "1234.5678"]
for paper_id in papers:
    try:
        extractor.extract_to_markdown(paper_id, f"{paper_id}.md")
        print(f"✅ {paper_id}")
    except Exception as e:
        print(f"❌ {paper_id}: {e}")
    """)

if __name__ == "__main__":
    # Run the demonstration
    results = demonstrate_extraction()
    
    # Show usage examples
    show_usage_examples()
    
    print(f"\n🏁 Demo completed!")
    print("Check the 'output' directory for extracted markdown files.")

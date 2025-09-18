#!/usr/bin/env python3
"""
Command-line interface for the ArXiv HTML Parser
"""

import argparse
import sys
import os
from .arxiv_extractor import ArxivExtractor

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Extract ArXiv papers from HTML and convert to markdown",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s 2503.11926                    # Extract to stdout
  %(prog)s 2503.11926 -o paper.md       # Extract to file
  %(prog)s 2503.11926 --output-dir papers/  # Extract to directory
  %(prog)s 2503.11926 --delay 2.0       # Use custom delay between requests
        """)
    
    parser.add_argument(
        'arxiv_id',
        help='ArXiv ID of the paper to extract (e.g., 2503.11926)'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output file path (if not specified, prints to stdout)'
    )
    
    parser.add_argument(
        '--output-dir',
        help='Output directory (filename will be auto-generated)'
    )
    
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        help='Delay between requests in seconds (default: 1.0)'
    )
    
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress progress messages'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='ArXiv HTML Parser 1.0.0'
    )
    
    args = parser.parse_args()
    
    # Determine output file
    output_file = None
    if args.output:
        output_file = args.output
    elif args.output_dir:
        os.makedirs(args.output_dir, exist_ok=True)
        safe_id = args.arxiv_id.replace('.', '_').replace(':', '_')
        output_file = os.path.join(args.output_dir, f"arxiv_{safe_id}.md")
    
    try:
        # Initialize extractor
        extractor = ArxivExtractor(delay=args.delay)
        
        if not args.quiet:
            print(f"Extracting ArXiv paper: {args.arxiv_id}", file=sys.stderr)
        
        # Extract paper
        if output_file:
            markdown_content = extractor.extract_to_markdown(args.arxiv_id, output_file)
            if not args.quiet:
                print(f"Successfully saved to: {output_file}", file=sys.stderr)
        else:
            markdown_content = extractor.extract_to_markdown(args.arxiv_id)
            print(markdown_content)
    
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

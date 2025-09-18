import requests
from bs4 import BeautifulSoup
import re
from typing import Optional
import os
from urllib.parse import urljoin
import time


class ArxivExtractor:
    """
    A class to extract ArXiv papers from their HTML view and convert them to markdown.
    
    Example usage:
        extractor = ArxivExtractor()
        extractor.extract_to_markdown("2503.11926", "output.md")
    """
    
    def __init__(self, delay: float = 1.0):
        """
        Initialize the ArxivExtractor.
        
        Args:
            delay: Delay between requests to be respectful to ArXiv servers
        """
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'ArxivExtractor/1.0 (Educational purposes)'
        })
    
    def _normalize_arxiv_id(self, arxiv_id: str) -> str:
        """
        Normalize ArXiv ID to standard format.
        
        Args:
            arxiv_id: ArXiv ID in various formats (e.g., "2503.11926", "arxiv:2503.11926")
            
        Returns:
            Normalized ArXiv ID
        """
        # Ensure arxiv_id is not None
        if arxiv_id is None:
            raise ValueError("ArXiv ID cannot be None")
        
        # Remove common prefixes
        arxiv_id = re.sub(r'^(arxiv:?|arXiv:?)', '', str(arxiv_id).strip())
        return arxiv_id
    
    def _get_html_url(self, arxiv_id: str) -> str:
        """
        Construct the HTML URL for an ArXiv paper.
        
        Args:
            arxiv_id: ArXiv ID
            
        Returns:
            HTML URL for the paper
        """
        normalized_id = self._normalize_arxiv_id(arxiv_id)
        return f"https://arxiv.org/html/{normalized_id}"
    
    def _fetch_html(self, url: str) -> BeautifulSoup:
        """
        Fetch and parse HTML content from URL.
        
        Args:
            url: URL to fetch
            
        Returns:
            BeautifulSoup object of parsed HTML
            
        Raises:
            requests.RequestException: If request fails
            ValueError: If HTML parsing fails
        """
        try:
            time.sleep(self.delay)  # Be respectful to servers
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            if not response.text.strip():
                raise ValueError("Empty response received")
                
            soup = BeautifulSoup(response.content, 'html.parser')
            return soup
            
        except requests.RequestException as e:
            raise requests.RequestException(f"Failed to fetch {url}: {e}")
        except Exception as e:
            raise ValueError(f"Failed to parse HTML: {e}")
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract paper title from HTML."""
        # First check for the page title which often contains the paper title
        page_title = soup.find('title')
        if page_title:
            title_text = page_title.get_text(strip=True) or ""
            # Clean up ArXiv formatting in title
            title_text = re.sub(r'^\[?\d+\.\d+v?\d*\]?\s*', '', title_text).strip()
            if title_text and not title_text.lower().startswith('arxiv'):
                return title_text
        
        # Try various header selectors
        title_selectors = [
            'h1.title',
            'h1[class*="title"]',
            '.ltx_title_document',
            'h1',
            # For simple HTML structure, check first heading
            soup.find('h1')
        ]
        
        for selector in title_selectors:
            if isinstance(selector, str):
                title_elem = soup.select_one(selector)
            else:
                title_elem = selector
                
            if title_elem:
                title = title_elem.get_text(strip=True) or ""
                # Clean up common title prefixes and ArXiv formatting
                title = re.sub(r'^(Title:|Abstract:?)', '', title, flags=re.IGNORECASE).strip()
                title = re.sub(r'^\[?\d+\.\d+v?\d*\]?\s*', '', title).strip()
                if title and len(title) > 5:  # Ensure it's not just a short fragment
                    return title
        
        return "Untitled Paper"
    
    def _extract_authors(self, soup: BeautifulSoup) -> str:
        """Extract authors from HTML."""
        author_selectors = [
            '.ltx_author',
            '.authors',
            '[class*="author"]',
            '.ltx_creator'
        ]
        
        authors = []
        for selector in author_selectors:
            author_elems = soup.select(selector)
            for elem in author_elems:
                author_text = elem.get_text(strip=True) or ""
                if author_text and author_text not in authors:
                    authors.append(author_text)
        
        # If no structured author info found, look for author patterns in text
        if not authors:
            # Look for author patterns in the beginning of the document
            text_content = soup.get_text() or ""
            # Common patterns like "Author Name1, Author Name2" after title
            lines = text_content.split('\n')[:10]  # Check first 10 lines
            for line in lines:
                line = (line or "").strip()
                # Skip if line looks like title or abstract
                if any(word in line.lower() for word in ['abstract', 'introduction', 'arxiv']):
                    continue
                # Look for lines that might contain author names
                if re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+', line) and len(line.split()) <= 8:
                    authors.append(line)
                    break
        
        return ', '.join(authors) if authors else "Unknown Authors"
    
    def _extract_abstract(self, soup: BeautifulSoup) -> str:
        """Extract abstract from HTML."""
        abstract_selectors = [
            '.ltx_abstract',
            '.abstract',
            '[class*="abstract"]',
            '#abstract'
        ]
        
        for selector in abstract_selectors:
            abstract_elem = soup.select_one(selector)
            if abstract_elem:
                # Remove the "Abstract" heading if present
                abstract_text = abstract_elem.get_text(separator=' ', strip=True) or ""
                abstract_text = re.sub(r'^Abstract:?\s*', '', abstract_text, flags=re.IGNORECASE)
                return abstract_text.strip()
        
        # For simple HTML structure, look for "Abstract" followed by text
        text_content = soup.get_text() or ""
        abstract_match = re.search(r'Abstract\s*\n?\s*(.*?)(?:\n\s*\n|\n\s*\d+\s+|\n\s*[A-Z][a-z]+)', 
                                 text_content, re.IGNORECASE | re.DOTALL)
        if abstract_match:
            abstract_text = (abstract_match.group(1) or "").strip()
            # Clean up any remaining formatting
            abstract_text = re.sub(r'\s+', ' ', abstract_text)
            if len(abstract_text) > 50:  # Ensure it's substantial
                return abstract_text
        
        return ""
    
    def _process_math_elements(self, soup: BeautifulSoup) -> None:
        """Convert math elements to markdown-friendly format."""
        # Handle inline math
        for math_elem in soup.find_all(['span', 'div'], class_=re.compile(r'math|equation')):
            math_text = math_elem.get_text(strip=True) or ""
            if math_text:
                if math_elem.name == 'span':
                    math_elem.replace_with(f"${math_text}$")
                else:
                    math_elem.replace_with(f"\n$$\n{math_text}\n$$\n")
        
        # Handle MathJax script elements
        for script in soup.find_all('script', type='math/tex'):
            math_text = script.string or script.get_text() or ""
            if math_text:
                script_type = script.get('type') or ""
                if 'display' in script_type:
                    script.replace_with(f"\n$$\n{math_text}\n$$\n")
                else:
                    script.replace_with(f"${math_text}$")
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract and convert main paper content to markdown."""
        # Try to find the main content area
        content_selectors = [
            '.ltx_document',
            '.ltx_page_main',
            'main',
            '.content',
            'article',
            'body'
        ]
        
        main_content = None
        for selector in content_selectors:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        if not main_content:
            main_content = soup
        
        # Process math elements
        self._process_math_elements(main_content)
        
        # Remove navigation, header, footer elements that aren't content
        for unwanted in main_content.find_all(['nav', 'header', 'footer', '.navigation', '.nav']):
            unwanted.decompose()
        
        # Convert to markdown-like format
        markdown_content = []
        
        # Process sections and headings in order
        processed_element_ids = set()
        
        # Find all structural elements in document order
        for i, element in enumerate(main_content.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'section', 'div', 'p'])):
            element_id = id(element)  # Use memory address as unique identifier
            if element_id in processed_element_ids:
                continue
                
            # Handle headings
            if element.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                level = int(element.name[1])
                heading_text = element.get_text(strip=True) or ""
                if heading_text and len(heading_text) < 200:  # Reasonable heading length
                    markdown_content.append(f"\n{'#' * level} {heading_text}\n\n")
                    processed_element_ids.add(element_id)
                    continue
            
            # Handle sections with potential sub-headings
            if element.name in ['section', 'div'] and any(cls in element.get('class', []) for cls in ['section', 'ltx_section']):
                section_title = element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
                if section_title and id(section_title) not in processed_element_ids:
                    title_text = section_title.get_text(strip=True) or ""
                    level = int(section_title.name[1]) if section_title.name.startswith('h') else 2
                    if title_text and len(title_text) < 200:
                        markdown_content.append(f"\n{'#' * level} {title_text}\n\n")
                        processed_element_ids.add(id(section_title))
                
                # Get section text directly without copying elements
                section_text = element.get_text(separator=' ', strip=True) or ""
                if section_text and len(section_text) > 20:
                    # Split into paragraphs
                    paragraphs = [p.strip() for p in section_text.split('\n') if p.strip()]
                    for para in paragraphs:
                        if len(para) > 20:  # Skip very short fragments
                            markdown_content.append(f"{para}\n\n")
                
                processed_element_ids.add(element_id)
                continue
            
            # Handle regular paragraphs
            if element.name == 'p' and element_id not in processed_element_ids:
                p_text = element.get_text(separator=' ', strip=True) or ""
                if p_text and len(p_text) > 20:  # Skip very short paragraphs
                    markdown_content.append(f"{p_text}\n\n")
                    processed_element_ids.add(element_id)
        
        # Process lists
        for ul in main_content.find_all('ul'):
            ul_id = id(ul)
            if ul_id not in processed_element_ids:
                for li in ul.find_all('li'):
                    li_text = li.get_text(strip=True) or ""
                    if li_text:
                        markdown_content.append(f"- {li_text}\n")
                markdown_content.append("\n")
                processed_element_ids.add(ul_id)
        
        for ol in main_content.find_all('ol'):
            ol_id = id(ol)
            if ol_id not in processed_element_ids:
                for i, li in enumerate(ol.find_all('li'), 1):
                    li_text = li.get_text(strip=True) or ""
                    if li_text:
                        markdown_content.append(f"{i}. {li_text}\n")
                markdown_content.append("\n")
                processed_element_ids.add(ol_id)
        
        # If no structured content found, extract text more systematically
        if not markdown_content:
            text = main_content.get_text(separator='\n', strip=True) or ""
            # Split into sections based on numbered sections or clear breaks
            sections = re.split(r'\n(?=\d+\.?\s+[A-Z])', text)
            
            for section in sections:
                section = section.strip()
                if len(section) > 50:  # Only include substantial sections
                    lines = section.split('\n')
                    
                    # Check if first line looks like a heading
                    first_line = lines[0].strip()
                    if (len(first_line) < 100 and 
                        (re.match(r'^\d+\.?\s+[A-Z]', first_line) or 
                         len(lines) > 1 and len(first_line.split()) <= 8)):
                        markdown_content.append(f"\n## {first_line}\n\n")
                        content_lines = lines[1:]
                    else:
                        content_lines = lines
                    
                    # Add content paragraphs
                    current_para = []
                    for line in content_lines:
                        line = line.strip()
                        if not line:
                            if current_para:
                                para_text = ' '.join(current_para)
                                if len(para_text) > 20:
                                    markdown_content.append(f"{para_text}\n\n")
                                current_para = []
                        else:
                            current_para.append(line)
                    
                    # Add final paragraph if exists
                    if current_para:
                        para_text = ' '.join(current_para)
                        if len(para_text) > 20:
                            markdown_content.append(f"{para_text}\n\n")
        
        return ''.join(markdown_content)
    
    def extract_paper(self, arxiv_id: str) -> dict:
        """
        Extract paper content and metadata.
        
        Args:
            arxiv_id: ArXiv ID of the paper
            
        Returns:
            Dictionary containing paper data
            
        Raises:
            requests.RequestException: If fetching fails
            ValueError: If parsing fails
        """
        try:
            print(f"Debug: Starting extraction for {arxiv_id}")
            url = self._get_html_url(arxiv_id)
            print(f"Debug: URL constructed: {url}")
            
            try:
                soup = self._fetch_html(url)
                print("Debug: HTML fetched successfully")
            except requests.RequestException as e:
                print(f"Debug: First URL failed: {e}")
                # Try alternative URL format
                normalized_id = self._normalize_arxiv_id(arxiv_id)
                alt_url = f"https://arxiv.org/html/{normalized_id}v1"
                print(f"Debug: Trying alternative URL: {alt_url}")
                soup = self._fetch_html(alt_url)
                url = alt_url
                print("Debug: Alternative URL worked")
            
            print("Debug: Starting title extraction")
            title = self._extract_title(soup)
            print(f"Debug: Title extracted: {title}")
            
            print("Debug: Starting authors extraction")
            authors = self._extract_authors(soup)
            print(f"Debug: Authors extracted: {authors}")
            
            print("Debug: Starting abstract extraction") 
            abstract = self._extract_abstract(soup)
            print(f"Debug: Abstract extracted: {len(abstract) if abstract else 0} chars")
            
            print("Debug: Starting content extraction")
            content = self._extract_main_content(soup)
            print(f"Debug: Content extracted: {len(content) if content else 0} chars")
            
            # Ensure all values are strings, not None
            result_data = {
                'arxiv_id': str(self._normalize_arxiv_id(arxiv_id) or arxiv_id),
                'url': str(url or 'No URL'),
                'title': str(title or 'Untitled Paper'),
                'authors': str(authors or 'Unknown Authors'),
                'abstract': str(abstract or ''),
                'content': str(content or 'No content available')
            }
            
            print("Debug: Successfully created result data")
            return result_data
            
        except Exception as e:
            # Add debugging information
            print(f"Debug: Exception caught: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"Error in extract_paper for {arxiv_id}: {type(e).__name__}: {e}")
    
    def to_markdown(self, paper_data: dict) -> str:
        """
        Convert paper data to markdown format.

        Args:
            paper_data: Dictionary containing paper data

        Returns:
            Markdown formatted string
        """
        markdown = []

        # Title with None-safety
        title = paper_data.get('title') or 'Untitled Paper'
        markdown.append(f"# {title}\n")

        # Metadata with None-safety
        arxiv_id = paper_data.get('arxiv_id') or 'Unknown ID'
        authors = paper_data.get('authors') or 'Unknown Authors'
        url = paper_data.get('url') or 'No URL'
        
        markdown.append(f"**ArXiv ID:** {arxiv_id}\n")
        markdown.append(f"**Authors:** {authors}\n")
        markdown.append(f"**Source:** {url}\n\n")

        # Abstract with None-safety
        abstract = paper_data.get('abstract') or ''
        if abstract:
            markdown.append("## Abstract\n\n")
            markdown.append(f"{abstract}\n\n")

        # Content with None-safety
        content = paper_data.get('content') or 'No content available'
        markdown.append("## Content\n\n")
        markdown.append(content)

        return ''.join(markdown)
    
    def extract_to_markdown(self, arxiv_id: str, output_file: Optional[str] = None) -> str:
        """
        Extract paper and save as markdown file.
        
        Args:
            arxiv_id: ArXiv ID of the paper
            output_file: Output file path (optional)
            
        Returns:
            Markdown content as string
            
        Raises:
            requests.RequestException: If fetching fails
            ValueError: If parsing fails
            IOError: If file writing fails
        """
        paper_data = self.extract_paper(arxiv_id)
        markdown_content = self.to_markdown(paper_data)
        
        if output_file:
            try:
                # Create directory if it doesn't exist
                output_dir = os.path.dirname(output_file)
                if output_dir:  # Only create directory if there's a directory component
                    os.makedirs(output_dir, exist_ok=True)
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(markdown_content)
                print(f"Paper saved to: {output_file}")
            except IOError as e:
                raise IOError(f"Failed to write file {output_file}: {e}")
        
        return markdown_content


# Example usage
if __name__ == "__main__":
    # Example usage
    extractor = ArxivExtractor()
    
    try:
        # Extract a paper
        arxiv_id = "2503.11926"
        markdown_content = extractor.extract_to_markdown(arxiv_id, f"{arxiv_id}.md")
        
        print(f"Successfully extracted paper {arxiv_id}")
        print(f"Content preview (first 500 chars):")
        print(markdown_content[:500] + "...")
        
    except Exception as e:
        print(f"Error: {e}")

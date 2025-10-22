"""Medium article scraper module."""

import re
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
from dataclasses import dataclass
from urllib.parse import urljoin


@dataclass
class MediumArticle:
    """Data class for Medium article content."""
    url: str
    title: str
    subtitle: Optional[str]
    author: Optional[str]
    published_date: Optional[str]
    content_html: str
    content_text: str
    images: List[str]
    reading_time: Optional[str]


class MediumScraper:
    """Scraper for Medium articles."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                          'AppleWebKit/537.36 (KHTML, like Gecko) '
                          'Chrome/120.0.0.0 Safari/537.36'
        })

    def fetch_article(self, url: str, include_images: bool = True) -> MediumArticle:
        """
        Fetch and parse a Medium article.

        Args:
            url: Medium article URL
            include_images: Whether to extract image URLs

        Returns:
            MediumArticle object with parsed content

        Raises:
            requests.RequestException: If fetching fails
            ValueError: If parsing fails
        """
        # Fetch the page
        response = self.session.get(url, timeout=30)
        response.raise_for_status()

        # Parse HTML
        soup = BeautifulSoup(response.text, 'lxml')

        # Extract article data
        title = self._extract_title(soup)
        subtitle = self._extract_subtitle(soup)
        author = self._extract_author(soup)
        published_date = self._extract_date(soup)
        reading_time = self._extract_reading_time(soup)

        # Extract content
        content_html, content_text = self._extract_content(soup)

        # Extract images if requested
        images = []
        if include_images:
            images = self._extract_images(soup, url)

        return MediumArticle(
            url=url,
            title=title or "Untitled Article",
            subtitle=subtitle,
            author=author,
            published_date=published_date,
            content_html=content_html,
            content_text=content_text,
            images=images,
            reading_time=reading_time
        )

    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article title."""
        # Try multiple selectors
        selectors = [
            ('h1', {}),
            ('meta', {'property': 'og:title'}),
            ('meta', {'name': 'twitter:title'}),
            ('title', {})
        ]

        for tag, attrs in selectors:
            element = soup.find(tag, attrs)
            if element:
                if tag == 'meta':
                    return element.get('content', '').strip()
                return element.get_text().strip()

        return None

    def _extract_subtitle(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article subtitle."""
        # Try h2 near the title or meta description
        subtitle = soup.find('h2', class_=re.compile('subtitle|description', re.I))
        if subtitle:
            return subtitle.get_text().strip()

        # Try meta description
        meta_desc = soup.find('meta', {'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '').strip()

        return None

    def _extract_author(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article author."""
        # Try meta tags
        author_meta = soup.find('meta', {'name': 'author'})
        if author_meta:
            return author_meta.get('content', '').strip()

        # Try article author link
        author_link = soup.find('a', {'rel': 'author'})
        if author_link:
            return author_link.get_text().strip()

        # Try data-* attributes
        author_elem = soup.find(attrs={'data-testid': 'authorName'})
        if author_elem:
            return author_elem.get_text().strip()

        return None

    def _extract_date(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract publication date."""
        # Try time tag
        time_elem = soup.find('time')
        if time_elem:
            return time_elem.get('datetime', time_elem.get_text()).strip()

        # Try meta tags
        date_meta = soup.find('meta', {'property': 'article:published_time'})
        if date_meta:
            return date_meta.get('content', '').strip()

        return None

    def _extract_reading_time(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract reading time if available."""
        # Medium usually shows reading time
        reading_time = soup.find(string=re.compile(r'\d+\s*min\s*read', re.I))
        if reading_time:
            return reading_time.strip()

        return None

    def _extract_content(self, soup: BeautifulSoup) -> tuple[str, str]:
        """
        Extract article content as both HTML and plain text.

        Returns:
            Tuple of (html_content, text_content)
        """
        # Find article content
        article = soup.find('article')
        if not article:
            # Fallback to main content area
            article = soup.find('main') or soup.find('div', class_=re.compile('article|content', re.I))

        if not article:
            raise ValueError("Could not find article content")

        # Remove unwanted elements
        for element in article.find_all(['script', 'style', 'nav', 'aside', 'header', 'footer']):
            element.decompose()

        # Get HTML content
        content_html = str(article)

        # Get text content
        content_text = article.get_text(separator=' ', strip=True)
        # Clean up excessive whitespace
        content_text = re.sub(r'\s+', ' ', content_text)

        return content_html, content_text

    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all image URLs from the article."""
        images = []
        article = soup.find('article') or soup.find('main')

        if article:
            for img in article.find_all('img'):
                src = img.get('src') or img.get('data-src')
                if src:
                    # Convert relative URLs to absolute
                    absolute_url = urljoin(base_url, src)
                    images.append(absolute_url)

        return images

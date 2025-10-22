"""Medium article scraper module with full content support."""

import re
import time
from bs4 import BeautifulSoup
from typing import List, Optional
from dataclasses import dataclass
from urllib.parse import urljoin

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager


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
    is_paywalled: bool = False
    paywall_message: Optional[str] = None


class MediumScraper:
    """Scraper for Medium articles using headless browser for full content."""

    def __init__(self, headless: bool = True):
        """
        Initialize the scraper with Selenium WebDriver.

        Args:
            headless: Run browser in headless mode (default: True)
        """
        self.headless = headless
        self.driver = None

    def _init_driver(self):
        """Initialize the Chrome WebDriver."""
        if self.driver is not None:
            return

        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        # Disable images for faster loading (we'll get them from HTML if needed)
        prefs = {
            'profile.managed_default_content_settings.images': 2
        }
        chrome_options.add_experimental_option('prefs', prefs)

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.set_page_load_timeout(30)

    def _close_driver(self):
        """Close the WebDriver."""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def fetch_article(self, url: str, include_images: bool = True) -> MediumArticle:
        """
        Fetch and parse a Medium article with full content.

        Args:
            url: Medium article URL
            include_images: Whether to extract image URLs

        Returns:
            MediumArticle object with parsed content

        Raises:
            TimeoutException: If page load times out
            ValueError: If parsing fails
        """
        try:
            # Initialize driver
            self._init_driver()

            # Navigate to the URL
            self.driver.get(url)

            # Wait for the article to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, 'article'))
                )
            except TimeoutException:
                # Some articles might not use <article> tag, so continue anyway
                pass

            # Scroll down multiple times to load lazy content
            self._scroll_to_load_content()

            # Give it a moment to settle
            time.sleep(2)

            # Get the fully rendered page source
            page_source = self.driver.page_source

            # Parse with BeautifulSoup
            soup = BeautifulSoup(page_source, 'lxml')

            # Extract article data
            title = self._extract_title(soup)
            subtitle = self._extract_subtitle(soup)
            author = self._extract_author(soup)
            published_date = self._extract_date(soup)
            reading_time = self._extract_reading_time(soup)

            # Check for paywall
            is_paywalled, paywall_message = self._detect_paywall(soup)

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
                reading_time=reading_time,
                is_paywalled=is_paywalled,
                paywall_message=paywall_message
            )

        finally:
            # Always close the driver
            self._close_driver()

    def _scroll_to_load_content(self):
        """Scroll down the page multiple times to trigger lazy loading."""
        # Get initial page height
        last_height = self.driver.execute_script("return document.body.scrollHeight")

        scroll_attempts = 0
        max_scrolls = 5

        while scroll_attempts < max_scrolls:
            # Scroll down to bottom
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

            # Wait for content to load
            time.sleep(1.5)

            # Calculate new scroll height
            new_height = self.driver.execute_script("return document.body.scrollHeight")

            # If height hasn't changed, we've reached the end
            if new_height == last_height:
                break

            last_height = new_height
            scroll_attempts += 1

        # Scroll back to top
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(0.5)

    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article title."""
        # Try multiple selectors specific to Medium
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
                    title = element.get('content', '').strip()
                else:
                    title = element.get_text().strip()

                # Clean up Medium's title format
                if ' | ' in title:
                    title = title.split(' | ')[0].strip()
                if ' — ' in title:
                    title = title.split(' — ')[0].strip()

                return title

        return None

    def _extract_subtitle(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article subtitle."""
        # Medium often uses h2 for subtitles right after h1
        h1 = soup.find('h1')
        if h1:
            h2 = h1.find_next('h2')
            if h2:
                return h2.get_text().strip()

        # Try meta description
        meta_desc = soup.find('meta', {'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '').strip()

        return None

    def _extract_author(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article author."""
        # Try multiple Medium-specific selectors
        selectors = [
            {'name': 'author'},  # meta tag
            {'property': 'author'},  # meta tag
        ]

        for attrs in selectors:
            author_meta = soup.find('meta', attrs)
            if author_meta:
                return author_meta.get('content', '').strip()

        # Try finding author link
        author_link = soup.find('a', {'rel': 'author'})
        if author_link:
            return author_link.get_text().strip()

        # Try data-* attributes (Medium uses these)
        author_elem = soup.find(attrs={'data-testid': re.compile('authorName', re.I)})
        if author_elem:
            return author_elem.get_text().strip()

        # Try finding in page structure
        author_text = soup.find(string=re.compile(r'Written by|By ', re.I))
        if author_text:
            match = re.search(r'(?:Written by|By)\s+([^·\n]+)', author_text)
            if match:
                return match.group(1).strip()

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
            match = re.search(r'\d+\s*min\s*read', reading_time, re.I)
            if match:
                return match.group(0).strip()

        return None

    def _extract_content(self, soup: BeautifulSoup) -> tuple[str, str]:
        """
        Extract article content as both HTML and plain text.

        Returns:
            Tuple of (html_content, text_content)
        """
        # Find article content - Medium uses <article> tag
        article = soup.find('article')

        if not article:
            # Fallback to main content area
            article = soup.find('main')

        if not article:
            # Last resort: look for large content div
            article = soup.find('div', class_=re.compile('article|content|post', re.I))

        if not article:
            raise ValueError("Could not find article content. The page structure may have changed.")

        # Clone the article to avoid modifying original
        article_copy = BeautifulSoup(str(article), 'lxml')

        # Remove unwanted elements
        for element in article_copy.find_all(['script', 'style', 'nav', 'aside', 'footer', 'iframe']):
            element.decompose()

        # Remove navigation/UI elements commonly found in Medium articles
        for element in article_copy.find_all(attrs={'class': re.compile('response|toolbar|follow|subscribe', re.I)}):
            element.decompose()

        # Get all paragraph and heading content
        # Medium uses data-selectable-paragraph attribute for actual content
        selectable_paragraphs = article_copy.find_all(attrs={'data-selectable-paragraph': ''})

        if selectable_paragraphs:
            # Filter out non-content elements (buttons, etc.)
            content_elements = [
                elem for elem in selectable_paragraphs
                if elem.name in ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'pre', 'figcaption']
            ]
        else:
            # Fallback to traditional approach
            content_elements = article_copy.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'blockquote', 'pre'])

        # Build clean HTML content
        content_html = ''.join(str(elem) for elem in content_elements)

        # Get text content from selectable paragraphs or full article
        if selectable_paragraphs:
            text_parts = [elem.get_text(strip=True) for elem in selectable_paragraphs if elem.get_text(strip=True)]
            content_text = ' '.join(text_parts)
        else:
            content_text = article_copy.get_text(separator=' ', strip=True)

        # Clean up excessive whitespace
        content_text = re.sub(r'\s+', ' ', content_text)

        return content_html, content_text

    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all image URLs from the article."""
        images = []
        article = soup.find('article') or soup.find('main')

        if article:
            for img in article.find_all('img'):
                # Medium uses various attributes for images
                src = (
                    img.get('src') or
                    img.get('data-src') or
                    img.get('data-lazy-src') or
                    img.get('srcset', '').split(',')[0].split()[0]  # Get first from srcset
                )

                if src and src.startswith('http'):
                    images.append(src)
                elif src:
                    # Convert relative URLs to absolute
                    absolute_url = urljoin(base_url, src)
                    images.append(absolute_url)

        return list(set(images))  # Remove duplicates

    def _detect_paywall(self, soup: BeautifulSoup) -> tuple[bool, Optional[str]]:
        """
        Detect if the article is behind a paywall.

        Returns:
            Tuple of (is_paywalled, paywall_message)
        """
        # Check for "Member-only story" indicator
        member_only = soup.find(string=re.compile(r'Member-only story', re.I))
        if member_only:
            return True, "This is a member-only story on Medium."

        # Check JSON-LD schema data
        schema_script = soup.find('script', {'type': 'application/ld+json'})
        if schema_script:
            try:
                import json
                schema_data = json.loads(schema_script.string)
                if isinstance(schema_data, dict):
                    if schema_data.get('isAccessibleForFree') == False:
                        return True, "This article requires a Medium membership to read in full."
            except (json.JSONDecodeError, AttributeError):
                pass

        # Check for paywall message text
        paywall_text = soup.find(string=re.compile(r'available to.*members only', re.I))
        if paywall_text:
            # Try to extract the full message
            parent = paywall_text.find_parent()
            if parent:
                message = parent.get_text(strip=True)
                return True, message

        # Check for metered content class
        metered_content = soup.find(class_=re.compile('meteredContent', re.I))
        if metered_content:
            # Check if there's very little content (indicates paywall)
            paragraphs = soup.find_all('p', class_=re.compile('pw-post-body-paragraph', re.I))
            if len(paragraphs) < 5:  # Arbitrary threshold
                return True, "This article appears to have limited free content (Member paywall detected)."

        return False, None

    def __del__(self):
        """Cleanup when object is destroyed."""
        self._close_driver()

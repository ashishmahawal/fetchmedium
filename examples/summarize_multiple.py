#!/usr/bin/env python3
"""
Summarize Multiple Articles

This script fetches multiple Medium articles and generates
a consolidated summary document.
"""

import sys
from pathlib import Path

# Add parent directory to path to import fetchmedium
sys.path.insert(0, str(Path(__file__).parent.parent))

from fetchmedium.scraper import MediumScraper
from fetchmedium.summarizer import ArticleSummarizer
from fetchmedium.utils import calculate_reading_time


def main():
    # List of article URLs to summarize
    urls = [
        # Add your Medium URLs here
        # "https://medium.com/@author/article-1",
        # "https://medium.com/@author/article-2",
    ]

    if not urls:
        print("Please add URLs to the 'urls' list in this script")
        sys.exit(1)

    # Initialize scraper and summarizer
    scraper = MediumScraper()
    summarizer = ArticleSummarizer()

    print("=" * 80)
    print("MEDIUM ARTICLES SUMMARY REPORT")
    print("=" * 80)
    print()

    # Process each URL
    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] Processing: {url}")
        print("-" * 80)

        try:
            # Fetch article
            article = scraper.fetch_article(url, include_images=False)

            # Generate summary
            summary = summarizer.summarize(article, style='concise')

            # Display summary
            print(f"\nTitle: {summary['title']}")
            print(f"Author: {summary['author']}")
            print(f"Reading Time: {summary['reading_time']}")
            print(f"\nSummary:")
            print(summary['summary'])
            print()

        except Exception as e:
            print(f"Error processing {url}: {str(e)}")
            continue

    print("=" * 80)
    print("Report complete!")
    print("=" * 80)


if __name__ == '__main__':
    main()

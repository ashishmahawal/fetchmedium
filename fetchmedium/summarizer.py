"""AI-powered article summarizer using Claude API."""

import os
from typing import Dict, Optional
from anthropic import Anthropic
from .scraper import MediumArticle


class ArticleSummarizer:
    """Generate AI-powered summaries of Medium articles."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize summarizer with Claude API.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Anthropic API key not found. Set ANTHROPIC_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self.client = Anthropic(api_key=self.api_key)

    def summarize(
        self,
        article: MediumArticle,
        max_tokens: int = 1024,
        style: str = "concise"
    ) -> Dict[str, str]:
        """
        Generate an AI summary of the article.

        Args:
            article: MediumArticle object
            max_tokens: Maximum tokens for summary
            style: Summary style - 'concise', 'detailed', or 'bullet'

        Returns:
            Dictionary with summary components
        """
        # Build prompt based on style
        prompt = self._build_prompt(article, style)

        # Call Claude API
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=max_tokens,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        # Extract response
        summary_text = message.content[0].text

        # Parse the response
        return self._parse_summary(summary_text, article)

    def _build_prompt(self, article: MediumArticle, style: str) -> str:
        """Build the prompt for Claude based on summary style."""
        style_instructions = {
            "concise": "Provide a concise 2-3 paragraph summary focusing on the main points and key takeaways.",
            "detailed": "Provide a detailed summary covering all major sections, arguments, and conclusions. Use multiple paragraphs.",
            "bullet": "Provide a bullet-point summary with:\n- Main thesis/argument\n- 3-5 key points\n- Conclusion/takeaway"
        }

        instruction = style_instructions.get(style, style_instructions["concise"])

        prompt = f"""I need you to summarize the following Medium article.

Title: {article.title}
{f"Subtitle: {article.subtitle}" if article.subtitle else ""}
{f"Author: {article.author}" if article.author else ""}

Article Content:
{article.content_text[:8000]}  # Limit to avoid token limits

Instructions:
{instruction}

Please provide a well-structured summary that captures the essence of the article."""

        return prompt

    def _parse_summary(self, summary_text: str, article: MediumArticle) -> Dict[str, str]:
        """Parse the summary response into structured components."""
        return {
            "title": article.title,
            "author": article.author or "Unknown",
            "url": article.url,
            "summary": summary_text.strip(),
            "reading_time": article.reading_time or "Unknown"
        }

    def format_for_console(self, summary_data: Dict[str, str]) -> str:
        """
        Format summary for beautiful console display.

        Args:
            summary_data: Summary dictionary

        Returns:
            Formatted string for console output
        """
        lines = [
            "=" * 80,
            f"ARTICLE SUMMARY",
            "=" * 80,
            "",
            f"Title: {summary_data['title']}",
            f"Author: {summary_data['author']}",
            f"Reading Time: {summary_data['reading_time']}",
            f"URL: {summary_data['url']}",
            "",
            "-" * 80,
            "SUMMARY",
            "-" * 80,
            "",
            summary_data['summary'],
            "",
            "=" * 80,
        ]
        return "\n".join(lines)

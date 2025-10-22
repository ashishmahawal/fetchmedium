"""Utility functions for FetchMedium."""

import re
from pathlib import Path
from typing import Optional


def calculate_reading_time(text: str, words_per_minute: int = 200) -> int:
    """
    Calculate estimated reading time in minutes.

    Args:
        text: The article text
        words_per_minute: Average reading speed (default: 200 wpm)

    Returns:
        Estimated reading time in minutes
    """
    # Remove extra whitespace and count words
    words = len(re.findall(r'\w+', text))
    minutes = max(1, round(words / words_per_minute))
    return minutes


def sanitize_filename(title: str) -> str:
    """
    Convert article title to a safe filename.

    Args:
        title: Article title

    Returns:
        Sanitized filename
    """
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', title)
    # Replace spaces with underscores
    filename = re.sub(r'\s+', '_', filename.strip())
    # Limit length
    filename = filename[:100]
    return filename


def get_output_path(output: Optional[str], title: str) -> Path:
    """
    Determine the output path for the PDF file.

    Args:
        output: User-specified output path (file or directory)
        title: Article title for default filename

    Returns:
        Path object for the output file
    """
    if output:
        path = Path(output)
        # If it's a directory, append the filename
        if path.is_dir():
            filename = f"{sanitize_filename(title)}.pdf"
            return path / filename
        # If parent doesn't exist, create it
        elif not path.parent.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
        return path
    else:
        # Use current directory
        filename = f"{sanitize_filename(title)}.pdf"
        return Path.cwd() / filename


def format_filesize(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes: File size in bytes

    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

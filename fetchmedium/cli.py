"""Main CLI interface for FetchMedium."""

import os
import sys
import click
from pathlib import Path
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from .scraper import MediumScraper
from .pdf_generator import PDFGenerator
from .summarizer import ArticleSummarizer
from .utils import calculate_reading_time, get_output_path, format_filesize


# Load environment variables
load_dotenv()

console = Console()


@click.command()
@click.argument('url')
@click.option(
    '--output', '-o',
    type=click.Path(),
    help='Output path for PDF file (file or directory)'
)
@click.option(
    '--summarize', '-s',
    is_flag=True,
    help='Display AI-powered summary in console instead of generating PDF'
)
@click.option(
    '--both', '-b',
    is_flag=True,
    help='Generate PDF AND display summary'
)
@click.option(
    '--no-images',
    is_flag=True,
    help='Skip images (faster processing, smaller PDF)'
)
@click.option(
    '--font-size',
    type=int,
    default=12,
    help='PDF font size in points (default: 12)'
)
@click.option(
    '--margin',
    type=str,
    default='2cm',
    help='PDF margins (e.g., "2cm", "1in") - applied to all sides'
)
@click.option(
    '--summary-style',
    type=click.Choice(['concise', 'detailed', 'bullet'], case_sensitive=False),
    default='concise',
    help='Summary style: concise, detailed, or bullet points'
)
@click.option(
    '--api-key',
    type=str,
    envvar='ANTHROPIC_API_KEY',
    help='Anthropic API key for AI summarization'
)
def main(url, output, summarize, both, no_images, font_size, margin, summary_style, api_key):
    """
    FetchMedium - Fetch, save, and summarize Medium articles.

    URL: The Medium article URL to fetch

    Examples:

        # Save article as PDF in current directory
        fetchmedium https://medium.com/article-url

        # Save to specific location
        fetchmedium https://medium.com/article-url -o ~/Documents/

        # Display AI summary in console
        fetchmedium https://medium.com/article-url --summarize

        # Generate PDF and show summary
        fetchmedium https://medium.com/article-url --both

        # Customize PDF styling
        fetchmedium https://medium.com/article-url --font-size 14 --margin 1.5cm
    """
    try:
        # Validate URL
        if not url.startswith('http'):
            console.print("[red]Error: Please provide a valid URL[/red]")
            sys.exit(1)

        # Determine what operations to perform
        generate_pdf = not summarize or both
        show_summary = summarize or both

        # Show banner
        console.print(Panel.fit(
            "[bold cyan]FetchMedium[/bold cyan]\n"
            "Fetch and process Medium articles",
            border_style="cyan"
        ))

        # Step 1: Fetch article
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Fetching article...", total=None)

            scraper = MediumScraper()
            include_images = not no_images and generate_pdf
            article = scraper.fetch_article(url, include_images=include_images)

            progress.update(task, description="[green]Article fetched successfully!")

        # Display article info
        info_table = Table(show_header=False, box=None, padding=(0, 2))
        info_table.add_column("Field", style="cyan")
        info_table.add_column("Value", style="white")

        info_table.add_row("Title", article.title)
        if article.author:
            info_table.add_row("Author", article.author)
        if article.published_date:
            info_table.add_row("Published", article.published_date)

        # Calculate reading time from content
        estimated_time = calculate_reading_time(article.content_text)
        reading_time_display = article.reading_time or f"{estimated_time} min read"
        info_table.add_row("Reading Time", reading_time_display)

        if include_images and article.images:
            info_table.add_row("Images Found", str(len(article.images)))

        console.print("\n")
        console.print(info_table)
        console.print("\n")

        # Display paywall warning if detected
        if article.is_paywalled:
            console.print(Panel(
                f"[yellow]⚠️  Paywall Detected[/yellow]\n\n"
                f"{article.paywall_message}\n\n"
                f"[dim]Note: Only the preview/free portion of this article can be extracted. "
                f"For full access, you'll need a Medium membership or the author may need to share a friend link.[/dim]",
                border_style="yellow",
                title="[bold yellow]Limited Content[/bold yellow]"
            ))
            console.print("\n")

        # Step 2: Generate PDF if requested
        if generate_pdf:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("Generating PDF...", total=None)

                # Get output path
                output_path = get_output_path(output, article.title)

                # Create PDF generator with custom styling
                pdf_gen = PDFGenerator(
                    font_size=font_size,
                    margin_top=margin,
                    margin_bottom=margin,
                    margin_left=margin,
                    margin_right=margin
                )

                # Generate PDF
                pdf_path = pdf_gen.generate(
                    article,
                    output_path,
                    include_images=not no_images
                )

                progress.update(task, description="[green]PDF generated successfully!")

            # Show PDF info
            file_size = pdf_path.stat().st_size
            console.print(f"[green]✓[/green] PDF saved to: [bold]{pdf_path}[/bold]")
            console.print(f"  File size: {format_filesize(file_size)}")
            console.print("\n")

        # Step 3: Generate and display summary if requested
        if show_summary:
            # Check for API key
            if not api_key:
                console.print(
                    "[yellow]Warning: ANTHROPIC_API_KEY not found. "
                    "Set it in .env file or pass --api-key[/yellow]"
                )
                sys.exit(1)

            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("Generating AI summary...", total=None)

                summarizer = ArticleSummarizer(api_key=api_key)
                summary_data = summarizer.summarize(
                    article,
                    style=summary_style
                )

                progress.update(task, description="[green]Summary generated!")

            # Display summary in a beautiful format
            console.print("\n")
            console.print(Panel(
                f"[bold]{summary_data['title']}[/bold]\n\n"
                f"[dim]By {summary_data['author']} • {summary_data['reading_time']}[/dim]\n\n"
                f"{summary_data['summary']}\n\n"
                f"[dim]Source: {summary_data['url']}[/dim]",
                title="[bold cyan]Article Summary[/bold cyan]",
                border_style="cyan",
                padding=(1, 2)
            ))
            console.print("\n")

        # Success message
        console.print("[green]✓ Done![/green]")

    except ValueError as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Unexpected error: {str(e)}[/red]")
        if os.getenv('DEBUG'):
            raise
        sys.exit(1)


if __name__ == '__main__':
    main()

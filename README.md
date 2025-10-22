# FetchMedium

A powerful CLI tool to fetch, save, and summarize Medium articles with AI. Transform Medium articles into beautiful PDFs or get instant AI-powered summaries in your terminal.

## Features

- **Fetch Medium Articles**: Scrape any Medium article with a single command
- **Beautiful PDFs**: Generate professionally styled PDFs with customizable formatting
- **AI Summaries**: Get intelligent summaries using Claude AI
- **Console Display**: Read summaries directly in your terminal with beautiful formatting
- **Paywall Detection**: Automatically detects member-only articles and warns you
- **Image Support**: Include or exclude images based on your needs
- **Custom Styling**: Adjust font size, margins, and more
- **Reading Time**: Automatic reading time calculation
- **Flexible Output**: Save to current directory or specify custom locations

## ⚠️ Important Limitation

**Medium Paywall**: This tool can only extract content that Medium makes publicly available. For member-only articles (articles behind Medium's paywall), only the preview/teaser content will be extracted. The tool will detect paywalled articles and display a clear warning.

**Works best with:**
- Free/public Medium articles
- Articles shared via "friend links"
- Your own Medium drafts/stories

**Limited content for:**
- Member-only articles (shows preview only)
- Paywalled content

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Google Chrome or Chromium browser (automatically managed by webdriver-manager)

### Install from source

```bash
# Clone the repository
git clone https://github.com/ashishmahawal/fetchmedium.git
cd fetchmedium

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .

# Note: Chrome WebDriver will be automatically downloaded on first use
```

### Dependencies

The tool uses these main libraries:
- `click` - CLI framework
- `selenium` & `beautifulsoup4` - Full article scraping with headless browser
- `weasyprint` - PDF generation
- `anthropic` - AI summarization
- `rich` - Beautiful terminal output

**Note:** The tool uses Selenium with Chrome in headless mode to fetch complete article content (not just previews). The Chrome WebDriver is automatically downloaded and managed by `webdriver-manager`.

## Setup

### API Key for AI Summaries

To use the AI summarization feature, you need an Anthropic API key:

1. Get your API key from [Anthropic Console](https://console.anthropic.com/)
2. Create a `.env` file in your project directory:

```bash
cp .env.example .env
```

3. Add your API key to `.env`:

```
ANTHROPIC_API_KEY=your_api_key_here
```

Alternatively, pass the API key directly:
```bash
fetchmedium <url> --summarize --api-key your_api_key_here
```

## Usage

### Basic Commands

**Save article as PDF (default behavior):**
```bash
fetchmedium https://medium.com/@author/article-title
```

**Display AI summary in console:**
```bash
fetchmedium https://medium.com/@author/article-title --summarize
```

**Generate PDF AND show summary:**
```bash
fetchmedium https://medium.com/@author/article-title --both
```

### Custom Output Location

**Save to specific directory:**
```bash
fetchmedium https://medium.com/@author/article-title -o ~/Documents/
```

**Save with custom filename:**
```bash
fetchmedium https://medium.com/@author/article-title -o ~/Documents/my-article.pdf
```

### PDF Styling Options

**Adjust font size:**
```bash
fetchmedium https://medium.com/@author/article-title --font-size 14
```

**Custom margins:**
```bash
fetchmedium https://medium.com/@author/article-title --margin 1.5cm
```

**Combine styling options:**
```bash
fetchmedium https://medium.com/@author/article-title --font-size 16 --margin 2.5cm
```

### Image Handling

**Skip images (faster, smaller file):**
```bash
fetchmedium https://medium.com/@author/article-title --no-images
```

### Summary Styles

**Concise summary (default):**
```bash
fetchmedium https://medium.com/@author/article-title -s
```

**Detailed summary:**
```bash
fetchmedium https://medium.com/@author/article-title -s --summary-style detailed
```

**Bullet-point summary:**
```bash
fetchmedium https://medium.com/@author/article-title -s --summary-style bullet
```

## Command Reference

```
Usage: fetchmedium [OPTIONS] URL

  FetchMedium - Fetch, save, and summarize Medium articles.

Arguments:
  URL                     The Medium article URL to fetch

Options:
  -o, --output PATH       Output path for PDF file (file or directory)
  -s, --summarize         Display AI-powered summary in console
  -b, --both              Generate PDF AND display summary
  --no-images             Skip images (faster processing, smaller PDF)
  --font-size INTEGER     PDF font size in points (default: 12)
  --margin TEXT           PDF margins (e.g., "2cm", "1in")
  --summary-style CHOICE  Summary style: concise, detailed, or bullet
  --api-key TEXT          Anthropic API key for AI summarization
  --help                  Show this message and exit
```

## Examples

### Example 1: Quick PDF Generation
```bash
fetchmedium https://medium.com/better-programming/article-title
```
Output: Creates `article-title.pdf` in current directory

### Example 2: Console Summary
```bash
fetchmedium https://medium.com/towards-data-science/ml-article --summarize
```
Output: Displays AI summary in terminal

### Example 3: Research Workflow
```bash
fetchmedium https://medium.com/article \
  --both \
  -o ~/Research/papers/ \
  --font-size 11 \
  --summary-style detailed
```
Output: PDF saved to ~/Research/papers/ + summary displayed

### Example 4: Quick Read (No Images)
```bash
fetchmedium https://medium.com/long-article \
  --no-images \
  -o ~/QuickReads/
```
Output: Smaller PDF without images for faster reading

## How It Works

1. **Full Content Scraping**: Uses Selenium with headless Chrome to fetch complete articles:
   - Renders JavaScript to get full content (not just previews)
   - Scrolls through the page to load lazy-loaded content
   - Extracts title, subtitle, author, and publication date
   - Captures complete article content (HTML and text)
   - Downloads images (if requested)
   - Retrieves all metadata

2. **PDF Generation**: Creates a beautifully formatted PDF with:
   - Professional typography
   - Customizable styling
   - Proper image placement
   - Metadata header

3. **AI Summarization**: Uses Claude AI to:
   - Analyze the article content
   - Generate intelligent summaries
   - Extract key points and takeaways

## Project Structure

```
fetchmedium/
├── fetchmedium/
│   ├── __init__.py          # Package initialization
│   ├── cli.py               # Main CLI interface
│   ├── scraper.py           # Medium article scraper
│   ├── pdf_generator.py     # PDF generation with styling
│   ├── summarizer.py        # AI summarization
│   └── utils.py             # Helper functions
├── setup.py                 # Package setup
├── requirements.txt         # Dependencies
├── README.md               # This file
├── .env.example            # Environment variable template
└── .gitignore              # Git ignore rules
```

## Troubleshooting

### WeasyPrint Installation Issues

WeasyPrint requires some system libraries:

**macOS:**
```bash
brew install python3 cairo pango gdk-pixbuf libffi
```

**Ubuntu/Debian:**
```bash
sudo apt-get install python3-dev python3-pip python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
```

**Windows:**
Download GTK3 installer from [GTK website](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer)

### API Key Issues

If you get "API key not found" error:
1. Check that `.env` file exists in the project directory
2. Verify `ANTHROPIC_API_KEY` is set correctly
3. Try passing the key directly with `--api-key`

### Paywalled Articles (Member-Only Content)

**Important:** Medium has member-only articles that are behind a paywall. FetchMedium will detect these and extract only the available preview content.

**What happens with paywalled articles:**
- The tool will display a clear warning that the article is member-only
- Only the preview/free portion will be saved to PDF or summarized
- Full content requires a Medium membership

**Solutions:**
1. **Medium Membership**: Subscribe to Medium to access member-only content
2. **Friend Links**: Ask the author for a "friend link" (these bypass the paywall)
3. **Free Articles**: Look for the article on the author's personal blog or other platforms

**How to identify paywalled articles:**
- Look for "Member-only story" badge on Medium
- FetchMedium will automatically detect and warn you
- The tool shows exactly what limitation exists

The tool works perfectly for:
- Free/public Medium articles
- Articles shared via friend links
- Stories published on custom domains

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - see LICENSE file for details

## Credits

Built with:
- [Click](https://click.palletsprojects.com/) - CLI framework
- [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) - Web scraping
- [WeasyPrint](https://weasyprint.org/) - PDF generation
- [Anthropic Claude](https://www.anthropic.com/) - AI summarization
- [Rich](https://rich.readthedocs.io/) - Terminal formatting

## Support

If you encounter any issues or have questions:
- Open an issue on GitHub
- Check the troubleshooting section above
- Review the command reference

---

**Happy reading!** Made with ❤️ for efficient content consumption.

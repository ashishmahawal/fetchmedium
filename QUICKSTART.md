# Quick Start Guide

Get started with FetchMedium in 5 minutes!

**Important:** FetchMedium uses a headless Chrome browser to fetch complete Medium articles (not just previews). Make sure you have Google Chrome or Chromium installed on your system.

## 1. Installation

```bash
# Navigate to the project directory
cd fetchmedium

# Install dependencies
pip install -r requirements.txt

# Install the tool
pip install -e .
```

## 2. Setup API Key (for AI summaries)

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Anthropic API key
# Get your key from: https://console.anthropic.com/
```

Edit `.env`:
```
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key-here
```

## 3. Your First Command

**Save a Medium article as PDF:**
```bash
fetchmedium https://medium.com/@example/article-title
```

That's it! You'll get a beautiful PDF in your current directory.

## 4. Try AI Summaries

```bash
fetchmedium https://medium.com/@example/article-title --summarize
```

You'll see an AI-generated summary directly in your terminal!

## Common Use Cases

### Research & Study
```bash
# Save technical articles for offline reading
fetchmedium https://medium.com/technical-article -o ~/Research/
```

### Quick Consumption
```bash
# Get the key points without reading the full article
fetchmedium https://medium.com/long-article --summarize --summary-style bullet
```

### Archiving
```bash
# Save multiple articles with summaries
fetchmedium https://medium.com/article1 --both -o ~/Archive/
fetchmedium https://medium.com/article2 --both -o ~/Archive/
```

### Mobile Reading
```bash
# Create smaller PDFs without images for mobile devices
fetchmedium https://medium.com/article --no-images
```

## Tips

1. **Bookmark the command**: Create an alias in your shell:
   ```bash
   alias fm='fetchmedium'
   ```

2. **Batch processing**: Create a script to process multiple URLs:
   ```bash
   #!/bin/bash
   while read url; do
     fetchmedium "$url" -o ~/MediumArchive/
   done < urls.txt
   ```

3. **Custom styling**: Adjust for your reading preference:
   ```bash
   fetchmedium <url> --font-size 14 --margin 3cm
   ```

## Next Steps

- Read the full [README.md](README.md) for all features
- Check [Troubleshooting](#troubleshooting) if you encounter issues
- Explore different summary styles: `concise`, `detailed`, `bullet`

## Troubleshooting

**Can't install WeasyPrint?**
- macOS: `brew install cairo pango gdk-pixbuf libffi`
- Ubuntu: `sudo apt-get install libcairo2 libpango-1.0-0`

**API key not working?**
- Make sure `.env` file is in the same directory where you run the command
- Or pass it directly: `--api-key your-key`

**Article not found?**
- Some articles may be behind Medium's paywall
- Try using a "friend link" if available

---

Happy reading! 📚

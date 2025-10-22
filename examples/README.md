# Examples

This directory contains example scripts and usage patterns for FetchMedium.

## Scripts

### 1. batch_process.sh

Process multiple Medium articles from a text file.

**Setup:**
```bash
chmod +x batch_process.sh
```

**Usage:**
```bash
# Create a file with URLs (one per line)
echo "https://medium.com/@author/article-1" >> my_urls.txt
echo "https://medium.com/@author/article-2" >> my_urls.txt

# Process all URLs
./batch_process.sh my_urls.txt ~/MediumArchive/
```

The script will:
- Process each URL sequentially
- Save PDFs without images (for faster processing)
- Add a 2-second delay between requests
- Show progress for each article

### 2. summarize_multiple.py

Generate summaries for multiple articles in a single report.

**Setup:**
1. Edit the script and add your URLs to the `urls` list
2. Make sure your `ANTHROPIC_API_KEY` is set in `.env`

**Usage:**
```bash
python summarize_multiple.py
```

The script will:
- Fetch all articles
- Generate AI summaries
- Create a consolidated summary report
- Handle errors gracefully

### 3. urls.txt

Template file for storing Medium URLs for batch processing.

**Format:**
```
# Comments start with #
https://medium.com/@author/article-1
https://medium.com/@author/article-2

# You can organize by topic
# AI and Machine Learning articles:
https://medium.com/towards-data-science/article
```

## Custom Workflows

### Research Workflow

Save articles with summaries for research:

```bash
#!/bin/bash
# research_workflow.sh

TOPIC="machine-learning"
OUTPUT="~/Research/$TOPIC"

while read url; do
    fetchmedium "$url" \
        --both \
        -o "$OUTPUT" \
        --font-size 11 \
        --summary-style detailed
done < "${TOPIC}_urls.txt"
```

### Daily Reading List

Create a daily reading list with summaries:

```bash
#!/bin/bash
# daily_reading.sh

DATE=$(date +%Y-%m-%d)
OUTPUT="~/Reading/$DATE"

mkdir -p "$OUTPUT"

# Get summaries only (no PDFs)
while read url; do
    fetchmedium "$url" --summarize >> "$OUTPUT/summaries.txt"
    echo -e "\n---\n" >> "$OUTPUT/summaries.txt"
done < todays_urls.txt

echo "Daily summaries saved to: $OUTPUT/summaries.txt"
```

### Archive Builder

Build a searchable archive:

```bash
#!/bin/bash
# archive_builder.sh

ARCHIVE="~/MediumArchive"
mkdir -p "$ARCHIVE"

while read url; do
    # Extract article slug for organized naming
    slug=$(echo "$url" | sed 's/.*\///' | sed 's/-[a-f0-9]*$//')

    fetchmedium "$url" \
        -o "$ARCHIVE/${slug}.pdf" \
        --font-size 12 \
        --margin 2cm
done < archive_urls.txt

# Create an index
ls -lh "$ARCHIVE"/*.pdf > "$ARCHIVE/index.txt"
```

## Tips

1. **Organize by topic**: Create separate URL files for different topics
2. **Use consistent naming**: Name your URL files descriptively
3. **Add delays**: When processing many URLs, add delays to be respectful
4. **Error handling**: Check exit codes and log failures
5. **Backup URLs**: Keep your URL lists in version control

## Contributing

Have a useful script or workflow? Feel free to contribute!

1. Add your script to this directory
2. Update this README with usage instructions
3. Submit a pull request

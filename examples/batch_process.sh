#!/bin/bash

# Batch Process Medium Articles
# This script processes multiple Medium URLs from a file

set -e

# Check if urls file is provided
if [ "$#" -lt 1 ]; then
    echo "Usage: $0 <urls_file> [output_directory]"
    echo "Example: $0 urls.txt ~/MediumArchive/"
    exit 1
fi

URLS_FILE=$1
OUTPUT_DIR=${2:-"./output"}

# Create output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR"

echo "FetchMedium Batch Processing"
echo "============================"
echo "URLs file: $URLS_FILE"
echo "Output directory: $OUTPUT_DIR"
echo ""

# Counter for progress
total=$(wc -l < "$URLS_FILE")
current=0

# Process each URL
while IFS= read -r url; do
    # Skip empty lines and comments
    [[ -z "$url" || "$url" =~ ^# ]] && continue

    current=$((current + 1))
    echo "[$current/$total] Processing: $url"

    # Fetch and save the article
    fetchmedium "$url" -o "$OUTPUT_DIR" --no-images

    echo "✓ Completed"
    echo ""

    # Small delay to be respectful to the server
    sleep 2
done < "$URLS_FILE"

echo "============================"
echo "✓ All done! Processed $current articles"
echo "PDFs saved to: $OUTPUT_DIR"

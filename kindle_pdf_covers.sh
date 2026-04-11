#!/bin/bash
# kindle_pdf_covers.sh
# Converts PDFs to AZW3 with the first page as cover art
# Usage: ./kindle_pdf_covers.sh /media/$USER/Kindle/documents

set -e

DOCS_DIR="${1:-}"

if [[ -z "$DOCS_DIR" ]]; then
  echo "Usage: $0 <kindle-documents-dir>"
  echo "Example: $0 /media/$USER/Kindle/documents"
  exit 1
fi

if [[ ! -d "$DOCS_DIR" ]]; then
  echo "Error: Directory not found: $DOCS_DIR"
  exit 1
fi

# Check dependencies
for cmd in pdftoppm convert ebook-convert; do
  if ! command -v "$cmd" &>/dev/null; then
    echo "Missing dependency: $cmd"
    [[ "$cmd" == "pdftoppm" ]] && echo "  -> Install with: sudo apt install poppler-utils"
    [[ "$cmd" == "convert" ]] && echo "  -> Install with: sudo apt install imagemagick"
    [[ "$cmd" == "ebook-convert" ]] && echo "  -> Install with: sudo apt install calibre"
    exit 1
  fi
done

TMPDIR=$(mktemp -d)
trap 'rm -rf "$TMPDIR"' EXIT

shopt -s nullglob
PDFS=("$DOCS_DIR"/*.pdf)

if [[ ${#PDFS[@]} -eq 0 ]]; then
  echo "No PDFs found in: $DOCS_DIR"
  exit 0
fi

echo "Found ${#PDFS[@]} PDF(s) in $DOCS_DIR"
echo ""

for PDF in "${PDFS[@]}"; do
  BASENAME=$(basename "$PDF" .pdf)
  AZW3="$DOCS_DIR/$BASENAME.azw3"

  if [[ -f "$AZW3" ]]; then
    echo "Skipping '$BASENAME' — AZW3 already exists"
    continue
  fi

  echo "Processing: $BASENAME"

  COVER_PPM="$TMPDIR/cover"
  COVER_JPG="$TMPDIR/cover.jpg"

  # Extract first page as image
  pdftoppm -f 1 -l 1 -r 150 "$PDF" "$COVER_PPM" 2>/dev/null
  PPM_FILE=$(ls "$TMPDIR"/cover-*.ppm 2>/dev/null | head -1)

  if [[ -z "$PPM_FILE" ]]; then
    echo "  Warning: Could not extract cover from '$BASENAME', skipping"
    continue
  fi

  convert "$PPM_FILE" "$COVER_JPG"
  rm -f "$PPM_FILE"

  # Convert to AZW3 with cover
  ebook-convert "$PDF" "$AZW3" --cover "$COVER_JPG" --output-profile kindle_pw3 2>/dev/null \
    && echo "  Done -> $BASENAME.azw3" \
    || echo "  Error converting '$BASENAME'"

  rm -f "$COVER_JPG"
done

echo ""
echo "All done. Eject and reconnect your Kindle to let it re-index."
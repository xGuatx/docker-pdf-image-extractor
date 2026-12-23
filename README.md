# PDF Image Extractor - Docker Tool

Converts every page of a PDF into a 600 DPI PNG, then stacks the pages three by three into tall images.

## Prerequisites

- Docker with Docker Compose

## Usage

```bash
mkdir -p input output
cp my_file.pdf input/

# Process every PDF found in input/
docker compose run --rm --build pdf-extractor

# Or only one of them
docker compose run --rm pdf-extractor python pdfto3image.py input/my_file.pdf
```

## Output

```
output/my_file/images_pages/page_001.png          one image per page
output/my_file/images_concatenees/concat_01.png   pages 1 to 3, stacked vertically
```

Pages are rendered one at a time, so memory does not grow with the length of the PDF.
A PDF that cannot be read is reported and skipped; the exit code is then 1.

The container runs as root: on Linux, the files in `output/` belong to root.

## Without Docker

Requires Python 3 and `poppler-utils` (`pdftoppm`, `pdfinfo`).

```bash
pip install -r requirements.txt
python pdfto3image.py input/my_file.pdf
```

Resolution and group size are the `DPI` and `GROUP_SIZE` constants of `pdfto3image.py`.

## License

MIT - see [LICENSE](LICENSE).

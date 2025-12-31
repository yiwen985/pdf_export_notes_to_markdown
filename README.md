## pdf_export_notes_to_markdown

This program extracts annotations from PDF files using [pdfannots](https://github.com/0xabu/pdfannots).

This program wraps the following command:

```shell
# `my_doc.pdf` -> `my_doc.md`
pdfannots --no-group -f md -o my_doc.md my_doc.pdf
```

## Installation

```shell
pip install pdf_export_notes_to_markdown
```

## Usage

```shell
pdf_export_notes_to_markdown pdf_files
```
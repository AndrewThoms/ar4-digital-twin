# J2 Datasheet OCR Provenance

## Original document

- Manufacturer: StepperOnline
- Model: 23HS22-2804D-YGS50-AR4
- Drawing date: 2023-02-13
- Original: j2-motor-datasheet.pdf
- SHA256:
  24e8bf5e826ca5adb2af8d948efdf8ecfd09c62dfe10fc90b75a8e79d1a8d878
- Original PDF contains no searchable text.

## OCR derivative

- File: j2-motor-datasheet-ocr.pdf
- Conversion date: 2026-11-29
- OCRmyPDF: 15.2.0
- Tesseract: 5.3.4
- Resolution: 600 DPI
- Page segmentation mode: 11
- SHA256:
  4491c267bbf8450aa69e7cdd73ae1dfda293153073bd444d6752531434143310

## Conversion command

    ocrmypdf --force-ocr --oversample 600 \
      --tesseract-pagesegmode 11 \
      --output-type pdf --optimize 0 \
      j2-motor-datasheet.pdf \
      j2-motor-datasheet-ocr.pdf

## Verification

- Default 400 DPI OCR misread holding torque.
- Default 600 DPI OCR retained the same error.
- PSM 11 correctly recognized 1.02[9.03].
- All seven target numerical values visually verified.
- All seven table evidence locations verified.
- Original manufacturer PDF remains unchanged.

## Limitations

- Unrelated OCR symbols may remain inaccurate.
- Original manufacturer drawing is authoritative.
- Course acceptance of OCR evidence is unconfirmed.
- Continuous operating torque is not established.

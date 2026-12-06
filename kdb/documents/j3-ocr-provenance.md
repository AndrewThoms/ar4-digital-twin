# J3 Motor Datasheet OCR Provenance

## Original document

- Manufacturer: StepperOnline
- Model: 17HS15-1684D-EG50-AR4
- Drawing date: 2023-05-22
- File: j3-motor-datasheet.pdf
- SHA-256: 22cc243bc3a92ea8a1d0d80ae103c5f8b2c24642edaa29f5f6ce72421030af56

## OCR derivative

- File: j3-motor-datasheet-ocr.pdf
- SHA-256: 8386607090342bef10db6133164a4481e8c74ed445a5a0869425673cdda643bb
- OCRmyPDF version: 15.2.0
- Tesseract version: 5.3.4
- Conversion date: 2026-11-29

## Conversion command

    ocrmypdf --force-ocr --oversample 400 \
    --output-type pdf --optimize 0 \
    j3-motor-datasheet.pdf \
    j3-motor-datasheet-ocr.pdf

## Verification

- Original manufacturer PDF preserved unchanged.
- Seven target numerical values visually verified.
- Seven table evidence locations successfully identified.
- Seven PDF highlights verified with IoU of 1.0000.
- Complete agent regression suite: 93 tests passed.

## Limitations

- OCR derivative is not the original manufacturer PDF.
- Some tolerance symbols and drawing labels were
  incorrectly recognized by OCR.
- Only the seven verified specification values are
  approved for this experimental extraction.
- Original PDF remains authoritative for dimensions.
- Course acceptance of OCR-derived evidence is unconfirmed.

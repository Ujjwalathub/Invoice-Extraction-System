"""
Quick PDF to Image converter
Converts PDF to JPG for processing with the invoice extractor
"""

import fitz  # PyMuPDF
import sys
from pathlib import Path


def convert_pdf_to_image(pdf_path, output_path=None, dpi=300):
    """
    Convert first page of PDF to JPG image
    
    Args:
        pdf_path: Path to PDF file
        output_path: Optional output path for JPG (default: same name as PDF)
        dpi: Resolution for conversion (default: 300)
    
    Returns:
        Path to converted image
    """
    pdf_path = Path(pdf_path)
    
    if not pdf_path.exists():
        print(f"❌ Error: PDF not found: {pdf_path}")
        return None
    
    # Generate output path if not provided
    if output_path is None:
        output_path = pdf_path.with_suffix('.jpg')
    
    print(f"📄 Converting PDF to image...")
    print(f"   Input: {pdf_path.name}")
    
    # Open PDF
    doc = fitz.open(pdf_path)
    
    # Get first page
    page = doc[0]
    
    # Convert to image with specified DPI
    zoom = dpi / 72  # 72 is default DPI
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    
    # Save as JPG
    pix.save(output_path)
    
    doc.close()
    
    print(f"   Output: {Path(output_path).name}")
    print(f"   Resolution: {pix.width}x{pix.height}")
    print(f"✓ Conversion complete!")
    
    return str(output_path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python convert_pdf.py <pdf_file> [output.jpg]")
        sys.exit(1)
    
    pdf_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    result = convert_pdf_to_image(pdf_file, output_file)
    
    if result:
        print(f"\n💡 Now process with:")
        print(f"   python executable.py {result}")

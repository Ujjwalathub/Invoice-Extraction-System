"""
Batch processor for multiple invoice files
Processes all images in a folder and generates individual JSON outputs
"""

import os
import sys
import json
import time
from pathlib import Path
from executable import InvoiceExtractor


def process_batch(input_folder, output_folder="sample_output"):
    """
    Process all invoice images in a folder
    
    Args:
        input_folder: Path to folder containing invoice images
        output_folder: Path to save JSON outputs
    """
    # Initialize extractor once (model stays loaded)
    print("Initializing Invoice Extractor...")
    extractor = InvoiceExtractor()
    
    # Get all image files
    image_extensions = ['.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp']
    input_path = Path(input_folder)
    
    if not input_path.exists():
        print(f"❌ Error: Folder not found: {input_folder}")
        return
    
    image_files = [
        f for f in input_path.iterdir() 
        if f.is_file() and f.suffix.lower() in image_extensions
    ]
    
    if not image_files:
        print(f"❌ No image files found in {input_folder}")
        print(f"   Looking for: {', '.join(image_extensions)}")
        return
    
    print(f"\n📁 Found {len(image_files)} invoice images")
    print(f"📤 Output folder: {output_folder}\n")
    
    # Create output folder
    os.makedirs(output_folder, exist_ok=True)
    
    # Process each invoice
    results = []
    successful = 0
    failed = 0
    total_time = 0
    
    for idx, image_file in enumerate(image_files, 1):
        print(f"\n[{idx}/{len(image_files)}] Processing: {image_file.name}")
        print("─" * 70)
        
        try:
            # Generate output path
            output_filename = image_file.stem + "_output.json"
            output_path = os.path.join(output_folder, output_filename)
            
            # Process document
            start_time = time.time()
            result = extractor.process_document(str(image_file), output_path)
            elapsed = time.time() - start_time
            
            results.append({
                "file": image_file.name,
                "status": "success",
                "output": output_filename,
                "time": elapsed
            })
            
            successful += 1
            total_time += elapsed
            
            print(f"✓ Success! Processed in {elapsed:.2f}s")
            
        except Exception as e:
            print(f"❌ Error processing {image_file.name}: {str(e)}")
            results.append({
                "file": image_file.name,
                "status": "failed",
                "error": str(e)
            })
            failed += 1
    
    # Generate summary report
    print("\n" + "="*70)
    print("BATCH PROCESSING SUMMARY")
    print("="*70)
    print(f"Total files: {len(image_files)}")
    print(f"✓ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    
    if successful > 0:
        avg_time = total_time / successful
        print(f"⏱️  Average time: {avg_time:.2f}s per document")
        print(f"💰 Estimated cost: ${successful * 0.009:.4f} (at $0.009/doc)")
    
    # Save summary report
    summary_path = os.path.join(output_folder, "batch_summary.json")
    summary = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "input_folder": str(input_folder),
        "total_files": len(image_files),
        "successful": successful,
        "failed": failed,
        "total_time_sec": total_time,
        "average_time_sec": total_time / successful if successful > 0 else 0,
        "results": results
    }
    
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=4, ensure_ascii=False)
    
    print(f"\n📊 Summary saved to: {summary_path}")
    print("\n✓ Batch processing complete!")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python batch_process.py <input_folder> [output_folder]")
        print("\nExample:")
        print("  python batch_process.py invoices/")
        print("  python batch_process.py C:\\Documents\\Invoices sample_output")
        sys.exit(1)
    
    input_folder = sys.argv[1]
    output_folder = sys.argv[2] if len(sys.argv) > 2 else "sample_output"
    
    process_batch(input_folder, output_folder)

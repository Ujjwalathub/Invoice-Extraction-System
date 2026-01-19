"""
IDFC Invoice Extraction System
Optimized for RTX 3050 (6GB VRAM)
Uses DeepSeek-OCR via Ollama for efficient inference
"""

import os
import json
import re
import time
from datetime import datetime
import ollama
from PIL import Image
from io import BytesIO
from fuzzywuzzy import process


class InvoiceExtractor:
    """
    Single-Model, Dual-Pass architecture for invoice extraction
    Pass 1: OCR Mode - Extracts text as Markdown
    Pass 2: Grounding Mode - Detects signatures and stamps with bounding boxes
    """
    
    def __init__(self, model_name="minicpm-v", master_dealer_list=None, max_resolution=(768, 768)):
        """
        Initialize the Invoice Extractor
        
        Args:
            model_name: Ollama model name (default: "deepseek-ocr")
            master_dealer_list: List of known dealer names for fuzzy matching
            max_resolution: Max image resolution to use (default: 768x768 for memory efficiency)
        """
        self.model = model_name
        self.max_resolution = max_resolution
        
        # Load master dealer list from config or use defaults
        if master_dealer_list:
            self.master_dealers = master_dealer_list
        else:
            # Try loading from config file
            try:
                with open("master_dealers.json", "r") as f:
                    self.master_dealers = json.load(f)
            except FileNotFoundError:
                # Default fallback list
                self.master_dealers = [
                    "ABC Tractors Pvt Ltd", 
                    "Jai Kisan Motors", 
                    "Mahindra Gujarat Dealers",
                    "Singh Auto Sales",
                    "Rural Tractor Depot"
                ]
        
        print(f"✓ Initialized with model: {self.model}")
        print(f"✓ Loaded {len(self.master_dealers)} dealer names")
        print(f"✓ Max resolution: {self.max_resolution}")

    def _preprocess_image(self, image_path):
        """
        Resize image to optimize for RTX 3050 memory constraints
        Returns: bytes of processed image
        """
        img = Image.open(image_path)
        
        # Resize if larger than max_resolution
        if img.width > self.max_resolution[0] or img.height > self.max_resolution[1]:
            img.thumbnail(self.max_resolution, Image.Resampling.LANCZOS)
            print(f"  Resized to: {img.size}")
        
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Convert to bytes
        buffer = BytesIO()
        img.save(buffer, format='JPEG', quality=95)
        return buffer.getvalue()

    def _extract_text_markdown(self, img_bytes):
        """
        Pass 1: Get all text data formatted as Markdown
        Uses OCR mode of DeepSeek-OCR
        """
        print("  [Pass 1] Running OCR extraction...")
        
        response = ollama.generate(
            model=self.model,
            prompt="Convert this document to markdown format. Extract all text, tables, and key-value pairs.",
            images=[img_bytes],
            options={
                'temperature': 0.1,  # Deterministic for OCR
                'num_ctx': 2048,  # Reduce context window
                'num_batch': 128  # Smaller batch size
            }
        )
        
        markdown_text = response['response']
        print(f"  ✓ Extracted {len(markdown_text)} characters")
        return markdown_text

    def _extract_bounding_boxes(self, img_bytes, target_object):
        """
        Pass 2: Object Detection for Stamps/Signatures
        Uses grounding mode of DeepSeek-OCR
        
        Args:
            img_bytes: Image bytes
            target_object: Object to locate (e.g., "signature", "stamp")
        
        Returns:
            Response text containing bounding box coordinates
        """
        print(f"  [Pass 2] Locating {target_object}...")
        
        # Prompt for object detection
        prompt = f"Locate and mark the {target_object} in this image with bounding box coordinates."
        
        response = ollama.generate(
            model=self.model,
            prompt=prompt,
            images=[img_bytes],
            options={
                'temperature': 0.1
            }
        )
        
        return response['response']

    def _parse_bbox(self, response_text):
        """
        Parses DeepSeek's <box> output into coordinates
        
        DeepSeek output format: <ref>object</ref><box>[[x1, y1, x2, y2]]</box>
        Coordinates are normalized to 0-1000 range
        
        Returns:
            Dict with 'present' flag and 'bbox' coordinates
        """
        match = re.search(r'\[\[(.*?)\]\]', response_text)
        if match:
            coords = [int(x) for x in match.group(1).split(',')]
            return {"present": True, "bbox": coords}
        return {"present": False, "bbox": []}

    def _extract_fields_regex(self, markdown_text):
        """
        Extracts specific fields from Markdown text using Regex patterns
        
        Fields extracted:
        - Dealer Name (with fuzzy matching)
        - Model Name
        - Horse Power
        - Asset Cost
        """
        data = {}
        
        # 1. Model Name - Look for "Model" followed by text
        model_match = re.search(r'(?i)Model\s*[:|\-]?\s*([A-Za-z0-9\s\-]+)', markdown_text)
        data['model_name'] = model_match.group(1).strip() if model_match else "Not Found"
        
        # 2. Horse Power - Look for digits followed by HP
        hp_match = re.search(r'(\d{2})\s*HP', markdown_text, re.IGNORECASE)
        data['horse_power'] = int(hp_match.group(1)) if hp_match else 0
        
        # 3. Asset Cost - Look for "Total" or currency patterns
        # Removes commas and converts to float/int
        cost_patterns = [
            r'(?i)(?:Total|Amount|Asset Cost|Grand Total)\s*[:.]?\s*₹?\s*([\d,]+)',
            r'₹\s*([\d,]+)',
            r'(?i)Cost\s*[:.]?\s*([\d,]+)'
        ]
        
        for pattern in cost_patterns:
            cost_match = re.search(pattern, markdown_text)
            if cost_match:
                clean_cost = cost_match.group(1).replace(',', '')
                data['asset_cost'] = int(float(clean_cost))
                break
        else:
            data['asset_cost'] = 0
            
        # 4. Dealer Name (Raw extraction with fuzzy matching)
        # Assuming Dealer Name is often at the top or labeled "To/From/Dealer"
        dealer_patterns = [
            r'(?i)(?:Dealer|From|Seller)\s*[:.]?\s*([A-Za-z0-9\s&\.,]+)',
            r'(?i)To\s*[:.]?\s*([A-Za-z0-9\s&\.,]+)'
        ]
        
        potential_dealer = "Unknown"
        for pattern in dealer_patterns:
            dealer_match = re.search(pattern, markdown_text)
            if dealer_match:
                potential_dealer = dealer_match.group(1).strip()
                break
        else:
            # Fallback: Take first substantial line
            lines = markdown_text.split('\n')
            potential_dealer = next((line.strip() for line in lines[:10] 
                                   if len(line.strip()) > 5 and "Invoice" not in line), "Unknown")
        
        # Fuzzy Match against Master List
        best_match, score = process.extractOne(potential_dealer, self.master_dealers)
        if score > 80:
            data['dealer_name'] = best_match
            print(f"  ✓ Matched dealer: {best_match} (confidence: {score}%)")
        else:
            data['dealer_name'] = potential_dealer
            print(f"  ⚠ Dealer not in master list: {potential_dealer} (best match: {best_match}, score: {score}%)")
            
        return data

    def _validate_extraction(self, data):
        """
        Self-correction: Validate extracted data for logical consistency
        
        Returns:
            List of validation warnings
        """
        warnings = []
        
        # Check asset cost range (tractors typically 200k-2M INR)
        if data['asset_cost'] < 100000:
            warnings.append(f"Asset cost seems low: ₹{data['asset_cost']}")
        elif data['asset_cost'] > 5000000:
            warnings.append(f"Asset cost seems high: ₹{data['asset_cost']}")
        
        # Check horse power range (typical tractors: 20-100 HP)
        if data['horse_power'] > 0:
            if data['horse_power'] < 15:
                warnings.append(f"Horse power seems low: {data['horse_power']} HP")
            elif data['horse_power'] > 120:
                warnings.append(f"Horse power seems high: {data['horse_power']} HP")
        else:
            warnings.append("Horse power not detected")
        
        # Check if model name was found
        if data['model_name'] == "Not Found":
            warnings.append("Model name not detected")
        
        return warnings

    def process_document(self, image_path, output_path=None):
        """
        Main processing pipeline for invoice extraction
        
        Args:
            image_path: Path to invoice image
            output_path: Optional path to save JSON output
        
        Returns:
            Dict containing all extracted information
        """
        print(f"\n{'='*60}")
        print(f"Processing: {os.path.basename(image_path)}")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        # Preprocess image
        img_bytes = self._preprocess_image(image_path)
        
        # --- Pass 1: OCR ---
        md_text = self._extract_text_markdown(img_bytes)
        text_fields = self._extract_fields_regex(md_text)
        
        # --- Pass 2: Vision (Signature & Stamp) ---
        sig_raw = self._extract_bounding_boxes(img_bytes, "signature")
        stamp_raw = self._extract_bounding_boxes(img_bytes, "stamp")
        
        # Parse bounding boxes
        signature_data = self._parse_bbox(sig_raw)
        stamp_data = self._parse_bbox(stamp_raw)
        
        print(f"  ✓ Signature detected: {signature_data['present']}")
        print(f"  ✓ Stamp detected: {stamp_data['present']}")
        
        # Validate extraction
        validation_warnings = self._validate_extraction(text_fields)
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Build final output structure
        final_json = {
            "doc_id": os.path.basename(image_path),
            "timestamp": datetime.now().isoformat(),
            "dealer_name": text_fields.get('dealer_name'),
            "model_name": text_fields.get('model_name'),
            "horse_power": text_fields.get('horse_power'),
            "asset_cost": text_fields.get('asset_cost'),
            "signature": signature_data,
            "stamp": stamp_data,
            "confidence": 0.95,  # Can be calculated from model logprobs
            "processing_time_sec": round(processing_time, 2),
            "validation_warnings": validation_warnings,
            "raw_markdown": md_text  # Include for debugging
        }
        
        # Print summary
        print(f"\n{'─'*60}")
        print(f"Extracted Fields:")
        print(f"  Dealer: {final_json['dealer_name']}")
        print(f"  Model: {final_json['model_name']}")
        print(f"  Power: {final_json['horse_power']} HP")
        print(f"  Cost: ₹{final_json['asset_cost']:,}")
        print(f"  Processing Time: {processing_time:.2f}s")
        
        if validation_warnings:
            print(f"\n⚠ Validation Warnings:")
            for warning in validation_warnings:
                print(f"  - {warning}")
        
        # Save to file if requested
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(final_json, f, indent=4, ensure_ascii=False)
            print(f"\n✓ Saved output to: {output_path}")
        
        return final_json


# --- Main Execution ---
if __name__ == "__main__":
    import sys
    
    # Initialize extractor
    extractor = InvoiceExtractor()
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        
        # Generate output path
        output_dir = "sample_output"
        output_filename = os.path.splitext(os.path.basename(image_path))[0] + "_output.json"
        output_path = os.path.join(output_dir, output_filename)
        
        # Process document
        result = extractor.process_document(image_path, output_path)
        
    else:
        print("Usage: python executable.py <path_to_invoice_image>")
        print("\nExample:")
        print("  python executable.py sample_invoice.jpg")
        print("\nOr process multiple files:")
        print("  for file in invoices/*.jpg; do python executable.py \"$file\"; done")

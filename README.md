# 📄 IDFC Invoice Extraction System

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/Backend-Ollama-white)](https://ollama.com/)
[![Model](https://img.shields.io/badge/Model-DeepSeek--OCR-purple)](https://github.com/deepseek-ai)
[![Hardware](https://img.shields.io/badge/Hardware-RTX%203050-green)](https://www.nvidia.com/)
[![License](https://img.shields.io/badge/License-Apache%202.0-orange)](LICENSE)

> **A high-performance, local-first Invoice Extraction System capable of processing complex tractor invoices with zero-shot learning.**


## 🎯 Overview

The **IDFC Invoice Extraction System** is an intelligent document processing solution designed to extract structured data (Dealer, Model, HP, Cost) and visually ground objects (Signatures, Stamps) from invoice images.

Unlike traditional OCR which requires massive training datasets, this system leverages **DeepSeek-OCR (4B)** via **Ollama** to perform zero-shot extraction. It is heavily optimized to run on consumer hardware (NVIDIA RTX 3050 6GB) with low latency and high accuracy.

**📚 [Read Full Documentation](DOCUMENTATION.md)**

## ✨ Key Features

* **⚡ Zero-Shot Learning:** No training data or fine-tuning required; works out of the box.
* **🧠 Dual-Pass Architecture:** Combines Text Recognition (OCR) and Object Detection (Visual Grounding) in a single model pipeline.
* **🖥️ Hardware Optimized:** Uses 4-bit quantization to fit entirely within **3.5GB VRAM**, leaving headroom on an RTX 3050.
* **🔍 Fuzzy Matching:** Intelligent standardization of Dealer Names using Levenshtein distance.
* **🛡️ Self-Validation:** Built-in logic to validate asset costs, HP ranges, and data consistency.
* **💰 Cost Efficient:** Runs 100% locally. Cost is <$0.0002 per document vs $0.003+ for cloud APIs.

## 🏗️ Architecture

The system uses a unique **Single-Model, Dual-Pass Strategy**:

1.  **Pass 1 (OCR Mode):** Converts the document image into structured Markdown text to extract fields like Dealer Name, Model, and Cost.
2.  **Pass 2 (Grounding Mode):** Re-prompts the vision model to locate specific bounding boxes for Signatures and Stamps.

## 🛠️ Tech Stack

* **Language:** Python 3.8+
* **Inference Engine:** [Ollama](https://ollama.com/)
* **Model:** DeepSeek-OCR (4B Parameters, INT4 Quantized)
* **UI Framework:** Streamlit
* **Image Processing:** Pillow (PIL), OpenCV
* **Utilities:** FuzzyWuzzy (String Matching), NumPy

## 📥 Installation

### Prerequisites
* Windows 10/11 (64-bit)
* NVIDIA GPU (Min: RTX 3050 6GB) with CUDA 11.8+
* [Ollama](https://ollama.com/download) installed and running

### Step-by-Step Setup

1.  **Clone the Repository**
    ```bash
    git clone [https://github.com/yourusername/IDFC-Invoice-Extraction.git](https://github.com/yourusername/IDFC-Invoice-Extraction.git)
    cd IDFC-Invoice-Extraction
    ```

2.  **Pull the Model**
    Open your terminal and pull the required model via Ollama:
    ```bash
    ollama pull deepseek-ocr
    ```

3.  **Set up Python Environment**
    ```bash
    python -m venv .venv
    # Windows
    .\.venv\Scripts\activate
    # Linux/Mac
    source .venv/bin/activate
    ```

4.  **Install Dependencies**
    ```bash
    pip install torch==2.1.2+cu118 --index-url [https://download.pytorch.org/whl/cu118](https://download.pytorch.org/whl/cu118)
    pip install -r requirements.txt
    ```

## 🚀 Usage

### 1. Web Interface (OCR Studio)
Launch the interactive Streamlit dashboard to test images with a UI.
```bash
python run_ocr_studio.py

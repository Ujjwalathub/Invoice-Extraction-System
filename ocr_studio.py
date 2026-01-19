import streamlit as st
import ollama
from PIL import Image
import io

# --- 1. Page Configuration ---
st.set_page_config(
    page_title="DeepSeek-OCR Pro Studio",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Fix file upload size limit
import os
os.environ['STREAMLIT_SERVER_MAX_UPLOAD_SIZE'] = '200'

# --- 2. Custom CSS for "Beautiful" UI ---
st.markdown("""
<style>
    /* Main Background and Text */
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    /* Card Styling */
    .css-1r6slb0, .stMarkdown, .stButton {
        font-family: 'Inter', sans-serif;
    }
    /* Header Styling */
    h1, h2, h3 {
        font-weight: 600;
        color: #ffffff;
    }
    /* Button Styling */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s;
    }
    .primary-btn>button {
        background-color: #0068c9;
        color: white;
    }
    /* Gallery Buttons */
    .gallery-btn {
        text-align: left;
        border: 1px solid #30333d;
        background: #1d2028;
        padding: 10px;
        margin-bottom: 5px;
        border-radius: 5px;
        cursor: pointer;
    }
    .gallery-btn:hover {
        background: #2d3038;
        border-color: #0068c9;
    }
    /* Success/Error Messages */
    .stToast {
        background-color: #262730;
        color: white;
        border: 1px solid #4c4c4c;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. Session State Management ---
if 'prompt_input' not in st.session_state:
    st.session_state['prompt_input'] = "<|grounding|>Convert the document to markdown."

def set_prompt(prompt_text):
    st.session_state['prompt_input'] = prompt_text

# --- 4. Sidebar: Advanced Settings ---
with st.sidebar:
    st.title("⚙️ Control Center")
    
    st.markdown("### 🧠 Model Parameters")
    with st.expander("Advanced Settings", expanded=True):
        temperature = st.slider(
            "Temperature", 
            min_value=0.0, max_value=1.0, value=0.1, step=0.05,
            help="Lower (0.1) is best for accurate text. Higher (0.7+) is better for creative descriptions."
        )
        top_p = st.slider(
            "Top P (Nucleus Sampling)", 
            min_value=0.0, max_value=1.0, value=0.9, step=0.05,
            help="Controls diversity. Keep high (0.9) for OCR."
        )
        num_ctx = st.number_input(
            "Context Window", 
            value=2048, 
            help="Max tokens the model can handle. Lower values use less memory (2048-4096 recommended)."
        )

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.info(
        """
        **MiniCPM-V** is a vision-language model specialized in:
        * High-precision OCR
        * Chart & Figure Parsing
        * Layout Preservation (Markdown)
        * Document Understanding
        """
    )
    st.markdown("Ensure `ollama serve` is running.")

# --- 5. Main Layout ---
st.title("👁️ DeepSeek-OCR Pro Studio")
st.markdown("#### Self-Hosted | Private | High-Precision Document Analysis")

col_left, col_right = st.columns([1, 1.2], gap="large")

# --- LEFT COLUMN: Input & Gallery ---
with col_left:
    st.subheader("1. Upload Source")
    uploaded_file = st.file_uploader("Upload Document/Image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Source Preview", use_container_width=True)
        
        # Convert to bytes for Ollama
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format=image.format)
        img_bytes = img_byte_arr.getvalue()

    st.markdown("---")
    st.subheader("2. Prompt Gallery")
    st.markdown("Select a specialized task to auto-fill the prompt:")
    
    # --- GALLERY GRID ---
    g_col1, g_col2 = st.columns(2)
    
    with g_col1:
        if st.button("📄 Markdown Layout", help="Preserves headings, tables, and structure."):
            set_prompt("<|grounding|>Convert the document to markdown.")
        
        if st.button("📊 Parse Charts/Figures", help="Extracts data from bar charts, graphs, and geometry."):
            set_prompt("Parse the figure.")
            
        if st.button("🔍 Locate Specific Text", help="Find coordinates of specific words."):
            set_prompt("Locate <ref>target_text</ref> in the image.")

    with g_col2:
        if st.button("📝 Plain Text (Free OCR)", help="Extract raw text without formatting."):
            set_prompt("Free OCR.")
            
        if st.button("📦 Object Detection", help="Identify objects with bounding boxes."):
            set_prompt("<|grounding|>Identify all objects in the image and output them in bounding boxes.")
            
        if st.button("🖼️ Describe Image", help="Get a detailed visual description."):
            set_prompt("Describe this image in detail.")

    st.markdown("---")
    st.subheader("3. Execute")
    user_prompt = st.text_area(
        "Edit Prompt (Required)", 
        value=st.session_state['prompt_input'], 
        height=70
    )
    
    run_btn = st.button("✨ Run Analysis", type="primary", use_container_width=True)

# --- RIGHT COLUMN: Output ---
with col_right:
    st.subheader("4. Results")
    
    if uploaded_file and run_btn:
        with st.spinner("Processing... (This depends on your GPU/CPU speed)"):
            try:
                # Call Ollama with advanced settings
                response = ollama.chat(
                    model='llava-phi3',
                    messages=[{
                        'role': 'user',
                        'content': user_prompt,
                        'images': [img_bytes]
                    }],
                    options={
                        'temperature': temperature,
                        'top_p': top_p,
                        'num_ctx': num_ctx,
                        'num_gpu': 1,
                        'num_thread': 4
                    }
                )
                
                result_content = response['message']['content']
                st.session_state['last_result'] = result_content
                st.toast("Analysis Complete!", icon="✅")
                
            except Exception as e:
                st.error(f"⚠️ Error: {e}")
                st.info("Troubleshooting: Make sure you ran `ollama pull minicpm-v` and Ollama is running.")

    # Display Results if available
    if 'last_result' in st.session_state:
        res = st.session_state['last_result']
        
        # Toggle View
        view_mode = st.radio("View Mode:", ["Rendered", "Raw Code"], horizontal=True, label_visibility="collapsed")
        
        container = st.container(border=True)
        with container:
            if view_mode == "Rendered":
                st.markdown(res)
            else:
                st.code(res, language='markdown')
        
        # Download Button
        st.download_button(
            label="📥 Download Output (.md)",
            data=res,
            file_name="deepseek_ocr_result.md",
            mime="text/markdown",
            use_container_width=True
        )
    else:
        st.info("👋 Upload an image and select a prompt to begin.")
        st.markdown(
            """
            > **Tip:** For the best **Table** extraction, use the **Markdown Layout** prompt. 
            > For extracting data from **Graphs**, use **Parse Charts/Figures**.
            """
        )

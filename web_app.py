import streamlit as st
from fpdf import FPDF
import qrcode
from io import BytesIO
from PIL import Image
from datetime import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="AnshTech Smart PDF Builder",
    page_icon="icon.ico",  # your logo file
    layout="centered"
)

# --- Custom Theme and Fonts ---
st.markdown(
    """
    <style>
    /* Background Gradient */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #f4f0ff, #ffffff);
    }

    /* Custom Font and Text */
    html, body, [class*="css"]  {
        font-family: 'Poppins', sans-serif;
    }

    /* Center all buttons */
    button[kind="primary"] {
        background: linear-gradient(90deg, #7F00FF, #E100FF);
        color: white !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    /* Clean text input fields */
    input, textarea {
        border-radius: 8px !important;
        border: 1px solid #7F00FF !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- App Title Section ---
col1, col2 = st.columns([1, 5])
with col1:
    st.image("icon.ico", width=70)
with col2:
    st.markdown("<h1 style='color:#4B0082;'>AnshTech Smart PDF Builder v2</h1>", unsafe_allow_html=True)


st.write("Create professional AI-powered certificates and PDFs — accessible on any device!")



# --- Custom Styling ---
st.markdown(
    """
    <style>
    /* Gradient header */
    [data-testid="stHeader"] {
        background: linear-gradient(90deg, #7F00FF, #E100FF);
    }

    /* Center titles */
    h1, h2, h3 {
        text-align: center;
        color: #333333;
        font-weight: 800;
    }

    /* Light background */
    [data-testid="stAppViewContainer"] {
        background: #faf7ff;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# --- Page Configuration ---
st.set_page_config(
    page_title="AnshTech Smart PDF Builder",
    page_icon="icon.ico",  # your logo file
    layout="centered"
)
# --- Custom Styling ---
st.markdown(
    """
    <style>
    /* Gradient header */
    [data-testid="stHeader"] {
        background: linear-gradient(90deg, #7F00FF, #E100FF);
    }

    /* Center titles */
    h1, h2, h3 {
        text-align: center;
        color: #333333;
        font-weight: 800;
    }

    /* Light background */
    [data-testid="stAppViewContainer"] {
        background: #faf7ff;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ✅ Page configuration (put this here)
st.set_page_config(
    page_title="AnshTech Smart PDF Builder",
    page_icon="icon.ico",  # 👈 your icon file name
    layout="centered"
)

# 🌈 Custom CSS for header, colors, and layout
st.markdown(
    """
    <style>
    /* Gradient header */
    [data-testid="stHeader"] {
        background: linear-gradient(90deg, #7F00FF, #E100FF);
        color: white;
    }
    /* Center title and make it bold */
    h1 {
        text-align: center;
        color: #2E2E2E;
        font-weight: 800;
    }
    /* Style buttons */
    button[kind="primary"] {
        background-color: #7F00FF !important;
        color: white !important;
        border-radius: 10px !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# Your app starts below this
st.title("🧠 AnshTech Smart PDF Builder")
st.write("Create professional AI-powered certificates and PDFs — accessible on any device!")


# Upload Images
logo_file = st.file_uploader("Upload Logo (optional)", type=["png", "jpg", "jpeg"])
signature_file = st.file_uploader("Upload Signature (optional)", type=["png", "jpg", "jpeg"])

# Text Fields
title = st.text_input("Certificate Title", "Certificate of Completion")
recipient = st.text_input("Recipient Name", "John Doe")
subtitle = st.text_input("Subtitle", "This is to certify that")
body = st.text_area("Body Text", "has successfully completed the Advanced AI Certification Program.")
date_text = st.date_input("Date", datetime.today())

# QR Option
add_qr = st.checkbox("Add QR Code?")
qr_url = ""
if add_qr:
    qr_url = st.text_input("Enter URL to encode in QR Code")

# Generate Button
if st.button("🎨 Generate PDF"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 22)
    pdf.cell(0, 20, title, ln=True, align="C")

    pdf.set_font("Arial", "", 14)
    pdf.cell(0, 10, subtitle, ln=True, align="C")

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 15, recipient, ln=True, align="C")

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 10, body, align="C")

    pdf.cell(0, 10, date_text.strftime("%d %B %Y"), ln=True, align="C")

    if logo_file:
        pdf.image(logo_file, x=10, y=10, w=30)
    if signature_file:
        pdf.image(signature_file, x=160, y=240, w=30)

    if add_qr and qr_url:
        qr = qrcode.make(qr_url)
        qr_bytes = BytesIO()
        qr.save(qr_bytes, format="PNG")
        qr_bytes.seek(0)
        pdf.image(qr_bytes, x=90, y=250, w=30)

    pdf_output = BytesIO()
    pdf.output(pdf_output)
    pdf_output.seek(0)

    st.success("✅ PDF Generated Successfully!")
    st.download_button(
        label="📥 Download Your PDF",
        data=pdf_output,
        file_name=f"{recipient}_certificate.pdf",
        mime="application/pdf"
    )

# --- Footer Section ---
st.markdown(
    """
    <style>
    footer {
        visibility: hidden;
    }
    .footer-text {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background: linear-gradient(90deg, #7F00FF, #E100FF);
        color: white;
        text-align: center;
        padding: 10px 0;
        font-size: 14px;
        font-weight: 500;
        letter-spacing: 0.5px;
        box-shadow: 0 -2px 10px rgba(0,0,0,0.2);
    }
    </style>

    <div class="footer-text">
        🚀 Powered by <b>AnshTech</b> | AI Smart PDF Builder
    </div>
    """,
    unsafe_allow_html=True
)

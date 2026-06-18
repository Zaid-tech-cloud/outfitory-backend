import sqlite3
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from email.utils import formatdate, make_msgid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from fpdf import FPDF

app = FastAPI(title="Outfitory B2B Quote API")

# CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔑 CONFIGURATION: Apni Details Yahan Dalein
SENDER_EMAIL = "zaidn2931@gmail.com"       # <-- Yahan apna Gmail address likhein
APP_PASSWORD = "etvf ebtj oypq eidm"       # <-- Yahan apna 16 hindo ka App Password paste karein

def init_db():
    conn = sqlite3.connect("outfitory_quotes.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand_name TEXT,
            email TEXT,
            whatsapp TEXT,
            product TEXT,
            fabric TEXT,
            techniques TEXT,
            packaging TEXT,
            destination TEXT,
            timeline TEXT,
            quantity INTEGER,
            estimated_cost TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

# 📄 🔥 PREMIUM MODERN PDF GENERATION FUNCTION 🔥
def generate_pdf_quotation(brand, email, whatsapp, product, fabric, techniques, packaging, destination, timeline, quantity, estimated_cost):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)

    # 1. TOP ACCENT BAND (Premium Look)
    pdf.set_fill_color(220, 38, 38) # Outfitory Red
    pdf.rect(0, 0, 210, 4, 'F')

    # 2. LOGO / BRANDING
    pdf.set_y(15)
    if os.path.exists("logo.png"):
        pdf.image("logo.png", x=15, y=12, w=40)
        pdf.set_y(35)
    elif os.path.exists("logo.jpg"):
        pdf.image("logo.jpg", x=15, y=12, w=40)
        pdf.set_y(35)
    else:
        pdf.set_font("Arial", "B", 26)
        pdf.set_text_color(31, 41, 55) # Dark Slate Gray
        pdf.cell(0, 10, "OUTFITORY", ln=True, align="L")
        pdf.set_font("Arial", "B", 8)
        pdf.set_text_color(220, 38, 38)
        pdf.cell(0, 4, "PREMIUM APPAREL MANUFACTURING", ln=True, align="L")
        pdf.ln(8)

    # 3. COMPANY INFO (Right Aligned Header)
    pdf.set_xy(110, 15)
    pdf.set_font("Arial", "B", 10)
    pdf.set_text_color(31, 41, 55)
    pdf.cell(85, 5, "PRODUCTION QUOTATION", ln=True, align="R")
    pdf.set_font("Arial", "", 9)
    pdf.set_text_color(120, 120, 120)
    pdf.set_x(110)
    pdf.cell(85, 4, "Industrial Estate, Sialkot, Pakistan", ln=True, align="R")
    pdf.set_x(110)
    pdf.cell(85, 4, "outfitoryco@gmial.com | www.outfitory.com", ln=True, align="R")

    pdf.set_y(45)

    # 4. SHADED CLIENT & LOGISTICS BLOCK (Modern UI Style)
    pdf.set_fill_color(249, 250, 251) # Ultra Light Gray Background
    pdf.rect(15, 45, 180, 32, 'F') 

    pdf.set_y(48)
    pdf.set_x(20)
    pdf.set_font("Arial", "B", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(85, 5, "BILLED TO / CLIENT PROFILE", ln=False)
    pdf.cell(85, 5, "ORDER LOGISTICS", ln=True)

    pdf.set_font("Arial", "", 9.5)
    pdf.set_text_color(31, 41, 55)
    
    # Details inside shaded block
    pdf.set_x(20)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(85, 6, f"{brand}", ln=False)
    pdf.set_font("Arial", "", 9.5)
    pdf.cell(85, 6, f"Destination: {destination}", ln=True)

    pdf.set_x(20)
    pdf.cell(85, 5, f"{email}", ln=False)
    pdf.cell(85, 5, f"Timeline: {timeline.replace('_', ' ').title()}", ln=True)

    pdf.set_x(20)
    pdf.cell(85, 5, f"WhatsApp: {whatsapp}", ln=False)
    pdf.set_font("Arial", "B", 9.5)
    pdf.cell(85, 5, f"Target Quantity: {quantity} Pieces", ln=True)

    pdf.ln(15)

    # 5. MODERN MINIMALIST TABLE (No vertical borders)
    # Table Header
    pdf.set_fill_color(31, 41, 55) # Dark Slate Header
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 9)
    pdf.cell(60, 10, "  TECHNICAL SPECIFICATION", border=0, ln=False, fill=True)
    pdf.cell(120, 10, "  SELECTED DETAILS", border=0, ln=True, fill=True)

    # Table Rows Builder
    pdf.set_text_color(31, 41, 55)
    pdf.set_font("Arial", "", 9.5)
    pdf.set_draw_color(229, 231, 235) # Light gray divider line
    
    def add_row(col1, col2, is_shaded):
        if is_shaded:
            pdf.set_fill_color(249, 250, 251) # Zebra striping
            fill = True
        else:
            fill = False
        # Only bottom border 'B'
        pdf.cell(60, 11, f"  {col1}", border='B', ln=False, fill=fill)
        pdf.cell(120, 11, f"  {col2}", border='B', ln=True, fill=fill)

    # Adding dynamic rows
    add_row("Apparel Category", product.replace('sw_', '').replace('sp_', '').replace('_', ' ').title(), False)
    add_row("Fabric Quality", fabric.replace('_', ' ').title(), True)
    add_row("Embellishment Tech", techniques if techniques else 'Standard Plain Production', False)
    add_row("Brand Packaging", packaging if packaging else 'Standard Frosted Polybags', True)

    pdf.ln(12)

    # 6. HIGHLIGHTED TOTAL COST BOX
    pdf.set_x(105)
    pdf.set_fill_color(254, 242, 242) # Very soft red/pink background
    pdf.set_text_color(220, 38, 38)   # Red Text
    pdf.set_font("Arial", "B", 12)
    safe_cost = estimated_cost.replace("£", "GBP ").replace("AUD $", "AUD ").replace("$", "USD ")
    pdf.cell(90, 12, f" ESTIMATED TOTAL: {safe_cost} ", border=0, ln=True, align="R", fill=True)

    # 7. CENTERED PROFESSIONAL FOOTER
    pdf.set_y(260)
    pdf.set_draw_color(220, 38, 38)
    pdf.line(90, 258, 120, 258) # Small elegant accent line at bottom
    pdf.set_font("Arial", "I", 7.5)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 4, "CONFIDENTIAL & SYSTEM GENERATED. Valid for 14 days from generation.", ln=True, align="C")
    pdf.cell(0, 4, "Final commercial invoice and production run will be confirmed post sample and tech-pack approval.", ln=True, align="C")

    clean_brand_name = brand.replace(" ", "_")
    filename = f"Quotation_{clean_brand_name}.pdf"
    pdf.output(filename)
    return filename

def send_email_with_pdf(receiver_email, brand_name, pdf_path):
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = receiver_email
        msg['Subject'] = f"Production Quotation - {brand_name} x Outfitory"
        
        msg['Date'] = formatdate(localtime=True)
        msg['Message-ID'] = make_msgid()

        body = f"""Hi Team {brand_name},

Attached is your Base Production Quotation for your recent inquiry. 

Our team is currently reviewing your technical specs. Your dedicated account manager will connect with you via WhatsApp shortly to discuss sampling and fabric sourcing. 

Have design mockups or tech-packs ready? Simply reply to this email. 

Best Regards,

Team Outfitory
Sialkot, Pakistan
www.outfitory.com
"""
        msg.attach(MIMEText(body, 'plain'))

        with open(pdf_path, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename={os.path.basename(pdf_path)}",
            )
            msg.attach(part)
            server = smtplib.SMTP("smtp-relay.brevo.com", 2525)
            server.starttls()
            server.login("af3be3001@smtp-brevo.com", "xsmtpsib-09aab754a35d8edc4a490132f444fd1c6514374628791a669207e523849d6d52-AGbzun7slLjPI1fy")
            text = msg.as_string()
            server.sendmail(SENDER_EMAIL, receiver_email, text)
            server.quit()
            return True
    except Exception as e:
        print(f"❌ Email sending failed error: {e}")
        return False

class ClientInfo(BaseModel):
    brand: str
    email: str
    whatsapp: str

class TechnicalSpecs(BaseModel):
    product: str
    fabric: str
    techniques: List[str]

class Branding(BaseModel):
    packaging: List[str]

class Logistics(BaseModel):
    destination: str
    timeline: str
    quantity: int

class QuotePayload(BaseModel):
    client_info: ClientInfo
    technical_specs: TechnicalSpecs
    branding: Branding
    logistics: Logistics
    estimated_cost_shown: str
    has_uploaded_file: bool

@app.post("/api/submit-quote")
async def receive_quote(payload: QuotePayload):
    techniques_str = ", ".join(payload.technical_specs.techniques)
    packaging_str = ", ".join(payload.branding.packaging)

    conn = sqlite3.connect("outfitory_quotes.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO quotes (brand_name, email, whatsapp, product, fabric, techniques, packaging, destination, timeline, quantity, estimated_cost)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        payload.client_info.brand,
        payload.client_info.email,
        payload.client_info.whatsapp,
        payload.technical_specs.product,
        payload.technical_specs.fabric,
        techniques_str,
        packaging_str,
        payload.logistics.destination,
        payload.logistics.timeline,
        payload.logistics.quantity,
        payload.estimated_cost_shown
    ))
    conn.commit()
    conn.close()

    pdf_file = generate_pdf_quotation(
        brand=payload.client_info.brand,
        email=payload.client_info.email,
        whatsapp=payload.client_info.whatsapp,
        product=payload.technical_specs.product,
        fabric=payload.technical_specs.fabric,
        techniques=techniques_str,
        packaging=packaging_str,
        destination=payload.logistics.destination,
        timeline=payload.logistics.timeline,
        quantity=payload.logistics.quantity,
        estimated_cost=payload.estimated_cost_shown
    )

    email_status = send_email_with_pdf(
        receiver_email=payload.client_info.email,
        brand_name=payload.client_info.brand,
        pdf_path=pdf_file
    )

    print("\n" + "="*50)
    print("🎉 SUCCESS: DATABASE + PREMIUM PDF + INBOX DELIVERY UNLOCKED! 🎉")
    print("="*50)
    print(f"Database: Saved | Premium PDF: {pdf_file}")
    print(f"Email Sent Status: {'✅ SUCCESS' if email_status else '❌ FAILED'}")
    print("="*50 + "\n")
    
    return {
        "status": "success", 
        "message": f"Welcome {payload.client_info.brand}! Premium PDF quotation generated and dispatched."
    }

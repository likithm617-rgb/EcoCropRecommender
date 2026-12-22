import io
import os
import time
import requests
import streamlit as st
import numpy as np
import pandas as pd
import joblib
from PIL import Image
from gtts import gTTS
from fpdf import FPDF
from eco_advisor import get_eco_recommendations, translate_crop, SOIL_PRESETS, SEASON_PRESETS
from database import init_db, register_farmer, get_farmer, log_crop_check, get_all_logs_df, get_all_farmers_df
from disease_doctor import analyze_leaf_image
from market_prices import evaluate_profit_ranking
from farmer_extras import calculate_farm_budget, get_growth_stages, GOVT_SCHEMES

EXTRA_GOVT_SCHEMES = [
    {
        "name": "PM-KUSUM Yojana (Solar Pump)",
        "benefit": "Up to 60% subsidy (Central + State support) for installing solar agricultural pumps.",
        "apply": "State Nodal Agency / pmkusum.mnre.gov.in",
    },
    {
        "name": "Kisan Credit Card (KCC)",
        "benefit": "Short-term crop loans with interest subvention for seeds, fertilizers, and farm inputs.",
        "apply": "Local Bank / Cooperative Society / CSC",
    },
    {
        "name": "Soil Health Card Scheme",
        "benefit": "Soil nutrient testing and crop-wise fertilizer guidance to cut excess input costs.",
        "apply": "soilhealth.dac.gov.in / Raitha Samparka Kendra",
    },
    {
        "name": "SMAM (Farm Mechanization)",
        "benefit": "Subsidies on power tillers, sprayers, harvesters, and Custom Hiring Centres.",
        "apply": "State Agriculture Portal / District Agri Office",
    },
    {
        "name": "e-NAM (National Agri Market)",
        "benefit": "Online mandi trading for transparent price discovery and wider buyer reach.",
        "apply": "enam.gov.in / APMC Mandi",
    },
    {
        "name": "Agriculture Infrastructure Fund (AIF)",
        "benefit": "Financing support and interest subvention for warehouses, cold chains, and grading.",
        "apply": "agriinfra.dac.gov.in / Lending Bank",
    },
]
import os


def _get_indic_font(lang: str) -> str | None:
    font_map = {
        "kn": [
            "assets/fonts/NotoSansKannada-VariableFont_wdth,wght.ttf",
            "assets/fonts/NotoSansKannada-Regular.ttf",
            "fonts/NotoSansKannada-VariableFont_wdth,wght.ttf",
            "fonts/NotoSansKannada-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansKannada-Regular.ttf",
        ],
        "hi": [
            "assets/fonts/NotoSansDevanagari-VariableFont_wdth,wght.ttf",
            "assets/fonts/NotoSansDevanagari-Regular.ttf",
            "fonts/NotoSansDevanagari-VariableFont_wdth,wght.ttf",
            "fonts/NotoSansDevanagari-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        ],
    }
    for path in font_map.get(lang, []):
        if os.path.exists(path):
            return path
    return None



def _ascii_pdf(val: object) -> str:
    text = str(val or "").replace("**", "")
    replacements = {
        "₹": "Rs. ",
        "—": "-",
        "–": "-",
        "•": "-",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", "replace").decode("latin-1")


def build_farmer_slip_pdf(slip_data: dict) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    margin = 14
    pdf.set_margins(margin, margin, margin)
    pdf.set_auto_page_break(auto=True, margin=margin)
    pdf.add_page()

    usable_w = pdf.w - 2 * margin
    font_family = "Helvetica"

    # Header Banner (properly inset inside margins)
    banner_h = 22
    pdf.set_fill_color(27, 94, 32)
    pdf.rect(margin, margin, usable_w, banner_h, style="F")

    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(margin + 2, margin + 3)
    pdf.set_font(font_family, "B", 14)
    pdf.cell(usable_w - 4, 8, _ascii_pdf("GREEN HARVEST - FARMER ADVISORY SLIP"), align="C")

    pdf.set_xy(margin + 2, margin + 12)
    pdf.set_font(font_family, "", 9)
    pdf.cell(
        usable_w - 4,
        6,
        _ascii_pdf("Crop Recommendation  |  APMC Market Guidance  |  Budget & Care Plan"),
        align="C",
    )

    pdf.set_y(margin + banner_h + 5)
    pdf.set_text_color(31, 58, 38)

    # Farmer Details Card
    card_y = pdf.get_y()
    card_h = 22
    pdf.set_fill_color(232, 245, 233)
    pdf.set_draw_color(67, 160, 71)
    pdf.rect(margin, card_y, usable_w, card_h, style="DF")

    col_w = usable_w / 2
    meta_items = [
        (margin + 4, card_y + 4, "Farmer Name: ", slip_data.get("farmer_name", "")),
        (margin + 4 + col_w, card_y + 4, "Village: ", slip_data.get("village", "")),
        (margin + 4, card_y + 13, "Mobile: ", slip_data.get("mobile", "")),
        (margin + 4 + col_w, card_y + 13, "Land Size: ", slip_data.get("land_size", "")),
    ]
    for x, y, lbl, val in meta_items:
        pdf.set_xy(x, y)
        pdf.set_font(font_family, "B", 9.5)
        pdf.write(5, _ascii_pdf(lbl))
        pdf.set_font(font_family, "", 9.5)
        pdf.write(5, _ascii_pdf(val))

    pdf.set_y(card_y + card_h + 5)

    # Highlighted Crop Recommendation Bar
    rec_y = pdf.get_y()
    rec_h = 13
    pdf.set_fill_color(255, 248, 225)
    pdf.set_draw_color(249, 168, 37)
    pdf.rect(margin, rec_y, usable_w, rec_h, style="DF")

    pdf.set_xy(margin + 4, rec_y + 3)
    pdf.set_font(font_family, "B", 10.5)
    rec_line = (
        f"Recommended Crop: {slip_data.get('crop_en', '')}   |   "
        f"Soil Match: {slip_data.get('soil_match', '')}%   |   "
        f"Eco Score: {slip_data.get('eco_score', '')}/100"
    )
    pdf.cell(usable_w - 8, 7, _ascii_pdf(rec_line))
    pdf.set_y(rec_y + rec_h + 6)

    # Market Price & Acreage Budget Table
    pdf.set_font(font_family, "B", 11)
    pdf.set_text_color(27, 94, 32)
    pdf.cell(usable_w, 7, _ascii_pdf("Market Price & Acreage Budget"), new_x="LMARGIN", new_y="NEXT")

    rows = [
        ("Crop Duration", slip_data.get("duration", "")),
        ("Current APMC Mandi Rate", slip_data.get("mandi_price", "")),
        ("Govt Support Price (MSP)", slip_data.get("msp_price", "")),
        ("Fair Selling Advice", slip_data.get("sell_tip_en", "")),
        ("Total Seeds Needed", slip_data.get("seed_kg", "")),
        ("Organic Compost Bags", slip_data.get("compost_bags", "")),
        ("Est. Cultivation Cost", slip_data.get("total_cost", "")),
        ("Est. Net Profit In Hand", slip_data.get("net_profit", "")),
    ]

    key_w = 58
    val_w = usable_w - key_w
    pdf.set_text_color(31, 58, 38)
    pdf.set_draw_color(180, 210, 185)

    for idx, (label, value) in enumerate(rows):
        fill = idx % 2 == 0
        if fill:
            pdf.set_fill_color(248, 252, 248)
        y_start = pdf.get_y()
        pdf.set_font(font_family, "B", 9.5)
        pdf.set_xy(margin, y_start)
        pdf.cell(key_w, 8, _ascii_pdf(label), border=1, fill=fill)

        pdf.set_font(font_family, "", 9.5)
        pdf.set_xy(margin + key_w, y_start)
        pdf.multi_cell(val_w, 8, _ascii_pdf(value), border=1, fill=fill, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)

    # Organic Fertilizers & Water Care
    pdf.set_font(font_family, "B", 11)
    pdf.set_text_color(27, 94, 32)
    pdf.cell(usable_w, 7, _ascii_pdf("Organic Fertilizers & Water Care"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(31, 58, 38)
    pdf.set_font(font_family, "", 9.5)
    for org in slip_data.get("organic_en", []):
        pdf.set_x(margin + 2)
        pdf.multi_cell(usable_w - 2, 6, _ascii_pdf(f"- {org}"), new_x="LMARGIN", new_y="NEXT")

    for tip in (slip_data.get("irrigation_en", ""), slip_data.get("rotation_en", "")):
        if tip:
            pdf.set_x(margin + 2)
            pdf.multi_cell(usable_w - 2, 6, _ascii_pdf(f"- {tip}"), new_x="LMARGIN", new_y="NEXT")

    out = pdf.output()
    return bytes(out) if isinstance(out, (bytes, bytearray)) else out.encode("latin-1")


init_db()
model = joblib.load("crop_model.pkl")

st.set_page_config(page_title="🌾 ಹಸಿರು ಕೃಷಿ ಮಿತ್ರ | Green Harvest Farmer Friend", page_icon="🌾", layout="wide")

# --- VIBRANT GOLDEN HARVEST & EMERALD THEME (BRIGHT, LIVELY & ZERO DARK BOXES) ---
st.markdown("""
<style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: linear-gradient(160deg, #FFFDE7 0%, #E8F5E9 55%, #FFF8E1 100%) !important;
        color: #1F3A26 !important;
    }
    .stApp p, .stApp span, .stApp div, .stApp li, .stMarkdown, label {
        color: #1F3A26 !important;
    }
    h1 {
        color: #1B5E20 !important;
        font-weight: 900 !important;
        text-shadow: 1px 1px 0px #C8E6C9;
    }
    h2, h3, h4 {
        color: #2E7D32 !important;
        font-weight: 800 !important;
    }
    button[data-baseweb="tab"] {
        background-color: #FFFFFF !important;
        border: 2px solid #43A047 !important;
        border-radius: 14px !important;
        padding: 10px 18px !important;
        margin-right: 8px !important;
        font-size: 16px !important;
        font-weight: 800 !important;
        color: #2E7D32 !important;
        box-shadow: 0 3px 8px rgba(67, 160, 71, 0.15) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #2E7D32 0%, #43A047 100%) !important;
        border: 2px solid #FFB300 !important;
        box-shadow: 0 4px 12px rgba(46, 125, 50, 0.3) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p,
    button[data-baseweb="tab"][aria-selected="true"] span,
    button[data-baseweb="tab"][aria-selected="true"] div {
        color: #FFFFFF !important;
    }
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    input {
        background-color: #FFFFFF !important;
        color: #1F3A26 !important;
        border: 2px solid #43A047 !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }
    div[role="radiogroup"] > label {
        background-color: #FFFFFF !important;
        border: 2px solid #66BB6A !important;
        border-radius: 12px !important;
        padding: 8px 14px !important;
        margin-bottom: 6px !important;
        box-shadow: 0 2px 6px rgba(67, 160, 71, 0.1) !important;
    }
    .stButton > button, .stDownloadButton > button {
        background: linear-gradient(135deg, #2E7D32 0%, #43A047 65%, #F9A825 100%) !important;
        color: #FFFFFF !important;
        font-size: 17px !important;
        font-weight: 800 !important;
        border-radius: 14px !important;
        padding: 0.7rem 1.2rem !important;
        border: 2px solid #2E7D32 !important;
        box-shadow: 0 4px 14px rgba(46, 125, 50, 0.28) !important;
    }
    .stButton > button p, .stButton > button span, .stButton > button div,
    .stDownloadButton > button p, .stDownloadButton > button span, .stDownloadButton > button div {
        color: #FFFFFF !important;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 2px solid #81C784 !important;
        border-left: 8px solid #FFB300 !important;
        padding: 14px 16px !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.06) !important;
    }
    div[data-testid="stMetricLabel"] p {
        color: #2E7D32 !important;
        font-weight: 700 !important;
        font-size: 14px !important;
    }
    div[data-testid="stMetricValue"] div {
        color: #E65100 !important;
        font-weight: 900 !important;
        font-size: 24px !important;
    }
    div[data-testid="stAlert"], div[data-testid="stAlertContainer"], div[data-testid="stNotification"], [role="alert"] {
        background-color: #E8F5E9 !important;
        border: 2px solid #43A047 !important;
        border-left: 8px solid #2E7D32 !important;
        border-radius: 12px !important;
        color: #1B5E20 !important;
    }
    div[data-testid="stAlert"] p, [role="alert"] p {
        color: #1B5E20 !important;
        font-weight: 800 !important;
    }
    ul[data-baseweb="menu"], ul[data-baseweb="menu"] li {
        background-color: #FFFFFF !important;
        color: #1F3A26 !important;
    }
    /* Compact 9pt styling for top language selector */
    div[data-testid="stRadio"]:first-of-type label p,
    div[data-testid="stRadio"]:first-of-type div[role="radiogroup"] label p {
        font-size: 9pt !important;
        font-weight: 600 !important;
    }
    div[data-testid="stRadio"]:first-of-type div[role="radiogroup"] > label {
        padding: 3px 8px !important;
        margin-bottom: 2px !important;
    }
</style>
""", unsafe_allow_html=True)

ADMIN_USER = "admin"
ADMIN_PASS = "admin123"

if "role" not in st.session_state:
    st.session_state.role = None
if "farmer" not in st.session_state:
    st.session_state.farmer = None

# Built-in village climate presets for instant no-API weather lookup
VILLAGE_WEATHER = {
    "Kalaburagi": {"temp": 31.0, "hum": 48.0, "rain": 75.0},
    "Belagavi": {"temp": 25.5, "hum": 74.0, "rain": 165.0},
    "Hubballi-Dharwad": {"temp": 27.0, "hum": 62.0, "rain": 110.0},
    "Mysuru": {"temp": 26.0, "hum": 68.0, "rain": 125.0},
    "Bengaluru": {"temp": 25.0, "hum": 65.0, "rain": 120.0},
    "Raichur": {"temp": 32.5, "hum": 44.0, "rain": 65.0},
    "Davanagere": {"temp": 28.0, "hum": 58.0, "rain": 95.0},
    "Vijayapura": {"temp": 30.5, "hum": 46.0, "rain": 70.0},
}

def show_banner(msg, bg="#E8F5E9", border="#2E7D32", text_color="#144D18"):
    clean_msg = msg.replace("### ", "").replace("## ", "")
    st.markdown(f"""
        <div style="background-color:{bg}; border:2px solid {border}; border-left:8px solid {border};
                    padding:14px 18px; border-radius:12px; margin:10px 0; box-shadow:0 2px 6px rgba(0,0,0,0.06);">
            <span style="color:{text_color} !important; font-size:19px; font-weight:800; line-height:1.4;">{clean_msg}</span>
        </div>
    """, unsafe_allow_html=True)

def play_voice(text, lang_code, label_text):
    clean = text.replace("*", "").replace("#", "").replace("₹", " Rupees ")
    try:
        tts = gTTS(text=clean, lang=lang_code)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        st.markdown(f"#### {label_text}")
        st.audio(audio_bytes.getvalue(), format="audio/mp3", autoplay=True)
    except Exception:
        st.caption("🔊 Connect to internet for voice playback.")

UI = {
    "en": {
        "banner_title": "🌾 Green Harvest — Complete Farmer Companion",
        "banner_sub": "💰 Best Market Price Crops  |  🧮 Acreage Profit & Seed Plan  |  📸 Leaf Bacteria Doctor  |  ⏰ Voice Alarm  |  🏛️ Govt Schemes",
        "tab_farmer": "👨‍🌾 Farmer Entry (Login / Register)",
        "tab_admin": "🔐 Admin Corner (Owner Only)",
        "farmer_welcome": "🙏 Welcome Farmer Friend! Enter your details below:",
        "auth_choice": "👉 Are you visiting for the first time?",
        "existing_opt": "📲 Already Registered (Login with Mobile)",
        "new_opt": "🆕 New Farmer (5-Second Registration)",
        "mob_label": "📱 Your 10-Digit Mobile Number",
        "name_label": "👤 Your Full Name",
        "village_label": "🏡 Your Village / Taluk Name",
        "enter_btn": "🚜 Enter My Farm Dashboard",
        "reg_btn": "✅ Register & Start",
        "err_not_reg": "❌ Mobile number not registered yet. Please choose 'New Farmer' above.",
        "err_already_reg": "⚠️ Mobile number already registered! Choose 'Already Registered' to enter.",
        "err_invalid": "❌ Please enter your Name, Village, and a valid 10-digit Mobile Number.",
        "admin_title": "🔐 Project Owner Login",
        "admin_sub": "Only the project owner can view farmer logs and crop demand.",
        "admin_user": "👤 Admin Username",
        "admin_pass": "🔑 Admin Password",
        "admin_btn": "🛡️ Open Admin Dashboard",
        "admin_err": "❌ Wrong username or password.",
        "logged_in_bar": "👨‍🌾 Farmer:",
        "village_bar": "📍 Village:",
        "mob_bar": "📱 Mobile:",
        "logout_btn": "🚪 Exit / Logout",
        "nav_crop": "🌾 1. Best Crop, Price & Budget",
        "nav_doctor": "📸 2. Leaf Bacteria Doctor",
        "nav_alarm": "⏰ 3. Farm Voice Alarm",
        "nav_schemes": "🏛️ 4. Govt Schemes & Subsidies",
        "mode_label": "🧭 How would you like to check your land?",
        "mode_easy": "🌱 Easy Way (No Soil Lab Report Needed — Pick Soil & Weather)",
        "mode_lab": "🧪 Soil Card Way (Enter Numbers from Soil Health Card)",
        "soil_type": "🌍 What type of soil is in your field?",
        "soil_options": {
            "black": "⬛ Black Cotton Soil (Deep dark soil)",
            "red": "🟫 Red Soil (Reddish / loamy soil)",
            "alluvial": "🟨 River / Alluvial Soil (Soft fertile silt)",
            "sandy": "🏜️ Sandy Soil (Light, fast-draining soil)"
        },
        "season_type": "🌦️ How is the rain and weather right now?",
        "season_options": {
            "heavy": "🌧️ Heavy Rain / Monsoon Season",
            "moderate": "⛅ Normal Rain / Pleasant Weather",
            "dry": "☀️ Hot Sun & Very Less Rain (Dry)"
        },
        "city_pick": "📍 Quick Village / District Weather Auto-Fill:",
        "acre_lbl": "📐 Enter Your Farm Land Size (in Acres):",
        "n_label": "🧪 Nitrogen (N) in soil",
        "p_label": "🧪 Phosphorus (P) in soil",
        "k_label": "🧪 Potassium (K) in soil",
        "temp_label": "🌡️ Temperature (°C)",
        "hum_label": "💧 Air Moisture / Humidity (%)",
        "ph_label": "⚗️ Soil pH Value",
        "rain_label": "🌧️ Expected Rainfall (mm)",
        "btn_predict": "🌾💰 Calculate Best Crop, Market Price & Acreage Profit",
        "result_header": "✅ Best High-Profit Crop for Your Land:",
        "conf": "🎯 Soil Match",
        "eco_score": "🌿 Eco-Care Score",
        "water": "💧 Water Needed",
        "alt_crops": "🌾 Other Profitable Crops for Your Soil:",
        "price_title": "💰 Today's Market Price & Profit Guarantee (Sell at Right Price!)",
        "mandi_lbl": "🏪 Current APMC Mandi Rate",
        "msp_lbl": "🏛️ Govt. Support Price (MSP)",
        "inc_lbl": "💵 Gross Income (1 Acre)",
        "tbl_cols": ["🌾 Crop", "🎯 Soil Match", "🏪 Mandi Rate (₹/Q)", "🏛️ Govt MSP (₹/Q)", "💵 Est. Income/Acre (₹)"],
        "plan_header": "🌿 Natural Fertilizer & Water-Saving Guide",
        "org_title": "🧪 Homemade & Organic Manure Advice",
        "wat_title": "💧 Watering & Next-Season Crop Rotation",
        "listen_btn": "🔊 Tap Here to Listen in Your Voice (Audio Guide)",
        "dl_label": "📄 Download My Farmer Advisory Slip (Save / Print)",
        "doc_title": "📸 Crop Leaf Bacteria & Infection Doctor",
        "doc_sub": "Take a photo of the infected crop leaf or upload an image to detect bacteria/disease and get medicine advice.",
        "doc_cam": "📷 Take Photo Using Phone / Laptop Camera",
        "doc_up": "📁 Or Upload Leaf Photo from Gallery",
        "doc_btn": "🔬 Scan Leaf & Identify Bacteria / Medicine",
        "doc_res": "🩺 Detected Condition:",
        "doc_cause": "🔎 Why This Happens:",
        "doc_org": "🌿 First Choice: Eco-Friendly Organic Bio-Treatment",
        "doc_med": "💊 Targeted Agricultural Bactericide / Antibiotic Medicine",
        "alm_title": "⏰ Field Work Voice Alarm & Reminder",
        "alm_sub": "Set a voice alarm while farming — your phone/browser will ring and speak the task in your language!",
        "alm_task_label": "📋 Select Farm Work Task:",
        "alm_tasks": [
            "💧 Time to water the crops / turn on drip irrigation!",
            "🌿 Time to spray organic Neem oil / bio-fertilizer!",
            "💊 Time to apply bacterial leaf medicine!",
            "🌱 Time to check soil moisture and weeds!"
        ],
        "alm_custom": "✍️ Or type your own reminder message:",
        "alm_sec": "⏱️ Ring alarm after how many seconds?",
        "alm_btn": "🔔 Start Farm Voice Alarm",
        "alm_wait": "⏳ Farm timer running... Keep this screen open while working.",
        "alm_ring": "🚨 FARM ALARM RINGING! 🚨",
        "sch_title": "🏛️ Government Farming Subsidies, Crop Insurance & Financial Schemes",
        "sch_sub": "Apply for these official schemes to get drip irrigation subsidies, crop insurance, and ₹6,000/year support."
    },
    "kn": {
        "banner_title": "🌾 ಹಸಿರು ಕೃಷಿ ಮಿತ್ರ — ಸಂಪೂರ್ಣ ರೈತ ಸಹಾಯಕ",
        "banner_sub": "💰 ಮಾರುಕಟ್ಟೆ ಬೆಲೆ  |  🧮 ಎಕರೆ ಲಾಭದ ಲೆಕ್ಕ  |  📸 ಎಲೆ ರೋಗ ವೈದ್ಯ  |  ⏰ ಧ್ವನಿ ಅಲಾರಾಂ  |  🏛️ ಸರ್ಕಾರಿ ಸಬ್ಸಿಡಿ",
        "tab_farmer": "👨‍🌾 ರೈತರ ಪ್ರವೇಶ (ಒಳಗೆ ಬನ್ನಿ / ಹೊಸ ಹೆಸರು)",
        "tab_admin": "🔐 ಅಡ್ಮಿನ್ ವಿಭಾಗ (ಮಾಲೀಕರಿಗೆ ಮಾತ್ರ)",
        "farmer_welcome": "🙏 ನಮಸ್ಕಾರ ರೈತ ಬಾಂಧವರೇ! ಕೆಳಗೆ ನಿಮ್ಮ ಮಾಹಿತಿ ಹಾಕಿ:",
        "auth_choice": "👉 ನೀವು ಮೊದಲ ಬಾರಿ ಈ ವೆಬ್‌ಸೈಟ್ ಬಳಸುತ್ತಿದ್ದೀರಾ?",
        "existing_opt": "📲 ಈಗಾಗಲೇ ಹೆಸರು ನೋಂದಾಯಿಸಿದ್ದೇನೆ (ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಹಾಕಿ)",
        "new_opt": "🆕 ಹೊಸ ರೈತರು (5 ಸೆಕೆಂಡ್‌ನಲ್ಲಿ ಹೆಸರು ಸೇರಿಸಿ)",
        "mob_label": "📱 ನಿಮ್ಮ 10 ಅಂಕಿಯ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ",
        "name_label": "👤 ನಿಮ್ಮ ಪೂರ್ಣ ಹೆಸರು",
        "village_label": "🏡 ನಿಮ್ಮ ಊರು / ಗ್ರಾಮದ ಹೆಸರು",
        "enter_btn": "🚜 ಒಳಗೆ ಹೋಗಿ ಬೆಳೆ ಮತ್ತು ಬೆಲೆ ತಿಳಿಯಿರಿ",
        "reg_btn": "✅ ಹೆಸರು ಸೇರಿಸಿ ಒಳಗೆ ಬನ್ನಿ",
        "err_not_reg": "❌ ಈ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಇನ್ನೂ ಸೇರಿಲ್ಲ. ಮೇಲೆ 'ಹೊಸ ರೈತರು' ಆಯ್ಕೆ ಮಾಡಿ.",
        "err_already_reg": "⚠️ ಈ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಈಗಾಗಲೇ ಇದೆ! ಮೇಲೆ 'ಈಗಾಗಲೇ ಹೆಸರು ನೋಂದಾಯಿಸಿದ್ದೇನೆ' ಒತ್ತಿ.",
        "err_invalid": "❌ ದಯವಿಟ್ಟು ನಿಮ್ಮ ಹೆಸರು, ಊರು ಮತ್ತು 10 ಅಂಕಿಯ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ಸರಿಯಾಗಿ ಹಾಕಿ.",
        "admin_title": "🔐 ಅಡ್ಮಿನ್ ಲಾಗಿನ್",
        "admin_sub": "ಯಾವ ರೈತರು ಯಾವ ಬೆಳೆ ನೋಡಿದ್ದಾರೆ ಎಂದು ತಿಳಿಯಲು ಮಾತ್ರ.",
        "admin_user": "👤 ಅಡ್ಮಿನ್ ಹೆಸರು (Username)",
        "admin_pass": "🔑 ಪಾಸ್‌ವರ್ಡ್ (Password)",
        "admin_btn": "🛡️ ಅಡ್ಮಿನ್ ಪುಟ ತೆರೆಯಿರಿ",
        "admin_err": "❌ ಹೆಸರು ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ತಪ್ಪಾಗಿದೆ.",
        "logged_in_bar": "👨‍🌾 ರೈತರು:",
        "village_bar": "📍 ಊರು:",
        "mob_bar": "📱 ಮೊಬೈಲ್:",
        "logout_btn": "🚪 ಹೊರಗೆ ಹೋಗಿ",
        "nav_crop": "🌾 1. ಬೆಳೆ, ಬೆಲೆ ಮತ್ತು ಎಕರೆ ಲಾಭ",
        "nav_doctor": "📸 2. ಎಲೆ ಬ್ಯಾಕ್ಟೀರಿಯಾ ವೈದ್ಯ",
        "nav_alarm": "⏰ 3. ಹೊಲದ ಧ್ವನಿ ಅಲಾರಾಂ",
        "nav_schemes": "🏛️ 4. ಸರ್ಕಾರಿ ಯೋಜನೆ ಮತ್ತು ಸಬ್ಸಿಡಿ",
        "mode_label": "🧭 ನಿಮ್ಮ ಹೊಲದ ಮಾಹಿತಿಯನ್ನು ಹೇಗೆ ನೀಡಲು ಬಯಸುತ್ತೀರಿ?",
        "mode_easy": "🌱 ಸುಲಭ ವಿಧಾನ (ಮಣ್ಣಿನ ಕಾರ್ಡ್ ಬೇಡ — ಬರಿ ಮಣ್ಣು ಮತ್ತು ಮಳೆ ಆಯ್ಕೆ ಮಾಡಿ)",
        "mode_lab": "🧪 ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಇದೆ (ಕಾರ್ಡ್‌ನಲ್ಲಿರುವ ಅಂಕಿಗಳನ್ನು ಹಾಕಿ)",
        "soil_type": "🌍 ನಿಮ್ಮ ಹೊಲದ ಮಣ್ಣು ಯಾವ ತರಹ ಇದೆ?",
        "soil_options": {
            "black": "⬛ ಕಪ್ಪು ಮಣ್ಣು (ಎರೆ ಮಣ್ಣು)",
            "red": "🟫 ಕೆಂಪು ಮಣ್ಣು",
            "alluvial": "🟨 ಮೆಕ್ಕಲು ಮಣ್ಣು (ಹೊಳೆ/ನದಿ ಪಕ್ಕದ ಫಲವತ್ತಾದ ಮಣ್ಣು)",
            "sandy": "🏜️ ಮರಳು ಮಿಶ್ರಿತ ಮಣ್ಣು (ಹಗುರ ಮಣ್ಣು)"
        },
        "season_type": "🌦️ ಈಗ ನಿಮ್ಮ ಊರಿನಲ್ಲಿ ಮಳೆ ಮತ್ತು ಬಿಸಿಲು ಹೇಗಿದೆ?",
        "season_options": {
            "heavy": "🌧️ ಜೋರು ಮಳೆ / ಮಳೆಗಾಲ",
            "moderate": "⛅ ಸಾಧಾರಣ ಮಳೆ / ತಂಪಾದ ವಾತಾವರಣ",
            "dry": "☀️ ಜಾಸ್ತಿ ಬಿಸಿಲು ಮತ್ತು ಕಡಿಮೆ ಮಳೆ (ಒಣ ಹವೆ)"
        },
        "city_pick": "📍 ನಿಮ್ಮ ಜಿಲ್ಲೆ / ಊರಿನ ಹವಾಮಾನ ಆಯ್ಕೆ ಮಾಡಿ:",
        "acre_lbl": "📐 ನಿಮ್ಮ ಹೊಲದ ವಿಸ್ತೀರ್ಣ ಹಾಕಿ (ಎಕರೆಗಳಲ್ಲಿ):",
        "n_label": "🧪 ಸಾರಜನಕ (Nitrogen - N)",
        "p_label": "🧪 ರಂಜಕ (Phosphorus - P)",
        "k_label": "🧪 ಪೊಟ್ಯಾಶ್ (Potassium - K)",
        "temp_label": "🌡️ ಬಿಸಿಲು / ಉಷ್ಣಾಂಶ (°C)",
        "hum_label": "💧 ಗಾಳಿಯಲ್ಲಿ ತೇವಾಂಶ (%)",
        "ph_label": "⚗️ ಮಣ್ಣಿನ ರಸಸಾರ (pH)",
        "rain_label": "🌧️ ಮಳೆಯ ಪ್ರಮಾಣ (mm)",
        "btn_predict": "🌾💰 ಉತ್ತಮ ಬೆಳೆ, ಇಂದಿನ ಮಂಡಿ ಬೆಲೆ ಮತ್ತು ಎಕರೆ ಲಾಭ ತೋರಿಸಿ",
        "result_header": "✅ ನಿಮ್ಮ ಹೊಲಕ್ಕೆ ಅತಿ ಹೆಚ್ಚು ಲಾಭ ತರುವ ಬೆಳೆ:",
        "conf": "🎯 ಮಣ್ಣಿನ ಹೊಂದಾಣಿಕೆ",
        "eco_score": "🌿 ಪರಿಸರ ರಕ್ಷಣೆ ಅಂಕ",
        "water": "💧 ನೀರಿನ ಅವಶ್ಯಕತೆ",
        "alt_crops": "🌾 ನಿಮ್ಮ ಮಣ್ಣಿಗೆ ಹೊಂದುವ ಇತರ ಲಾಭದಾಯಕ ಬೆಳೆಗಳು:",
        "price_title": "💰 ಇಂದಿನ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಮತ್ತು ಲಾಭದ ಖಾತರಿ (ಸರಿಯಾದ ಬೆಲೆಗೆ ಮಾರಿ!)",
        "mandi_lbl": "🏪 ಇಂದಿನ APMC ಮಂಡಿ ಬೆಲೆ",
        "msp_lbl": "🏛️ ಸರ್ಕಾರದ ಬೆಂಬಲ ಬೆಲೆ (MSP)",
        "inc_lbl": "💵 1 ಎಕರೆ ಒಟ್ಟು ಆದಾಯ",
        "tbl_cols": ["🌾 ಬೆಳೆ", "🎯 ಹೊಂದಾಣಿಕೆ", "🏪 ಮಂಡಿ ಬೆಲೆ (₹/ಕ್ವಿಂಟಾಲ್)", "🏛️ MSP ಬೆಲೆ (₹/ಕ್ವಿಂಟಾಲ್)", "💵 ಎಕರೆಗೆ ಆದಾಯ (₹)"],
        "plan_header": "🌿 ನಿಮ್ಮ ಹೊಲಕ್ಕೆ ಸಾವಯವ ಗೊಬ್ಬರ ಮತ್ತು ನೀರು ಉಳಿಸುವ ಸಲಹೆ",
        "org_title": "🧪 ಮನೆಯಲ್ಲೇ ತಯಾರಿಸುವ ನೈಸರ್ಗಿಕ ಗೊಬ್ಬರ ಸಲಹೆ",
        "wat_title": "💧 ನೀರು ಹಾಯಿಸುವ ಮತ್ತು ಮುಂದಿನ ಬೆಳೆ ಸಲಹೆ",
        "listen_btn": "🔊 ಧ್ವನಿ ಮೂಲಕ ಬೆಲೆ ಮತ್ತು ಸಲಹೆ ಕೇಳಿ (Audio Guide)",
        "dl_label": "📄 ನನ್ನ ಕೃಷಿ ಸಲಹಾ ಚೀಟಿ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ (Save / Print)",
        "doc_title": "📸 ಬೆಳೆ ಎಲೆ ರೋಗ ಮತ್ತು ಬ್ಯಾಕ್ಟೀರಿಯಾ ಪತ್ತೆ ವೈದ್ಯ",
        "doc_sub": "ರೋಗ ಬಂದಿರುವ ಎಲೆಯ ಫೋಟೋ ತೆಗೆಯಿರಿ ಅಥವಾ ಗ್ಯಾಲರಿಯಿಂದ ಹಾಕಿ — ಬ್ಯಾಕ್ಟೀರಿಯಾ ರೋಗ ಮತ್ತು ಔಷಧ ತಿಳಿಯಿರಿ.",
        "doc_cam": "📷 ಕ್ಯಾಮೆರಾದಿಂದ ಎಲೆಯ ಫೋಟೋ ತೆಗೆಯಿರಿ",
        "doc_up": "📁 ಅಥವಾ ಫೋನ್‌ನಿಂದ ಎಲೆಯ ಫೋಟೋ ಆಯ್ಕೆ ಮಾಡಿ",
        "doc_btn": "🔬 ಎಲೆ ಪರೀಕ್ಷಿಸಿ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಮತ್ತು ಔಷಧ ತಿಳಿಯಿರಿ",
        "doc_res": "🩺 ಪತ್ತೆಯಾದ ರೋಗ:",
        "doc_cause": "🔎 ರೋಗ ಬರಲು ಕಾರಣ:",
        "doc_org": "🌿 ಮೊದಲ ಆಯ್ಕೆ: ಸಾವಯವ ಮತ್ತು ಜೈವಿಕ ಚಿಕಿತ್ಸೆ",
        "doc_med": "💊 ಬ್ಯಾಕ್ಟೀರಿಯಾ ತಡೆಯಲು ಬಳಸಬೇಕಾದ ಔಷಧ (Antibiotic)",
        "alm_title": "⏰ ಹೊಲದ ಕೆಲಸದ ಧ್ವನಿ ಅಲಾರಾಂ (Voice Alarm)",
        "alm_sub": "ಹೊಲದಲ್ಲಿ ಕೆಲಸ ಮಾಡುವಾಗ ನೀರು ಹಾಯಿಸಲು ಅಥವಾ ಔಷಧ ಸಿಂಪಡಿಸಲು ಕನ್ನಡದಲ್ಲೇ ಧ್ವನಿ ಅಲಾರಾಂ ಇಟ್ಟುಕೊಳ್ಳಿ!",
        "alm_task_label": "📋 ಯಾವ ಕೆಲಸಕ್ಕೆ ಅಲಾರಾಂ ಬೇಕು ಆಯ್ಕೆ ಮಾಡಿ:",
        "alm_tasks": [
            "💧 ಹೊಲಕ್ಕೆ ನೀರು ಹಾಯಿಸುವ ಸಮಯವಾಗಿದೆ, ಮೋಟಾರ್ ಆನ್ ಮಾಡಿ!",
            "🌿 ಬೆಳೆಗೆ ಬೇವಿನ ಎಣ್ಣೆ ಮತ್ತು ಸಾವಯವ ಗೊಬ್ಬರ ಸಿಂಪಡಿಸುವ ಸಮಯವಾಗಿದೆ!",
            "💊 ಎಲೆ ರೋಗದ ಔಷಧ ಸಿಂಪಡಿಸುವ ಸಮಯವಾಗಿದೆ!",
            "🌱 ಹೊಲದಲ್ಲಿ ಕಳೆ ಮತ್ತು ತೇವಾಂಶ ಪರಿಶೀಲಿಸುವ ಸಮಯವಾಗಿದೆ!"
        ],
        "alm_custom": "✍️ ಅಥವಾ ನಿಮ್ಮದೇ ಆದ ನೆನಪಿನ ಮಾತು ಬರೆಯಿರಿ:",
        "alm_sec": "⏱️ ಎಷ್ಟು ಸೆಕೆಂಡ್ ನಂತರ ಅಲಾರಾಂ ಬಾರಿಸಬೇಕು?",
        "alm_btn": "🔔 ಧ್ವನಿ ಅಲಾರಾಂ ಚಾಲೂ ಮಾಡಿ",
        "alm_wait": "⏳ ಅಲಾರಾಂ ಸಮಯ ನಡೆಯುತ್ತಿದೆ... ಕೆಲಸ ಮಾಡುವಾಗ ಈ ಪರದೆ ತೆರೆದಿರಲಿ.",
        "alm_ring": "🚨 ಹೊಲದ ಕೆಲಸದ ಅಲಾರಾಂ ಬಾರಿಸುತ್ತಿದೆ! 🚨",
        "sch_title": "🏛️ ರೈತರಿಗಾಗಿ ಸರ್ಕಾರದ ಸಬ್ಸಿಡಿ, ಬೆಳೆ ವಿಮೆ ಮತ್ತು ಆರ್ಥಿಕ ಯೋಜನೆಗಳು",
        "sch_sub": "ಹನಿ ನೀರಾವರಿ ಸಬ್ಸಿಡಿ, ಬೆಳೆ ವಿಮೆ ಮತ್ತು ವರ್ಷಕ್ಕೆ ₹6,000 ಸಹಾಯಧನ ಪಡೆಯಲು ಈ ಯೋಜನೆಗಳಿಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ."
    },
    "hi": {
        "banner_title": "🌾 हरा-भरा किसान मित्र — संपूर्ण किसान सहायक",
        "banner_sub": "💰 मंडी भाव  |  🧮 एकड़ मुनाफा हिसाब  |  📸 पत्ती रोग डॉक्टर  |  ⏰ आवाज़ अलार्म  |  🏛️ सरकारी योजनाएं",
        "tab_farmer": "👨‍🌾 किसान प्रवेश (लॉगिन / नया नाम जोड़ें)",
        "tab_admin": "🔐 एडमिन भाग (केवल मालिक के लिए)",
        "farmer_welcome": "🙏 राम-राम किसान भाई! नीचे अपनी जानकारी भरें:",
        "auth_choice": "👉 क्या आप पहली बार इस वेबसाइट पर आए हैं?",
        "existing_opt": "📲 पहले से नाम जुड़ा है (मोबाइल नंबर डालें)",
        "new_opt": "🆕 नया किसान (5 सेकंड में नाम जोड़ें)",
        "mob_label": "📱 आपका 10 अंकों का मोबाइल नंबर",
        "name_label": "👤 आपका पूरा नाम",
        "village_label": "🏡 आपके गाँव / तहसील का नाम",
        "enter_btn": "🚜 अंदर जाएं और फसल व भाव जानें",
        "reg_btn": "✅ नाम जोड़ें और शुरू करें",
        "err_not_reg": "❌ यह मोबाइल नंबर अभी जुड़ा नहीं है। ऊपर 'नया किसान' चुनें।",
        "err_already_reg": "⚠️ यह मोबाइल नंबर पहले से जुड़ा है! ऊपर 'पहले से नाम जुड़ा है' चुनें।",
        "err_invalid": "❌ कृपया अपना नाम, गाँव और 10 अंकों का सही मोबाइल नंबर डालें।",
        "admin_title": "🔐 एडमिन लॉगिन",
        "admin_sub": "किस किसान ने कौन सी फसल देखी, यह जानने के लिए।",
        "admin_user": "👤 एडमिन नाम (Username)",
        "admin_pass": "🔑 पासवर्ड (Password)",
        "admin_btn": "🛡️ एडमिन डैशबोर्ड खोलें",
        "admin_err": "❌ नाम या पासवर्ड गलत है।",
        "logged_in_bar": "👨‍🌾 किसान:",
        "village_bar": "📍 गाँव:",
        "mob_bar": "📱 मोबाइल:",
        "logout_btn": "🚪 बाहर निकलें",
        "nav_crop": "🌾 1. फसल, मंडी भाव और एकड़ मुनाफा",
        "nav_doctor": "📸 2. पत्ती बैक्टीरिया डॉक्टर",
        "nav_alarm": "⏰ 3. खेत का आवाज़ अलार्म",
        "nav_schemes": "🏛️ 4. सरकारी योजनाएं और सब्सिडी",
        "mode_label": "🧭 आप अपने खेत की जानकारी कैसे देना चाहते हैं?",
        "mode_easy": "🌱 आसान तरीका (मिट्टी जांच कार्ड नहीं चाहिए — बस मिट्टी और मौसम चुनें)",
        "mode_lab": "🧪 मिट्टी जांच कार्ड है (कार्ड के नंबर भरें)",
        "soil_type": "🌍 आपके खेत की मिट्टी कैसी है?",
        "soil_options": {
            "black": "⬛ काली मिट्टी (कपास वाली गहरी मिट्टी)",
            "red": "🟫 लाल मिट्टी",
            "alluvial": "🟨 दोमट / जलोढ़ मिट्टी (नदी किनारे की उपजाऊ मिट्टी)",
            "sandy": "🏜️ रेतीली / बलुई मिट्टी (हल्की मिट्टी)"
        },
        "season_type": "🌦️ अभी आपके इलाके में बारिश और मौसम कैसा है?",
        "season_options": {
            "heavy": "🌧️ तेज बारिश / बरसात का मौसम",
            "moderate": "⛅ हल्की-मध्यम बारिश / सामान्य मौसम",
            "dry": "☀️ तेज धूप और कम बारिश (सूखा मौसम)"
        },
        "city_pick": "📍 अपने जिले / शहर का मौसम चुनें:",
        "acre_lbl": "📐 अपने खेत का क्षेत्रफल डालें (एकड़ में):",
        "n_label": "🧪 मिट्टी में नाइट्रोजन (N)",
        "p_label": "🧪 मिट्टी में फास्फोरस (P)",
        "k_label": "🧪 मिट्टी में पोटाश (K)",
        "temp_label": "🌡️ गर्मी / तापमान (°C)",
        "hum_label": "💧 हवा में नमी (%)",
        "ph_label": "⚗️ मिट्टी का पीएच (pH)",
        "rain_label": "🌧️ अनुमानित बारिश (mm)",
        "btn_predict": "🌾💰 सबसे अच्छी फसल, मंडी भाव और एकड़ मुनाफा जानें",
        "result_header": "✅ आपके खेत में सबसे ज्यादा मुनाफा देने वाली फसल:",
        "conf": "🎯 मिट्टी मिलान",
        "eco_score": "🌿 प्रकृति सुरक्षा अंक",
        "water": "💧 पानी की जरूरत",
        "alt_crops": "🌾 आपकी मिट्टी के लिए अन्य फायदेमंद फसलें:",
        "price_title": "💰 आज का मंडी भाव और मुनाफा गारंटी (सही दाम पर बेचें!)",
        "mandi_lbl": "🏪 आज का मंडी भाव",
        "msp_lbl": "🏛️ सरकारी समर्थन मूल्य (MSP)",
        "inc_lbl": "💵 1 एकड़ कुल आय",
        "tbl_cols": ["🌾 फसल", "🎯 मिलान", "🏪 मंडी भाव (₹/क्विंटल)", "🏛️ MSP भाव (₹/क्विंटल)", "💵 प्रति एकड़ आय (₹)"],
        "plan_header": "🌿 आपके खेत के लिए देसी खाद और पानी बचाने की सलाह",
        "org_title": "🧪 घर की बनी जैविक खाद की सलाह",
        "wat_title": "💧 सिंचाई और अगली फसल की सलाह",
        "listen_btn": "🔊 आवाज़ में भाव और सलाह सुनें (ऑडियो गाइड)",
        "dl_label": "📄 मेरी किसान सलाह पर्ची डाउनलोड करें (Save / Print)",
        "doc_title": "📸 फसल पत्ती रोग और बैक्टीरिया डॉक्टर",
        "doc_sub": "बीमार पत्ती की फोटो खींचें या अपलोड करें — बैक्टीरिया की पहचान और सही दवा की जानकारी पाएं।",
        "doc_cam": "📷 कैमरे से पत्ती की फोटो खींचें",
        "doc_up": "📁 या गैलरी से पत्ती की फोटो चुनें",
        "doc_btn": "🔬 पत्ती की जांच करें और दवा जानें",
        "doc_res": "🩺 पहचानी गई बीमारी:",
        "doc_cause": "🔎 बीमारी का कारण:",
        "doc_org": "🌿 पहला उपाय: जैविक और प्राकृतिक उपचार",
        "doc_med": "💊 बैक्टीरिया रोकने की दवा (Antibiotic)",
        "alm_title": "⏰ खेत के काम का आवाज़ अलार्म (Voice Alarm)",
        "alm_sub": "खेत में काम करते समय सिंचाई या दवा छिड़काव याद दिलाने के लिए अपनी भाषा में बोलने वाला अलार्म लगाएं!",
        "alm_task_label": "📋 खेत का काम चुनें:",
        "alm_tasks": [
            "💧 खेत में पानी देने का समय हो गया है, मोटर चालू करें!",
            "🌿 फसल पर नीम का तेल और जैविक खाद छिड़कने का समय हो गया है!",
            "💊 पत्ती रोग की दवा छिड़कने का समय हो गया है!",
            "🌱 खेत में नमी और खरपतवार जांचने का समय हो गया है!"
        ],
        "alm_custom": "✍️ या अपना खुद का संदेश लिखें:",
        "alm_sec": "⏱️ कितने सेकंड बाद अलार्म बजाना है?",
        "alm_btn": "🔔 आवाज़ अलार्म शुरू करें",
        "alm_wait": "⏳ अलार्म टाइमर चल रहा है... काम करते समय स्क्रीन खुली रखें।",
        "alm_ring": "🚨 खेत के काम का अलार्म बज रहा है! 🚨",
        "sch_title": "🏛️ किसानों के लिए सरकारी सब्सिडी, फसल बीमा और आर्थिक योजनाएं",
        "sch_sub": "ड्रिप सिंचाई सब्सिडी, फसल बीमा और ₹6,000 सालाना सहायता पाने के लिए इन योजनाओं का लाभ उठाएं।"
    }
}

lang_choice = st.radio(
    "🌐 ಭಾಷೆ ಆರಿಸಿ / भाषा चुनें / Select Language:",
    options=["kn", "hi", "en"],
    format_func=lambda x: {"kn": "🇮🇳 ಕನ್ನಡ (Kannada)", "hi": "🇮🇳 हिंदी (Hindi)", "en": "🇬🇧 English"}[x],
    horizontal=True,
    key="lang_selector"
)
t = UI[lang_choice]

# ==============================================================================
# 1. LOGIN & REGISTRATION PORTAL
# ==============================================================================
if st.session_state.role is None:
    st.markdown(f"<h1 style='text-align: center;'>{t['banner_title']}</h1>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align: center; font-size: 16px; font-weight: 700;'>{t['banner_sub']}</p>", unsafe_allow_html=True)
    st.divider()

    col_left, col_center, col_right = st.columns([1, 2.4, 1])
    with col_center:
        tab_farmer, tab_admin = st.tabs([t["tab_farmer"], t["tab_admin"]])

        with tab_farmer:
            st.subheader(t["farmer_welcome"])
            action = st.radio(t["auth_choice"], [t["existing_opt"], t["new_opt"]], horizontal=True)

            if action == t["existing_opt"]:
                login_mobile = st.text_input(t["mob_label"], max_chars=10, key="login_mob")
                if st.button(t["enter_btn"], width="stretch"):
                    farmer_data = get_farmer(login_mobile.strip())
                    if farmer_data:
                        st.session_state.role = "farmer"
                        st.session_state.farmer = farmer_data
                        st.rerun()
                    else:
                        show_banner(t["err_not_reg"], bg="#FFEBEE", border="#E53935", text_color="#B71C1C")
            else:
                reg_name = st.text_input(t["name_label"])
                reg_village = st.text_input(t["village_label"])
                reg_mobile = st.text_input(t["mob_label"], max_chars=10)
                if st.button(t["reg_btn"], width="stretch"):
                    if reg_name.strip() and reg_village.strip() and len(reg_mobile.strip()) == 10 and reg_mobile.strip().isdigit():
                        created = register_farmer(reg_name.strip(), reg_mobile.strip(), reg_village.strip())
                        if created:
                            st.session_state.role = "farmer"
                            st.session_state.farmer = {"mobile": reg_mobile.strip(), "name": reg_name.strip(), "village": reg_village.strip()}
                            st.rerun()
                        else:
                            show_banner(t["err_already_reg"], bg="#FFF8E1", border="#F9A825", text_color="#5D4037")
                    else:
                        show_banner(t["err_invalid"], bg="#FFEBEE", border="#E53935", text_color="#B71C1C")

        with tab_admin:
            st.subheader(t["admin_title"])
            st.write(t["admin_sub"])
            u_input = st.text_input(t["admin_user"])
            p_input = st.text_input(t["admin_pass"], type="password")
            if st.button(t["admin_btn"], width="stretch"):
                if u_input == ADMIN_USER and p_input == ADMIN_PASS:
                    st.session_state.role = "admin"
                    st.rerun()
                else:
                    show_banner(t["admin_err"], bg="#FFEBEE", border="#E53935", text_color="#B71C1C")
    st.stop()

# ==============================================================================
# 2. ADMIN ANALYTICS DASHBOARD
# ==============================================================================
if st.session_state.role == "admin":
    top_col1, top_col2 = st.columns([5, 1.2])
    with top_col1:
        st.title("🛡️ Admin Monitoring & Farmer Usage Dashboard")
        st.write("Track registered farmers, soil checks, and crop recommendation trends in real time.")
    with top_col2:
        if st.button("🚪 Logout", width="stretch"):
            st.session_state.role = None
            st.rerun()

    st.divider()
    logs_df = get_all_logs_df()
    farmers_df = get_all_farmers_df()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("👥 Registered Farmers", len(farmers_df))
    k2.metric("📊 Total Crop Checks", len(logs_df))
    top_crop_name = logs_df["recommended_crop"].mode()[0].upper() if not logs_df.empty else "N/A"
    k3.metric("🌾 Top Checked Crop", top_crop_name)
    avg_eco = f"{logs_df['eco_score'].mean():.1f} / 100" if not logs_df.empty else "N/A"
    k4.metric("🌿 Avg Eco-Score", avg_eco)

    st.divider()
    if logs_df.empty:
        show_banner("No farmer crop checks recorded yet.", bg="#FFF8E1", border="#F9A825", text_color="#5D4037")
    else:
        chart_col, filter_col = st.columns([2, 1])
        with chart_col:
            st.subheader("📊 Crops Checked by Farmers")
            st.bar_chart(logs_df["recommended_crop"].value_counts())
        with filter_col:
            st.subheader("🔍 Filter Records")
            search_farmer = st.text_input("Search Farmer Name, Village, or Mobile")
            crop_filter = st.selectbox("Filter by Crop", ["All"] + sorted(logs_df["recommended_crop"].unique().tolist()))

        filtered_df = logs_df.copy()
        if search_farmer:
            mask = (
                filtered_df["farmer_name"].str.contains(search_farmer, case=False, na=False) |
                filtered_df["village"].str.contains(search_farmer, case=False, na=False) |
                filtered_df["mobile"].str.contains(search_farmer, case=False, na=False)
            )
            filtered_df = filtered_df[mask]
        if crop_filter != "All":
            filtered_df = filtered_df[filtered_df["recommended_crop"] == crop_filter]

        st.subheader(f"📋 Farmer Activity Log ({len(filtered_df)} entries)")
        st.dataframe(filtered_df, width="stretch", hide_index=True)

        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Download Farmer Report (CSV)", data=csv_data, file_name="farmer_crop_report.csv", mime="text/csv")

    with st.expander("👥 View All Registered Farmers"):
        st.dataframe(farmers_df, width="stretch", hide_index=True)
    st.stop()

# ==============================================================================
# 3. LOGGED-IN FARMER WORKSPACE (4 COMPLETE TABS)
# ==============================================================================
farmer_info = st.session_state.farmer

bar1, bar2 = st.columns([5, 1.4])
with bar1:
    st.markdown(f"<p style='font-size: 9pt !important; margin: 2px 0; color: #2E5A2E;'><b>{t['logged_in_bar']}</b> {farmer_info['name']} &nbsp;|&nbsp; <b>{t['village_bar']}</b> {farmer_info['village']} &nbsp;|&nbsp; <b>{t['mob_bar']}</b> {farmer_info['mobile']}</p>", unsafe_allow_html=True)
with bar2:
    if st.button(t["logout_btn"], width="stretch"):
        st.session_state.role = None
        st.session_state.farmer = None
        st.rerun()

st.title(t["banner_title"])

tab1, tab2, tab3, tab4 = st.tabs([t["nav_crop"], t["nav_doctor"], t["nav_alarm"], t["nav_schemes"]])

# ------------------------------------------------------------------------------
# TAB 1: CROP, MARKET PRICE, ACREAGE BUDGET & CARE CALENDAR
# ------------------------------------------------------------------------------
with tab1:
    input_mode = st.radio(
        t["mode_label"],
        options=["easy", "lab"],
        format_func=lambda x: t["mode_easy"] if x == "easy" else t["mode_lab"],
    )

    if input_mode == "easy":
        c1, c2, c3 = st.columns([1.2, 1.2, 0.8])
        with c1:
            soil_key = st.selectbox(
                t["soil_type"],
                options=list(t["soil_options"].keys()),
                format_func=lambda k: t["soil_options"][k],
            )
        with c2:
            season_key = st.selectbox(
                t["season_type"],
                options=list(t["season_options"].keys()),
                format_func=lambda k: t["season_options"][k],
            )
        with c3:
            farm_acres = st.number_input(
                t["acre_lbl"], min_value=0.5, max_value=100.0, value=2.0, step=0.5
            )

        N = SOIL_PRESETS[soil_key]["N"]
        P = SOIL_PRESETS[soil_key]["P"]
        K = SOIL_PRESETS[soil_key]["K"]
        ph = SOIL_PRESETS[soil_key]["ph"]
        temp = SEASON_PRESETS[season_key]["temp"]
        humidity = SEASON_PRESETS[season_key]["humidity"]
        rainfall = SEASON_PRESETS[season_key]["rainfall"]
        soil_summary = f"Soil: {soil_key.capitalize()}, Weather: {season_key.capitalize()}, {farm_acres} Ac"
    else:
        city_pick = st.selectbox(t["city_pick"], options=list(VILLAGE_WEATHER.keys()))
        w_def = VILLAGE_WEATHER[city_pick]

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            N = st.number_input(t["n_label"], 0.0, 150.0, 50.0)
            P = st.number_input(t["p_label"], 0.0, 150.0, 45.0)
        with col2:
            K = st.number_input(t["k_label"], 0.0, 210.0, 40.0)
            ph = st.number_input(t["ph_label"], 0.0, 14.0, 6.5, step=0.1)
        with col3:
            temp = st.number_input(t["temp_label"], 0.0, 55.0, w_def["temp"])
            humidity = st.number_input(t["hum_label"], 0.0, 100.0, w_def["hum"])
        with col4:
            rainfall = st.number_input(t["rain_label"], 0.0, 400.0, w_def["rain"])
            farm_acres = st.number_input(
                t["acre_lbl"], min_value=0.5, max_value=100.0, value=2.0, step=0.5
            )
        soil_summary = f"{city_pick} | N:{N}, P:{P}, K:{K}, pH:{ph}, Rain:{rainfall}mm, {farm_acres} Ac"

    if st.button(t["btn_predict"], width="stretch"):
        features = pd.DataFrame(
            [[N, P, K, temp, humidity, ph, rainfall]],
            columns=["N", "P", "K", "temperature", "humidity", "ph", "rainfall"],
        )
        probs = model.predict_proba(features)[0]
        top5_idx = np.argsort(probs)[::-1][:5]
        candidates = [
            (model.classes_[i], probs[i] * 100)
            for i in top5_idx
            if probs[i] * 100 >= 5.0
        ]
        if len(candidates) < 3:
            candidates = [(model.classes_[i], probs[i] * 100) for i in top5_idx[:3]]

        profit_ranked = evaluate_profit_ranking(candidates, translate_crop, lang=lang_choice)
        winner = profit_ranked[0]
        best_crop_raw = winner["crop_raw"]
        best_crop_local = winner["crop_local"]
        eco_data = get_eco_recommendations(best_crop_raw, N, P, K, rainfall, lang=lang_choice)
        budget = calculate_farm_budget(best_crop_raw, farm_acres, winner["est_income_acre"])

        # English-only data so the PDF slip stays clean regardless of UI language
        profit_ranked_en = evaluate_profit_ranking(candidates, translate_crop, lang="en")
        winner_en = profit_ranked_en[0]
        eco_en = get_eco_recommendations(best_crop_raw, N, P, K, rainfall, lang="en")

        log_crop_check(
            farmer_name=farmer_info["name"],
            mobile=farmer_info["mobile"],
            village=farmer_info["village"],
            language={"en": "English", "kn": "Kannada", "hi": "Hindi"}[lang_choice],
            input_mode="Easy Mode" if input_mode == "easy" else "Lab Card Mode",
            soil_summary=soil_summary,
            recommended_crop=f"{best_crop_raw.capitalize()} (₹{winner['mandi_price']}/Q)",
            confidence=float(winner["soil_match"]),
            eco_score=eco_data["sustainability_score"],
        )

        st.divider()
        show_banner(
            f"{t['result_header']} <u>{best_crop_local}</u>",
            bg="#E8F5E9",
            border="#2E7D32",
            text_color="#144D18",
        )

        m1, m2, m3 = st.columns(3)
        m1.metric(t["conf"], f"{winner['soil_match']}%")
        m2.metric(t["eco_score"], f"{eco_data['sustainability_score']} / 100")
        m3.metric(t["water"], eco_data["water_tag"])

        # Market Price & Fair Selling Price Guarantee
        st.subheader(t["price_title"])
        p1, p2, p3 = st.columns(3)
        p1.metric(t["mandi_lbl"], f"₹{winner['mandi_price']:,} / Q")
        p2.metric(t["msp_lbl"], f"₹{winner['msp_price']:,} / Q")
        p3.metric(t["inc_lbl"], f"₹{winner['est_income_acre']:,}")
        show_banner(
            f"📢 {winner['sell_tip']}",
            bg="#FFF8E1",
            border="#F9A825",
            text_color="#5D4037",
        )

        # Acreage Seed, Organic Compost & Net Profit Calculator
        b_titles = {
            "en": (
                f"🧮 Your {farm_acres} Acre Farm Budget, Seed & Net Profit Plan",
                "🌱 Total Seeds Needed",
                "🪱 Organic Compost Bags",
                "💸 Est. Farming Cost",
                "🤑 Net Profit (In Hand)",
            ),
            "kn": (
                f"🧮 ನಿಮ್ಮ {farm_acres} ಎಕರೆ ಹೊಲದ ಬೀಜ, ಗೊಬ್ಬರ ಮತ್ತು ನಿವ್ವಳ ಲಾಭದ ಲೆಕ್ಕ",
                "🌱 ಬೇಕಾಗುವ ಒಟ್ಟು ಬೀಜ",
                "🪱 ಸಾವಯವ ಗೊಬ್ಬರ ಚೀಲ",
                "💸 ಅಂದಾಜು ಕೃಷಿ ಖರ್ಚು",
                "🤑 ನಿವ್ವಳ ಲಾಭ (ಕೈಗೆ ಸಿಗುವ ಹಣ)",
            ),
            "hi": (
                f"🧮 आपकी {farm_acres} एकड़ खेती के बीज, खाद और शुद्ध मुनाफे का हिसाब",
                "🌱 कुल बीज की जरूरत",
                "🪱 जैविक खाद के बोरे",
                "💸 अनुमानित खेती खर्च",
                "🤑 शुद्ध मुनाफा (हाथ में बचत)",
            ),
        }[lang_choice]

        st.subheader(b_titles[0])
        b1, b2, b3, b4 = st.columns(4)
        b1.metric(b_titles[1], f"{budget['seed_kg']} kg")
        b2.metric(b_titles[2], f"{budget['compost_bags']} bags")
        b3.metric(b_titles[3], f"₹{budget['total_cost']:,}")
        b4.metric(b_titles[4], f"₹{budget['net_profit']:,}")

        # Crop Profit Comparison Table
        st.markdown(f"**{t['alt_crops']}**")
        comp_df = pd.DataFrame([
            {
                t["tbl_cols"][0]: item["crop_local"],
                t["tbl_cols"][1]: f"{item['soil_match']}%",
                t["tbl_cols"][2]: f"₹{item['mandi_price']:,}",
                t["tbl_cols"][3]: f"₹{item['msp_price']:,}",
                t["tbl_cols"][4]: f"₹{item['est_income_acre']:,}",
            }
            for item in profit_ranked
        ])
        st.dataframe(comp_df, width="stretch", hide_index=True)

        # Voice Readout
        speech_text = (
            f"{t['result_header']} {best_crop_local}. {winner['sell_tip']}. "
            f"{eco_data['water_tag']}. {eco_data['irrigation_tip']} "
            f"{' '.join(eco_data['organic_fertilizers'])}"
        )
        play_voice(speech_text, lang_choice, t["listen_btn"])

        # Organic Manure & Water-Saving Strategy
        st.subheader(t["plan_header"])
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"#### {t['org_title']}")
            for item in eco_data["organic_fertilizers"]:
                st.write(f"- {item}")
        with c2:
            st.markdown(f"#### {t['wat_title']}")
            st.write(f"- {eco_data['irrigation_tip']}")
            st.write(f"- {eco_data['rotation']}")

        # Step-by-Step Crop Care Calendar
        cal_title = {
            "en": f"📅 Step-by-Step Crop Care Calendar ({budget['duration']})",
            "kn": f"📅 ಹಂತ-ಹಂತದ ಬೆಳೆ ಆರೈಕೆ ವೇಳಾಪಟ್ಟಿ ({budget['duration']})",
            "hi": f"📅 फसल देखभाल कैलेंडर ({budget['duration']})",
        }[lang_choice]
        st.subheader(cal_title)
        stages_df = pd.DataFrame(
            get_growth_stages(best_crop_local, budget["duration"], lang=lang_choice)
        )
        st.dataframe(stages_df, width="stretch", hide_index=True)

        # Downloadable Farmer Advisory Slip (Language-Independent PDF)
        slip_data = {
            "farmer_name": farmer_info["name"],
            "village": farmer_info["village"],
            "mobile": farmer_info["mobile"],
            "land_size": f"{farm_acres} Acres",
            "crop_en": winner_en["crop_local"].title(),
            "soil_match": winner["soil_match"],
            "eco_score": eco_data["sustainability_score"],
            "duration": budget["duration"],
            "mandi_price": f"Rs. {winner['mandi_price']:,} / Quintal",
            "msp_price": f"Rs. {winner['msp_price']:,} / Quintal",
            "sell_tip_en": winner_en["sell_tip"],
            "seed_kg": f"{budget['seed_kg']} kg",
            "compost_bags": f"{budget['compost_bags']} bags",
            "total_cost": f"Rs. {budget['total_cost']:,}",
            "net_profit": f"Rs. {budget['net_profit']:,}",
            "organic_en": eco_en["organic_fertilizers"],
            "irrigation_en": eco_en["irrigation_tip"],
            "rotation_en": eco_en["rotation"],
        }
        pdf_bytes = build_farmer_slip_pdf(slip_data)
        safe_name = "".join(
            ch if ch.isalnum() or ch in ("_", "-") else "_"
            for ch in farmer_info["name"].strip()
        ) or "farmer"
        st.download_button(
            label=t["dl_label"],
            data=pdf_bytes,
            file_name=f"{safe_name}_crop_advisory.pdf",
            mime="application/pdf",
            width="stretch",
        )

# ------------------------------------------------------------------------------
# TAB 2: LEAF BACTERIA & INFECTION IDENTIFIER
# ------------------------------------------------------------------------------
with tab2:
    st.subheader(t["doc_title"])
    st.write(t["doc_sub"])

    cam_col, up_col = st.columns(2)
    with cam_col:
        cam_photo = st.camera_input(t["doc_cam"])
    with up_col:
        uploaded_photo = st.file_uploader(t["doc_up"], type=["jpg", "jpeg", "png"])

    leaf_file = cam_photo if cam_photo is not None else uploaded_photo

    if leaf_file is not None:
        pil_img = Image.open(leaf_file)
        st.image(pil_img, width=280)

        if st.button(t["doc_btn"], width="stretch"):
            diag = analyze_leaf_image(pil_img, lang=lang_choice)
            st.divider()
            if diag["key"] == "healthy":
                show_banner(f"{t['doc_res']} {diag['name']} ({diag['confidence']}%)", bg="#E8F5E9", border="#2E7D32", text_color="#144D18")
            else:
                show_banner(f"{t['doc_res']} {diag['name']} ({diag['confidence']}%)", bg="#FFEBEE", border="#E53935", text_color="#B71C1C")

            st.write(f"**{t['doc_cause']}** {diag['cause']}")

            d1, d2 = st.columns(2)
            with d1:
                show_banner(f"{t['doc_org']}<br><span style='font-size:16px;font-weight:600;'>{diag['organic']}</span>", bg="#E8F5E9", border="#43A047", text_color="#1B5E20")
            with d2:
                show_banner(f"{t['doc_med']}<br><span style='font-size:16px;font-weight:600;'>{diag['medicine']}</span>", bg="#FFF8E1", border="#F9A825", text_color="#5D4037")

            voice_doc = f"{t['doc_res']} {diag['name']}. {diag['organic']}. {diag['medicine']}"
            play_voice(voice_doc, lang_choice, t["listen_btn"])

# ------------------------------------------------------------------------------
# TAB 3: FARM VOICE ALARM & TASK REMINDERS
# ------------------------------------------------------------------------------
with tab3:
    st.subheader(t["alm_title"])
    st.write(t["alm_sub"])

    selected_task = st.selectbox(t["alm_task_label"], options=t["alm_tasks"])
    custom_task = st.text_input(t["alm_custom"], placeholder="e.g., Turn off borewell pump / ಪಂಪ್ ಆಫ್ ಮಾಡಿ")
    final_alarm_msg = custom_task.strip() if custom_task.strip() else selected_task

    delay_sec = st.slider(t["alm_sec"], min_value=5, max_value=300, value=10, step=5)

    if st.button(t["alm_btn"], width="stretch"):
        progress_bar = st.progress(0)
        status_placeholder = st.empty()
        for sec in range(delay_sec):
            remaining = delay_sec - sec
            status_placeholder.info(f"{t['alm_wait']} (**{remaining}s**)")
            progress_bar.progress((sec + 1) / delay_sec)
            time.sleep(1)

        status_placeholder.empty()
        progress_bar.empty()
        st.balloons()
        show_banner(f"{t['alm_ring']} — {final_alarm_msg}", bg="#FFEBEE", border="#E53935", text_color="#B71C1C")
        play_voice(final_alarm_msg, lang_choice, t["listen_btn"])

# ------------------------------------------------------------------------------
# TAB 4: GOVERNMENT SCHEMES, SUBSIDIES & CROP INSURANCE
# ------------------------------------------------------------------------------
with tab4:
    st.subheader(t["sch_title"])
    st.write(t["sch_sub"])

    base_rows = GOVT_SCHEMES.get(lang_choice, [])
    base_df = pd.DataFrame(base_rows)

    if not base_df.empty:
        cols = list(base_df.columns)
        c0 = cols[0]
        c1 = cols[1] if len(cols) > 1 else "Benefit"
        c2 = cols[2] if len(cols) > 2 else "Where to Apply"

        extra_rows = [
            {
                c0: s["name"],
                c1: s["benefit"],
                c2: s["apply"],
            }
            for s in EXTRA_GOVT_SCHEMES
        ]
        schemes_df = pd.concat([base_df, pd.DataFrame(extra_rows)], ignore_index=True)
    else:
        schemes_df = pd.DataFrame([
            {
                "Scheme Name": s["name"],
                "Benefit": s["benefit"],
                "Where to Apply": s["apply"],
            }
            for s in EXTRA_GOVT_SCHEMES
        ])

    st.dataframe(schemes_df, width="stretch", hide_index=True)
# 🌾 Green Harvest — Complete Farmer Companion (`EcoCropRecommender`)

An inclusive, multi-language (**Kannada • Hindi • English**) AI precision agriculture platform designed for rural Indian farmers without requiring chemical soil lab reports.

## ✨ Key Features
1. **🌱 Soil-Free Crop Recommendation & APMC/MSP Market Ranking:** Random Forest ML model paired with visual soil/weather presets, real-time APMC Mandi vs. Govt. MSP comparisons, acreage seed/compost/net profit budgeting, crop care calendars, and downloadable advisory slips.
2. **📸 Crop Leaf Bacteria & Disease Doctor:** Camera/gallery leaf scanner identifying fungal and bacterial infections with organic bio-treatments and targeted bactericide guidance.
3. **⏰ Field Work Voice Alarm:** Hands-free spoken task reminders in Kannada, Hindi, and English powered by `gTTS`.
4. **🏛️ Govt. Schemes & 24x7 Helpline:** Local-language directory for PMFBY Crop Insurance, Drip Irrigation Subsidy, PKVY, PM-KISAN, and toll-free Kisan Call Center (`1800-180-1551`).
5. **🛡️ Dual-Role Security & Admin Dashboard:** 4-digit PIN-protected farmer accounts and an owner-restricted SQLite analytics portal with CSV export.

## 🚀 How to Run Locally
```bash
pip install -r requirements.txt
python -m streamlit run app.py

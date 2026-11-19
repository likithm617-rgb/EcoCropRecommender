# Acreage Calculator, Crop Growth Timeline, and Government Schemes in Kannada, Hindi & English

CROP_AGRONOMY = {
    "pigeonpeas": {"seed_kg": 6,  "compost_bags": 10, "cost_acre": 14000, "days": "150–165 days"},
    "blackgram":  {"seed_kg": 8,  "compost_bags": 8,  "cost_acre": 11000, "days": "70–80 days"},
    "mungbean":   {"seed_kg": 8,  "compost_bags": 8,  "cost_acre": 10500, "days": "65–75 days"},
    "chickpea":   {"seed_kg": 30, "compost_bags": 10, "cost_acre": 13500, "days": "95–110 days"},
    "lentil":     {"seed_kg": 16, "compost_bags": 8,  "cost_acre": 11500, "days": "100–115 days"},
    "kidneybeans":{"seed_kg": 25, "compost_bags": 12, "cost_acre": 15000, "days": "90–105 days"},
    "mothbeans":  {"seed_kg": 6,  "compost_bags": 6,  "cost_acre": 9000,  "days": "75–85 days"},
    "cotton":     {"seed_kg": 2,  "compost_bags": 15, "cost_acre": 22000, "days": "150–170 days"},
    "rice":       {"seed_kg": 25, "compost_bags": 16, "cost_acre": 24000, "days": "120–135 days"},
    "maize":      {"seed_kg": 8,  "compost_bags": 14, "cost_acre": 16500, "days": "95–110 days"},
    "banana":     {"seed_kg": 1200, "compost_bags": 40, "cost_acre": 65000, "days": "300–330 days"},
    "pomegranate":{"seed_kg": 300,  "compost_bags": 35, "cost_acre": 55000, "days": "180 days (fruiting)"},
    "mango":      {"seed_kg": 40,   "compost_bags": 30, "cost_acre": 35000, "days": "Perennial"},
    "grapes":     {"seed_kg": 900,  "compost_bags": 40, "cost_acre": 75000, "days": "130 days (pruning)"},
    "watermelon": {"seed_kg": 1.5,  "compost_bags": 15, "cost_acre": 20000, "days": "75–85 days"},
    "muskmelon":  {"seed_kg": 1.5,  "compost_bags": 14, "cost_acre": 19000, "days": "70–80 days"},
    "coconut":    {"seed_kg": 70,   "compost_bags": 35, "cost_acre": 30000, "days": "Perennial"},
    "coffee":     {"seed_kg": 1200, "compost_bags": 30, "cost_acre": 42000, "days": "Perennial"},
    "jute":       {"seed_kg": 4,    "compost_bags": 10, "cost_acre": 14000, "days": "110–120 days"},
    "papaya":     {"seed_kg": 0.25, "compost_bags": 25, "cost_acre": 32000, "days": "240–270 days"},
    "orange":     {"seed_kg": 110,  "compost_bags": 25, "cost_acre": 34000, "days": "Perennial"},
    "apple":      {"seed_kg": 150,  "compost_bags": 25, "cost_acre": 40000, "days": "Perennial"},
}

def calculate_farm_budget(crop_raw, acres, gross_income_per_acre):
    key = crop_raw.lower().strip()
    info = CROP_AGRONOMY.get(key, {"seed_kg": 10, "compost_bags": 12, "cost_acre": 15000, "days": "90–110 days"})
    total_seed = round(info["seed_kg"] * acres, 1)
    total_compost = int(round(info["compost_bags"] * acres))
    total_cost = int(info["cost_acre"] * acres)
    total_gross = int(gross_income_per_acre * acres)
    net_profit = total_gross - total_cost
    return {
        "acres": acres,
        "seed_kg": total_seed,
        "compost_bags": total_compost,
        "total_cost": total_cost,
        "total_gross": total_gross,
        "net_profit": net_profit,
        "duration": info["days"]
    }

def get_growth_stages(crop_local, duration, lang="en"):
    if lang == "kn":
        return [
            {"ಹಂತ": "1️⃣ ಬಿತ್ತನೆ (ದಿನ 1–5)", "ಕೆಲಸ": f"{crop_local} ಬೀಜಗಳನ್ನು ಜೈವಿಕ ಗೊಬ್ಬರದೊಂದಿಗೆ ಉಪಚರಿಸಿ ಬಿತ್ತನೆ ಮಾಡಿ ಮತ್ತು ಮೊದಲ ನೀರು ಹಾಯಿಸಿ."},
            {"ಹಂತ": "2️⃣ ಕಳೆ ಮತ್ತು ಗೊಬ್ಬರ (ದಿನ 20–25)", "ಕೆಲಸ": "ಹೊಲದ ಕಳೆ ತೆಗೆದು ಎರೆಹುಳು ಗೊಬ್ಬರ (Vermicompost) ಮತ್ತು ಜೀವಾಮೃತ ಹಾಕಿ."},
            {"ಹಂತ": "3️⃣ ಹೂವು ಮತ್ತು ಕಾಯಿ (ದಿನ 45–60)", "ಕೆಲಸ": "ತೇವಾಂಶ ಕಾಪಾಡಲು ಹನಿ ನೀರಾವರಿ ನೀಡಿ ಮತ್ತು ಮುನ್ನೆಚ್ಚರಿಕೆಯಾಗಿ ಬೇವಿನ ಎಣ್ಣೆ ಸಿಂಪಡಿಸಿ."},
            {"ಹಂತ": f"4️⃣ ಕಟಾವು ಮತ್ತು ಮಾರಾಟ ({duration})", "ಕೆಲಸ": "ಬೆಳೆ ಚೆನ್ನಾಗಿ ಒಣಗಿದ ನಂತರ ಕಟಾವು ಮಾಡಿ APMC ಮಂಡಿ ಬೆಲೆ ಪರಿಶೀಲಿಸಿ ಮಾರಾಟ ಮಾಡಿ."}
        ]
    elif lang == "hi":
        return [
            {"चरण": "1️⃣ बुवाई (दिन 1–5)", "कार्य": f"{crop_local} के बीजों का जैविक उपचार करके बुवाई करें और हल्की सिंचाई दें।"},
            {"चरण": "2️⃣ निराई और खाद (दिन 20–25)", "कार्य": "खरपतवार निकालें और केंचुआ खाद (वर्मीकम्पोस्ट) व जीवामृत डालें।"},
            {"चरण": "3️⃣ फूल और फल अवस्था (दिन 45–60)", "कार्य": "नमी बनाए रखने के लिए सिंचाई करें और बचाव के लिए नीम के तेल का छिड़काव करें।"},
            {"चरण": f"4️⃣ कटाई और बिक्री ({duration})", "कार्य": "फसल पकने पर कटाई करें और मंडी में सही MSP/मंडी भाव देखकर बेचें।"}
        ]
    else:
        return [
            {"Stage": "1️⃣ Sowing (Days 1–5)", "Action": f"Treat {crop_local} seeds with bio-fertilizer, sow at proper spacing, and give light irrigation."},
            {"Stage": "2️⃣ Weeding & Compost (Days 20–25)", "Action": "Remove weeds and apply Vermicompost + Jeevamrutham around roots."},
            {"Stage": "3️⃣ Flowering & Pod/Grain Fill (Days 45–60)", "Action": "Maintain steady soil moisture and spray preventive 3% Neem Oil."},
            {"Stage": f"4️⃣ Harvest & Mandi Sale ({duration})", "Action": "Harvest at full maturity, sun-dry grains, and sell at or above the APMC/MSP benchmark."}
        ]

GOVT_SCHEMES = {
    "en": [
        {"Scheme Name": "🌾 Pradhan Mantri Fasal Bima Yojana (PMFBY)", "Benefit": "Crop loss insurance against drought, unseasonal rain, and pests at just 1.5%–2% premium.", "Where to Apply": "Local Bank / CSC Center / Raitha Samparka Kendra"},
        {"Scheme Name": "💧 PM Krishi Sinchayee Yojana (Drip Subsidy)", "Benefit": "Up to 55%–90% subsidy for installing Drip & Sprinkler irrigation systems.", "Where to Apply": "Horticulture / Agriculture Dept Portal"},
        {"Scheme Name": "🌿 Paramparagat Krishi Vikas Yojana (PKVY)", "Benefit": "₹50,000/hectare financial support for organic inputs, vermicompost pits, and organic certification.", "Where to Apply": "District Agriculture Office"},
        {"Scheme Name": "💰 PM-KISAN Samman Nidhi", "Benefit": "₹6,000/year direct bank transfer in 3 installments to buy seeds and organic manure.", "Where to Apply": "pmkisan.gov.in / Village Accountant"}
    ],
    "kn": [
        {"ಯೋಜನೆಯ ಹೆಸರು": "🌾 ಪ್ರಧಾನ ಮಂತ್ರಿ ಫಸಲ್ ಬಿಮಾ ಯೋಜನೆ (ಬೆಳೆ ವಿಮೆ)", "ಪ್ರಯೋಜನ": "ಬರ, ಅಕಾಲಿಕ ಮಳೆ ಅಥವಾ ರೋಗದಿಂದ ಬೆಳೆ ನಷ್ಟವಾದರೆ ಕೇವಲ 1.5%–2% ಪ್ರೀಮಿಯಂನಲ್ಲಿ ಸಂಪೂರ್ಣ ವಿಮೆ ಪರಿಹಾರ.", "ಎಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಬೇಕು": "ಹತ್ತಿರದ ಬ್ಯಾಂಕ್ / ಗ್ರಾಮ ಒನ್ / ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರ"},
        {"ಯೋಜನೆಯ ಹೆಸರು": "💧 ಹನಿ ನೀರಾವರಿ ಸಬ್ಸಿಡಿ ಯೋಜನೆ (PMKSY)", "ಪ್ರಯೋಜನ": "ಹನಿ ನೀರಾವರಿ (Drip) ಮತ್ತು ತುಂತುರು ನೀರಾವರಿ ಅಳವಡಿಸಲು 55% ರಿಂದ 90% ವರೆಗೆ ಸರ್ಕಾರಿ ಸಬ್ಸಿಡಿ.", "ಎಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಬೇಕು": "ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರ / ತೋಟಗಾರಿಕೆ ಇಲಾಖೆ"},
        {"ಯೋಜನೆಯ ಹೆಸರು": "🌿 ಸಾವಯವ ಕೃಷಿ ಪ್ರೋತ್ಸಾಹ ಯೋಜನೆ (PKVY)", "ಪ್ರಯೋಜನ": "ಎರೆಹುಳು ಗೊಬ್ಬರ ತೊಟ್ಟಿ ಮತ್ತು ಸಾವಯವ ಕೃಷಿಗಾಗಿ ಪ್ರತಿ ಹೆಕ್ಟೇರ್‌ಗೆ ₹50,000 ವರೆಗೆ ಆರ್ಥಿಕ ನೆರವು.", "ಎಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಬೇಕು": "ಜಿಲ್ಲಾ ಕೃಷಿ ಇಲಾಖೆ ಕಚೇರಿ"},
        {"ಯೋಜನೆಯ ಹೆಸರು": "💰 ಪಿಎಂ-ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (PM-KISAN)", "ಪ್ರಯೋಜನ": "ಬೀಜ ಮತ್ತು ಗೊಬ್ಬರ ಖರೀದಿಸಲು ವರ್ಷಕ್ಕೆ ₹6,000 ನೇರವಾಗಿ ರೈತರ ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ ಜಮೆ.", "ಎಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಬೇಕು": "ಗ್ರಾಮ ಲೆಕ್ಕಾಧಿಕಾರಿ / CSC ಕೇಂದ್ರ"}
    ],
    "hi": [
        {"योजना का नाम": "🌾 प्रधानमंत्री फसल बीमा योजना (PMFBY)", "लाभ": "सूखा, बेमौसम बारिश या कीट से फसल खराब होने पर मात्र 1.5%–2% प्रीमियम पर पूरा बीमा मुआवजा।", "कहाँ आवेदन करें": "नजदीकी बैंक / CSC केंद्र / कृषि कार्यालय"},
        {"योजना का नाम": "💧 प्रधानमंत्री कृषि सिंचाई योजना (ड्रिप सब्सिडी)", "लाभ": "टपक (ड्रिप) और फव्वारा सिंचाई लगाने के लिए 55% से 90% तक सरकारी सब्सिडी।", "कहाँ आवेदन करें": "कृषि या उद्यानिकी विभाग पोर्टल"},
        {"योजना का नाम": "🌿 परंपरागत कृषि विकास योजना (PKVY)", "लाभ": "जैविक खेती और केंचुआ खाद इकाई लगाने के लिए ₹50,000 प्रति हेक्टेयर की सहायता।", "कहाँ आवेदन करें": "जिला कृषि कार्यालय"},
        {"योजना का नाम": "💰 पीएम-किसान सम्मान निधि (PM-KISAN)", "लाभ": "खाद और बीज खरीदने के लिए हर साल ₹6,000 सीधे किसान के बैंक खाते में।", "कहाँ आवेदन करें": "pmkisan.gov.in / पटवारी या CSC केंद्र"}
    ]
}

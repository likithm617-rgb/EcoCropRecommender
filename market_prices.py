# Current APMC Market Prices (Rs/Quintal), Official MSP, and Average Yield (Quintals/Acre)
MARKET_DATA = {
    "pigeonpeas": {"mandi": 10000, "msp": 8000, "yield_acre": 6.5, "mandi_name": "Kalaburagi / Bidar APMC"},
    "blackgram":  {"mandi": 8430,  "msp": 7800, "yield_acre": 5.0, "mandi_name": "Kalaburagi / Hubballi APMC"},
    "mungbean":   {"mandi": 7990,  "msp": 8680, "yield_acre": 4.5, "mandi_name": "Hubballi-Dharwad APMC"},
    "chickpea":   {"mandi": 6150,  "msp": 5958, "yield_acre": 7.0, "mandi_name": "Kalaburagi / Gadag APMC"},
    "lentil":     {"mandi": 7200,  "msp": 7390, "yield_acre": 5.5, "mandi_name": "State Procurement / APMC"},
    "kidneybeans":{"mandi": 8800,  "msp": 7500, "yield_acre": 6.0, "mandi_name": "Belagavi / Bengaluru APMC"},
    "mothbeans":  {"mandi": 6400,  "msp": 6000, "yield_acre": 4.5, "mandi_name": "North Karnataka APMC"},
    "cotton":     {"mandi": 7550,  "msp": 7521, "yield_acre": 8.5, "mandi_name": "Raichur / Dharwad APMC"},
    "rice":       {"mandi": 3650,  "msp": 2441, "yield_acre": 22.0, "mandi_name": "Kampli / Gangavathi APMC"},
    "maize":      {"mandi": 2580,  "msp": 2225, "yield_acre": 24.0, "mandi_name": "Davanagere / Haveri APMC"},
    "banana":     {"mandi": 2400,  "msp": 2000, "yield_acre": 120.0, "mandi_name": "Bengaluru / Ballari APMC"},
    "pomegranate":{"mandi": 9500,  "msp": 8000, "yield_acre": 45.0, "mandi_name": "Koppal / Bagalkot APMC"},
    "mango":      {"mandi": 5500,  "msp": 4500, "yield_acre": 35.0, "mandi_name": "Kolar / Ramanagara APMC"},
    "grapes":     {"mandi": 6800,  "msp": 5500, "yield_acre": 65.0, "mandi_name": "Vijayapura / Bagalkot APMC"},
    "watermelon": {"mandi": 1800,  "msp": 1500, "yield_acre": 90.0, "mandi_name": "Kolar / Bengaluru APMC"},
    "muskmelon":  {"mandi": 2200,  "msp": 1800, "yield_acre": 70.0, "mandi_name": "Bengaluru APMC"},
    "coconut":    {"mandi": 3400,  "msp": 3100, "yield_acre": 40.0, "mandi_name": "Tumakuru / Hassan APMC"},
    "coffee":     {"mandi": 18500, "msp": 16000, "yield_acre": 5.0, "mandi_name": "Chikkamagaluru / Kodagu"},
    "jute":       {"mandi": 5400,  "msp": 5335, "yield_acre": 11.0, "mandi_name": "Regional Mandi"},
    "papaya":     {"mandi": 2100,  "msp": 1800, "yield_acre": 110.0, "mandi_name": "Mysuru / Bengaluru APMC"},
    "orange":     {"mandi": 4200,  "msp": 3800, "yield_acre": 40.0, "mandi_name": "Regional Fruit Mandi"},
    "apple":      {"mandi": 7500,  "msp": 6500, "yield_acre": 35.0, "mandi_name": "Regional Fruit Mandi"},
}

def evaluate_profit_ranking(top_soil_crops, translate_fn, lang="en"):
    ranked = []
    for crop_raw, soil_prob in top_soil_crops:
        key = crop_raw.lower().strip()
        info = MARKET_DATA.get(key, {"mandi": 4500, "msp": 4000, "yield_acre": 10.0, "mandi_name": "Local APMC"})
        est_income_acre = int(info["mandi"] * info["yield_acre"])
        fair_min_price = max(info["mandi"], info["msp"])

        if lang == "kn":
            sell_tip = f"ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಕನಿಷ್ಠ ₹{fair_min_price:,}/ಕ್ವಿಂಟಾಲ್ ಗಿಂತ ಕಡಿಮೆ ಬೆಲೆಗೆ ಮಾರಬೇಡಿ! ({info['mandi_name']})"
        elif lang == "hi":
            sell_tip = f"मंडी में ₹{fair_min_price:,}/क्विंटल से कम दाम पर अपनी फसल न बेचें! ({info['mandi_name']})"
        else:
            sell_tip = f"Do not sell below ₹{fair_min_price:,}/Quintal! Best reference yard: {info['mandi_name']}"

        ranked.append({
            "crop_raw": crop_raw,
            "crop_local": translate_fn(crop_raw, lang),
            "soil_match": round(soil_prob, 1),
            "mandi_price": info["mandi"],
            "msp_price": info["msp"],
            "yield_acre": info["yield_acre"],
            "est_income_acre": est_income_acre,
            "fair_min_price": fair_min_price,
            "sell_tip": sell_tip
        })

    # Sort primarily by highest estimated profit per acre among soil-compatible crops
    ranked.sort(key=lambda x: x["est_income_acre"], reverse=True)
    return ranked

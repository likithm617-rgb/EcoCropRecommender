# Soil presets for farmers without a Soil Health Card / lab report
SOIL_PRESETS = {
    "black": {"N": 45.0, "P": 40.0, "K": 65.0, "ph": 7.4},
    "red": {"N": 35.0, "P": 30.0, "K": 35.0, "ph": 6.2},
    "alluvial": {"N": 75.0, "P": 55.0, "K": 55.0, "ph": 6.8},
    "sandy": {"N": 25.0, "P": 25.0, "K": 30.0, "ph": 6.5},
}

SEASON_PRESETS = {
    "heavy": {"temp": 25.0, "humidity": 82.0, "rainfall": 210.0},
    "moderate": {"temp": 27.0, "humidity": 65.0, "rainfall": 115.0},
    "dry": {"temp": 30.0, "humidity": 42.0, "rainfall": 55.0},
}

CROP_TRANSLATIONS = {
    "rice": {"en": "Rice (Paddy)", "kn": "ಭತ್ತ (ಅಕ್ಕಿ)", "hi": "धान (चावल)"},
    "maize": {"en": "Maize (Corn)", "kn": "ಮೆಕ್ಕೆಜೋಳ", "hi": "मक्का"},
    "chickpea": {"en": "Chickpea (Bengal Gram)", "kn": "ಕಡಲೆ", "hi": "चना"},
    "kidneybeans": {"en": "Kidney Beans (Rajma)", "kn": "ರಾಜ್ಮಾ / ಹುರುಳಿ", "hi": "राजमा"},
    "pigeonpeas": {"en": "Pigeon Peas (Tur Dal)", "kn": "ತೊಗರಿ ಬೇಳೆ", "hi": "अरहर / तूर दाल"},
    "mothbeans": {"en": "Moth Beans", "kn": "ಮಡಿಕೆ ಕಾಳು", "hi": "मोठ दाल"},
    "mungbean": {"en": "Mung Bean (Green Gram)", "kn": "ಹೆಸರು ಕಾಳು", "hi": "मूंग दाल"},
    "blackgram": {"en": "Black Gram (Urad)", "kn": "ಉದ್ದಿನ ಬೇಳೆ", "hi": "उड़द दाल"},
    "lentil": {"en": "Lentil (Masoor)", "kn": "ಮಸೂರ್ ಬೇಳೆ", "hi": "मसूर दाल"},
    "pomegranate": {"en": "Pomegranate", "kn": "ದಾಳಿಂಬೆ", "hi": "अनार"},
    "banana": {"en": "Banana", "kn": "ಬಾಳೆಹಣ್ಣು", "hi": "केला"},
    "mango": {"en": "Mango", "kn": "ಮಾವಿನಹಣ್ಣು", "hi": "आम"},
    "grapes": {"en": "Grapes", "kn": "ದ್ರಾಕ್ಷಿ", "hi": "अंगूर"},
    "watermelon": {"en": "Watermelon", "kn": "ಕಲ್ಲಂಗಡಿ", "hi": "तरबूज"},
    "muskmelon": {"en": "Muskmelon", "kn": "ಕರಬೂಜ", "hi": "खरबूजा"},
    "apple": {"en": "Apple", "kn": "ಸೇಬು", "hi": "सेब"},
    "orange": {"en": "Orange", "kn": "ಕಿತ್ತಳೆ", "hi": "संतरा"},
    "papaya": {"en": "Papaya", "kn": "ಪಪ್ಪಾಯಿ", "hi": "पपीता"},
    "coconut": {"en": "Coconut", "kn": "ತೆಂಗಿನಕಾಯಿ", "hi": "नारियल"},
    "cotton": {"en": "Cotton", "kn": "ಹತ್ತಿ", "hi": "कपास"},
    "jute": {"en": "Jute", "kn": "ಸೆಣಬು", "hi": "जूट"},
    "coffee": {"en": "Coffee", "kn": "ಕಾಫಿ", "hi": "कॉफ़ी"},
}

def translate_crop(crop_key, lang):
    c = crop_key.lower().strip()
    if c in CROP_TRANSLATIONS:
        return CROP_TRANSLATIONS[c].get(lang, crop_key.capitalize())
    return crop_key.capitalize()

def get_eco_recommendations(crop, n, p, k, rainfall, lang="en"):
    crop = crop.lower().strip()
    high_water_crops = ['rice', 'jute', 'sugarcane', 'banana', 'coconut']
    low_water_crops = ['chickpea', 'kidneybeans', 'mothbeans', 'mungbean', 'blackgram', 'lentil', 'watermelon', 'muskmelon']
    legumes = ['chickpea', 'kidneybeans', 'pigeonpeas', 'mothbeans', 'mungbean', 'blackgram', 'lentil']

    organic_fertilizers = []
    if lang == "kn":
        if n < 50:
            organic_fertilizers.append("ಸಾರಜನಕ (N) ಕೊರತೆ: ಎರೆಹುಳು ಗೊಬ್ಬರ (Vermicompost), ಬೇವಿನ ಹಿಂಡಿ ಅಥವಾ ಹಸಿರೆಲೆ ಗೊಬ್ಬರ ಬಳಸಿ.")
        if p < 40:
            organic_fertilizers.append("ರಂಜಕ (P) ಕೊರತೆ: ಮೂಳೆ ಪುಡಿ (Bone Meal) ಅಥವಾ ರಾಕ್ ಫಾಸ್ಫೇಟ್ ಜೈವಿಕ ಗೊಬ್ಬರ ಬಳಸಿ.")
        if k < 40:
            organic_fertilizers.append("ಪೊಟ್ಯಾಶ್ (K) ಕೊರತೆ: ಕಟ್ಟಿಗೆ ಬೂದಿ ಅಥವಾ ಬಾಳೆ ಸಿಪ್ಪೆಯ ಕಾಂಪೋಸ್ಟ್ ಗೊಬ್ಬರ ಹಾಕಿ.")
        if not organic_fertilizers:
            organic_fertilizers.append("ಮಣ್ಣಿನ ಪೋಷಕಾಂಶ ಸಮತೋಲನದಲ್ಲಿದೆ! ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಮತ್ತು ಜೀವಾಮೃತ ಬಳಸಿ ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಕಾಪಾಡಿ.")

        if crop in high_water_crops:
            water_tag = "ಹೆಚ್ಚು ನೀರು ಬೇಕಾಗುವ ಬೆಳೆ"
            irrigation_tip = "ನೀರು ಉಳಿಸಲು ಹನಿ ನೀರಾವರಿ (Drip Irrigation) ಅಥವಾ ಪರ್ಯಾಯ ಒಣಗಿಸುವ ವಿಧಾನ ಬಳಸಿ."
        elif crop in low_water_crops:
            water_tag = "ಕಡಿಮೆ ನೀರು / ಬರ ಸಹಿಷ್ಣು ಬೆಳೆ"
            irrigation_tip = "ಮಳೆಯಾಶ್ರಿತ ಕೃಷಿಗೆ ಉತ್ತಮ. ತೇವಾಂಶ ಉಳಿಸಲು ಒಣ ಹುಲ್ಲು ಅಥವಾ ಎಲೆಗಳ ಹೊದಿಕೆ (Mulching) ಹಾಕಿ."
        else:
            water_tag = "ಮಧ್ಯಮ ನೀರಿನ ಅವಶ್ಯಕತೆ"
            irrigation_tip = "ಆವಿಯಾಗುವುದನ್ನು ತಡೆಯಲು ಮುಂಜಾನೆ ತುಂತುರು ಅಥವಾ ಹನಿ ನೀರಾವರಿ ಬಳಸಿ."

        if crop in legumes:
            rotation = "ಇದು ಮಣ್ಣಿಗೆ ಸಾರಜನಕ ಸೇರಿಸುವ ದ್ವಿದಳ ಧಾನ್ಯ! ಮುಂದಿನ ಹಂಗಾಮಿನಲ್ಲಿ ಜೋಳ, ಭತ್ತ ಅಥವಾ ರಾಗಿ ಬೆಳೆಯಿರಿ."
        else:
            rotation = "ಈ ಬೆಳೆಯ ನಂತರ ಹೆಸರು, ಕಡಲೆ ಅಥವಾ ತೊಗರಿ ಬೆಳೆಯುವುದರಿಂದ ರಸಗೊಬ್ಬರವಿಲ್ಲದೆ ಮಣ್ಣು ಫಲವತ್ತಾಗುತ್ತದೆ."

    elif lang == "hi":
        if n < 50:
            organic_fertilizers.append("नाइट्रोजन (N) की कमी: केंचुआ खाद (वर्मीकम्पोस्ट), नीम की खली या हरी खाद डालें।")
        if p < 40:
            organic_fertilizers.append("फास्फोरस (P) की कमी: रॉक फॉस्फेट या पीएसबी (PSB) जैविक खाद का उपयोग करें।")
        if k < 40:
            organic_fertilizers.append("पोटाश (K) की कमी: लकड़ी की राख या केले के छिलके की जैविक खाद डालें।")
        if not organic_fertilizers:
            organic_fertilizers.append("मिट्टी के पोषक तत्व संतुलित हैं! गोबर की खाद और जीवामृत का उपयोग जारी रखें।")

        if crop in high_water_crops:
            water_tag = "अधिक पानी वाली फसल"
            irrigation_tip = "35% तक पानी बचाने के लिए टपक सिंचाई (ड्रिप इरिगेशन) अपनाएं।"
        elif crop in low_water_crops:
            water_tag = "कम पानी / सूखा सहनशील फसल"
            irrigation_tip = "नमी बनाए रखने के लिए खेत में सूखी पत्तियों या पुआल की मल्चिंग करें।"
        else:
            water_tag = "मध्यम पानी की आवश्यकता"
            irrigation_tip = "वाष्पीकरण कम करने के लिए सुबह के समय फव्वारा या टपक सिंचाई करें।"

        if crop in legumes:
            rotation = "यह दलहनी फसल मिट्टी में प्राकृतिक नाइट्रोजन बढ़ाती है! अगली बार मक्का, धान या बाजरा उगाएं।"
        else:
            rotation = "इस फसल के बाद मूंग, चना या मसूर उगाएं ताकि बिना यूरिया के मिट्टी की शक्ति वापस आए।"

    else:
        if n < 50:
            organic_fertilizers.append("Low Nitrogen: Apply **Vermicompost**, **Neem Cake**, or grow **Green Manure**.")
        if p < 40:
            organic_fertilizers.append("Low Phosphorus: Use **Bone Meal**, **Rock Phosphate**, or **PSB bio-fertilizer**.")
        if k < 40:
            organic_fertilizers.append("Low Potassium: Enrich soil with **Wood Ash** or **Banana Peel Compost**.")
        if not organic_fertilizers:
            organic_fertilizers.append("Soil nutrients are well-balanced! Maintain soil health with **Farmyard Manure (FYM)** and **Jeevamrutham**.")

        if crop in high_water_crops:
            water_tag = "High Water Demand"
            irrigation_tip = "Adopt **Alternate Wetting and Drying (AWD)** or **Drip Irrigation** to cut water waste by up to 35%."
        elif crop in low_water_crops:
            water_tag = "Low Water / Drought-Resilient"
            irrigation_tip = "Ideal for rainfed farming. Use **Organic Mulching** (straw/dry leaves) to retain soil moisture."
        else:
            water_tag = "Moderate Water Demand"
            irrigation_tip = "Use **Sprinkler or Drip Irrigation** early in the morning to minimize evaporation."

        if crop in legumes:
            rotation = "This is a **nitrogen-fixing legume**! Next season, plant **Maize, Rice, or Millets** to utilize the enriched soil naturally."
        else:
            rotation = "Follow this harvest with a **legume crop (Mungbean, Chickpea, or Lentil)** to naturally restore soil nitrogen without synthetic urea."

    score = 70
    if crop in low_water_crops:
        score += 15
    if crop in legumes:
        score += 10
    if 50 <= n <= 100 and 30 <= p <= 80:
        score += 5

    return {
        "sustainability_score": min(score, 100),
        "organic_fertilizers": organic_fertilizers,
        "water_tag": water_tag,
        "irrigation_tip": irrigation_tip,
        "rotation": rotation
    }

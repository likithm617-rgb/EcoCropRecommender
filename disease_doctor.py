import numpy as np
from PIL import Image

DISEASE_DB = {
    "bacterial_blight": {
        "en": {
            "name": "Bacterial Leaf Blight / Bacterial Spot",
            "cause": "Caused by Xanthomonas / Pseudomonas bacteria spreading in warm, humid weather.",
            "organic": "Spray Pseudomonas fluorescens bio-bactericide (10g/liter water) + 3% Neem Oil extract. Remove and burn infected leaves immediately.",
            "medicine": "Agricultural Bactericide / Antibiotic: Streptocycline (Streptomycin Sulphate 90% + Tetracycline 10%) at 0.5g per 10 liters of water, mixed with Copper Oxychloride (25g/10L). Avoid spraying during hot afternoon sun."
        },
        "kn": {
            "name": "ಬ್ಯಾಕ್ಟೀರಿಯಾ ಎಲೆ ಅಂಗಮಾರಿ ರೋಗ (Bacterial Blight)",
            "cause": "ಹೆಚ್ಚು ತೇವಾಂಶ ಮತ್ತು ಬಿಸಿಲಿನ ವಾತಾವರಣದಲ್ಲಿ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೋಂಕಿನಿಂದ ಎಲೆಗಳ ಅಂಚು ಒಣಗುತ್ತದೆ.",
            "organic": "ಸಾವಯವ ಚಿಕಿತ್ಸೆ: 1 ಲೀಟರ್ ನೀರಿಗೆ 10 ಗ್ರಾಂ ಸ್ಯೂಡೋಮೊನಾಸ್ (Pseudomonas fluorescens) ಜೈವಿಕ ಪುಡಿ ಮತ್ತು ಬೇವಿನ ಎಣ್ಣೆ ಬೆರೆಸಿ ಸಿಂಪಡಿಸಿ. ರೋಗಗ್ರಸ್ತ ಎಲೆಗಳನ್ನು ಕಿತ್ತು ನಾಶಪಡಿಸಿ.",
            "medicine": "ನಿರ್ದಿಷ್ಟ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಔಷಧ (Antibiotic): 10 ಲೀಟರ್ ನೀರಿಗೆ 0.5 ಗ್ರಾಂ ಸ್ಟ್ರೆಪ್ಟೋಸೈಕ್ಲಿನ್ (Streptocycline) ಮತ್ತು 25 ಗ್ರಾಂ ತಾಮ್ರದ ಆಕ್ಸಿಕ್ಲೋರೈಡ್ (Copper Oxychloride) ಬೆರೆಸಿ ಬೆಳಿಗ್ಗೆ ಅಥವಾ ಸಂಜೆ ಸಿಂಪಡಿಸಿ."
        },
        "hi": {
            "name": "जीवाणु झुलसा रोग (Bacterial Leaf Blight)",
            "cause": "नमी और गर्म मौसम में बैक्टीरिया के संक्रमण से पत्तियों के किनारे पीले होकर सूखने लगते हैं।",
            "organic": "जैविक उपचार: 1 लीटर पानी में 10 ग्राम स्यूडोमोनास (Pseudomonas fluorescens) जैविक दवा और नीम का तेल मिलाकर छिड़काव करें। संक्रमित पत्तियों को हटा दें।",
            "medicine": "एंटीबायोटिक / जीवाणुनाशक दवा: 10 लीटर पानी में 0.5 ग्राम स्ट्रेप्टोसाइक्लिन (Streptocycline) और 25 ग्राम कॉपर ऑक्सीक्लोराइड मिलाकर सुबह या शाम छिड़काव करें।"
        }
    },
    "fungal_spot": {
        "en": {
            "name": "Fungal Leaf Spot / Early Blight",
            "cause": "Fungal spores causing dark brown circular rings and yellowing around spots.",
            "organic": "Spray Trichoderma viride (5g/liter water) or Sour Buttermilk + Neem decoction every 7 days.",
            "medicine": "Targeted Treatment: Copper Hydroxide or Mancozeb (2g/liter water). If secondary bacterial rot appears, add Kasugamycin 3% SL (2ml/liter)."
        },
        "kn": {
            "name": "ಶಿಲೀಂಧ್ರ ಎಲೆ ಚುಕ್ಕೆ ರೋಗ (Fungal Leaf Spot)",
            "cause": "ಶಿಲೀಂಧ್ರ ಸೋಂಕಿನಿಂದ ಎಲೆಗಳ ಮೇಲೆ ಕಂದು ಬಣ್ಣದ ವೃತ್ತಾಕಾರದ ಚುಕ್ಕೆಗಳು ಕಾಣಿಸಿಕೊಳ್ಳುತ್ತವೆ.",
            "organic": "ಸಾವಯವ ಚಿಕಿತ್ಸೆ: 1 ಲೀಟರ್ ನೀರಿಗೆ 5 ಗ್ರಾಂ ಟ್ರೈಕೋಡರ್ಮಾ (Trichoderma viride) ಅಥವಾ ಹುಳಿ ಮಜ್ಜಿಗೆ ಮತ್ತು ಬೇವಿನ ಕಷಾಯ ಸಿಂಪಡಿಸಿ.",
            "medicine": "ನಿರ್ದಿಷ್ಟ ಔಷಧ: 1 ಲೀಟರ್ ನೀರಿಗೆ 2 ಗ್ರಾಂ ತಾಮ್ರದ ಹೈಡ್ರಾಕ್ಸೈಡ್ (Copper Hydroxide) ಬೆರೆಸಿ ಸಿಂಪಡಿಸಿ. ಕೊಳೆತ ಕಂಡರೆ ಕಸುಗಾಮೈಸಿನ್ (Kasugamycin 2ml/ಲೀಟರ್) ಬಳಸಿ."
        },
        "hi": {
            "name": "फफूंद पत्ती धब्बा रोग (Fungal Leaf Spot)",
            "cause": "फफूंद के कारण पत्तियों पर गहरे भूरे गोल धब्बे बन जाते हैं।",
            "organic": "जैविक उपचार: 1 लीटर पानी में 5 ग्राम ट्राइकोडर्मा (Trichoderma viride) या खट्टी छाछ और नीम का काढ़ा मिलाकर छिड़कें।",
            "medicine": "लक्षित दवा: 1 लीटर पानी में 2 ग्राम कॉपर हाइड्रॉक्साइड मिलाएं। बैक्टीरियल सड़न दिखने पर कासुगामाइसिन (Kasugamycin 2ml/लीटर) का छिड़काव करें।"
        }
    },
    "nutrient_deficiency": {
        "en": {
            "name": "Leaf Yellowing / Nitrogen & Iron Chlorosis",
            "cause": "Not a bacterial infection — caused by soil nitrogen, magnesium, or iron deficiency.",
            "organic": "Apply Vermicompost, Jeevamrutham, and spray 1% Epsom Salt + Seaweed bio-extract on leaves.",
            "medicine": "No antibiotic needed! Avoid chemical antibiotics; enrich soil with organic compost and foliar micronutrient spray."
        },
        "kn": {
            "name": "ಎಲೆ ಹಳದಿ ರೋಗ / ಪೋಷಕಾಂಶದ ಕೊರತೆ",
            "cause": "ಇದು ಬ್ಯಾಕ್ಟೀರಿಯಾ ರೋಗವಲ್ಲ — ಮಣ್ಣಿನಲ್ಲಿ ಸಾರಜನಕ ಅಥವಾ ಕಬ್ಬಿಣಾಂಶ ಕಡಿಮೆಯಾದಾಗ ಎಲೆ ಹಳದಿಯಾಗುತ್ತದೆ.",
            "organic": "ಸಾವಯವ ಚಿಕಿತ್ಸೆ: ಎರೆಹುಳು ಗೊಬ್ಬರ, ಜೀವಾಮೃತ ಹಾಕಿ ಮತ್ತು ಎಲೆಗಳ ಮೇಲೆ ಸಾವಯವ ಪೋಷಕಾಂಶ ದ್ರಾವಣ ಸಿಂಪಡಿಸಿ.",
            "medicine": "ಯಾವುದೇ ಆಂಟಿಬಯೋಟಿಕ್ ಔಷಧ ಬೇಕಿಲ್ಲ! ಅನಾವಶ್ಯಕ ರಾಸಾಯನಿಕ ಸಿಂಪಡಿಸಬೇಡಿ, ಸಾವಯವ ಗೊಬ್ಬರ ಮಾತ್ರ ಬಳಸಿ."
        },
        "hi": {
            "name": "पत्तियों का पीलापन / पोषक तत्वों की कमी",
            "cause": "यह बैक्टीरिया की बीमारी नहीं है — मिट्टी में नाइट्रोजन या आयरन की कमी से पत्तियां पीली पड़ती हैं।",
            "organic": "जैविक उपचार: खेत में केंचुआ खाद और जीवामृत डालें तथा पत्तियों पर जैविक सूक्ष्म पोषक तत्वों का छिड़काव करें।",
            "medicine": "किसी एंटीबायोटिक दवा की जरूरत नहीं है! अनावश्यक दवा न डालें, केवल जैविक खाद का उपयोग करें।"
        }
    },
    "healthy": {
        "en": {
            "name": "Healthy Crop Leaf — No Infection Detected",
            "cause": "Rich chlorophyll green color with no bacterial or fungal lesions.",
            "organic": "Continue preventive weekly Neem Oil spray (3ml/liter) and organic mulching to keep pests away.",
            "medicine": "No antibiotic or chemical spray needed. Your crop is healthy!"
        },
        "kn": {
            "name": "ಆರೋಗ್ಯಕರ ಬೆಳೆ — ಯಾವುದೇ ರೋಗವಿಲ್ಲ",
            "cause": "ಎಲೆಗಳು ಹಸಿರಾಗಿವೆ ಮತ್ತು ಯಾವುದೇ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಅಥವಾ ಶಿಲೀಂಧ್ರ ಸೋಂಕು ಕಂಡುಬಂದಿಲ್ಲ.",
            "organic": "ಮುನ್ನೆಚ್ಚರಿಕೆಯಾಗಿ ವಾರಕ್ಕೊಮ್ಮೆ ಬೇವಿನ ಎಣ್ಣೆ (1 ಲೀಟರ್ ನೀರಿಗೆ 3ml) ಸಿಂಪಡಿಸುತ್ತಿರಿ.",
            "medicine": "ಯಾವುದೇ ಔಷಧ ಸಿಂಪಡಿಸುವ ಅಗತ್ಯವಿಲ್ಲ. ನಿಮ್ಮ ಬೆಳೆ ಸಂಪೂರ್ಣ ಆರೋಗ್ಯವಾಗಿದೆ!"
        },
        "hi": {
            "name": "स्वस्थ फसल — कोई बीमारी नहीं मिली",
            "cause": "पत्तियां हरी और स्वस्थ हैं, कोई बैक्टीरिया या फफूंद संक्रमण नहीं है।",
            "organic": "बचाव के लिए सप्ताह में एक बार नीम के तेल (3ml/लीटर पानी) का छिड़काव जारी रखें।",
            "medicine": "किसी भी दवा या एंटीबायोटिक की जरूरत नहीं है। आपकी फसल बिल्कुल स्वस्थ है!"
        }
    }
}

def analyze_leaf_image(pil_image, lang="en"):
    img = pil_image.convert("RGB").resize((224, 224))
    arr = np.array(img, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Pixel color ratios for lesion, yellowing, and dark necrosis detection
    healthy_green = np.mean((g > r + 12) & (g > b + 12))
    yellow_chlorosis = np.mean((r > 130) & (g > 120) & (b < 90) & (np.abs(r - g) < 45))
    dark_lesions = np.mean((r < 85) & (g < 85) & (b < 85))
    brown_blight = np.mean((r > g + 15) & (g > b) & (r < 180))

    if brown_blight > 0.14 or (dark_lesions > 0.12 and yellow_chlorosis > 0.08):
        key = "bacterial_blight"
        confidence = min(94.5, 78.0 + (brown_blight + dark_lesions) * 45)
    elif dark_lesions > 0.10:
        key = "fungal_spot"
        confidence = min(92.0, 76.0 + dark_lesions * 50)
    elif yellow_chlorosis > 0.18 and healthy_green < 0.45:
        key = "nutrient_deficiency"
        confidence = min(91.0, 75.0 + yellow_chlorosis * 40)
    else:
        key = "healthy"
        confidence = min(96.5, 80.0 + healthy_green * 20)

    info = DISEASE_DB[key][lang]
    return {
        "key": key,
        "confidence": round(confidence, 1),
        "name": info["name"],
        "cause": info["cause"],
        "organic": info["organic"],
        "medicine": info["medicine"]
    }

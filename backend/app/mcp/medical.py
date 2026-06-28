from typing import Dict, Any, List

# Predefined medical guidelines and health articles suited for rural health education.
KNOWLEDGE_BASE = {
    "malaria": {
        "title": "Malaria Prevention and Treatment (मलेरिया से बचाव और उपचार)",
        "english": (
            "Malaria is caused by mosquito bites (Anopheles). Symptoms include high fever, chills, sweating, headache, and vomiting. "
            "Prevention: Use mosquito nets (bednets), apply mosquito repellent, avoid stagnant water around the house, and wear protective clothing. "
            "Treatment: Consult a local healthcare worker immediately. Effective medicine (ACT) is available and must be taken fully as prescribed."
        ),
        "hindi": (
            "मलेरिया मच्छर (एनाफिलीज) के काटने से होता है। इसके लक्षणों में तेज बुखार, ठंड लगना, पसीना आना, सिरदर्द और उल्टी शामिल हैं। "
            "बचाव: मच्छरदानी का उपयोग करें, मच्छर भगाने वाली क्रीम लगाएं, घर के आसपास स्थिर पानी जमा न होने दें और सुरक्षात्मक कपड़े पहनें। "
            "उपचार: तुरंत स्थानीय स्वास्थ्य कार्यकर्ता से संपर्क करें। मलेरिया की प्रभावी दवा (ACT) उपलब्ध है और इसे डॉक्टर की सलाह के अनुसार पूरा लेना चाहिए।"
        )
    },
    "tuberculosis": {
        "title": "Tuberculosis (TB) Care (टीबी की देखभाल)",
        "english": (
            "TB is a bacterial infection of the lungs. Symptoms include persistent cough for more than 2 weeks, fever (especially in evening), night sweats, weight loss, and blood in sputum. "
            "Prevention: Keep rooms well-ventilated, cover mouth when coughing, and vaccinate infants with BCG. "
            "Treatment: TB is 100% curable. You must take DOTS therapy medications daily for the full 6 months without skipping days, even if you feel better."
        ),
        "hindi": (
            "टीबी फेफड़ों का एक जीवाणु संक्रमण है। लक्षणों में 2 सप्ताह से अधिक समय तक लगातार खांसी, बुखार (विशेषकर शाम को), रात में पसीना आना, वजन कम होना और बलगम में खून आना शामिल हैं। "
            "बचाव: कमरों को हवादार रखें, खांसते समय मुंह ढकें और शिशुओं को बीसीजी का टीका लगवाएं। "
            "उपचार: टीबी पूरी तरह से ठीक हो सकती है। आपको डॉक्टर के निर्देशानुसार बिना एक भी दिन छोड़े 6 महीने तक रोजाना डॉट्स (DOTS) दवाएं लेनी होंगी।"
        )
    },
    "diarrhea": {
        "title": "Diarrhea & Hydration Management (दस्त और ओआरएस घोल)",
        "english": (
            "Diarrhea leads to rapid loss of water and salts, which can be fatal for children. "
            "Treatment: Give Oral Rehydration Salts (ORS) dissolved in clean water. If ORS is not available, mix 6 level teaspoons of sugar and 1/2 level teaspoon of salt in 1 liter of clean water. "
            "Prevention: Drink boiled water, wash hands with soap before eating/preparing food, and cover all food items."
        ),
        "hindi": (
            "दस्त से शरीर में पानी और नमक की तेजी से कमी हो जाती है, जो बच्चों के लिए जानलेवा हो सकती है। "
            "उपचार: साफ पानी में घुला हुआ ओरल रीहाइड्रेशन साल्ट (ORS) दें। यदि ओआरएस उपलब्ध नहीं है, तो 1 लीटर साफ पानी में 6 चम्मच चीनी और आधा चम्मच नमक मिलाएं। "
            "बचाव: उबला हुआ पानी पीएं, भोजन करने/बनाने से पहले साबुन से हाथ धोएं और सभी खाद्य पदार्थों को ढक कर रखें।"
        )
    },
    "diabetes": {
        "title": "Managing Diabetes (मधुमेह का प्रबंधन)",
        "english": (
            "Diabetes is a chronic condition where blood sugar is high. Management includes eating high-fiber foods, reducing sugar and white rice/bread intake, walking daily for 30 minutes, and regular checkups. "
            "Complications: Can affect eyes, kidneys, and feet. Always wear shoes to protect feet from injuries that heal slowly."
        ),
        "hindi": (
            "मधुमेह एक पुरानी स्थिति है जिसमें रक्त शर्करा उच्च हो जाती है। इसके प्रबंधन में उच्च फाइबर वाले खाद्य पदार्थ खाना, चीनी और सफेद चावल/रोटी का सेवन कम करना, रोजाना 30 मिनट टहलना और नियमित जांच शामिल है। "
            "जटिलताएं: यह आंखों, गुर्दे और पैरों को प्रभावित कर सकता है। पैरों को धीरे-धीरे ठीक होने वाली चोटों से बचाने के लिए हमेशा जूते पहनें।"
        )
    },
    "hypertension": {
        "title": "High Blood Pressure / Hypertension (उच्च रक्तचाप)",
        "english": (
            "High blood pressure can lead to heart attacks and stroke. Symptoms are often silent. "
            "Management: Reduce salt intake to less than 1 teaspoon a day, avoid fried/fatty foods, remain active, and take medications regularly as prescribed by a physician."
        ),
        "hindi": (
            "उच्च रक्तचाप से दिल का दौरा और स्ट्रोक हो सकता है। इसके लक्षण अक्सर छिपे होते हैं। "
            "प्रबंधन: नमक का सेवन दिन में 1 चम्मच से कम करें, तले/वसायुक्त भोजन से बचें, सक्रिय रहें और चिकित्सक द्वारा निर्धारित दवाओं का नियमित सेवन करें।"
        )
    }
}

def search_health_topic(query: str) -> Dict[str, Any]:
    """
    Search health topics in the medical knowledge base.
    """
    query = query.lower()
    results = []
    
    for key, topic in KNOWLEDGE_BASE.items():
        if key in query or topic["title"].lower() in query or any(query in val.lower() for val in topic.values()):
            results.append({
                "topic": key,
                "title": topic["title"],
                "english_guideline": topic["english"],
                "hindi_guideline": topic["hindi"]
            })
            
    if not results:
        # Fallback search message
        return {
            "status": "success",
            "message": "No specific local article matched. Here is general advice.",
            "results": [{
                "topic": "general",
                "title": "General Health Education Support",
                "english_guideline": f"For '{query}', always consult a nearby Community Health Centre (CHC) or ASHA worker. Drink safe clean water, consume a balanced diet, and sleep 7-8 hours daily.",
                "hindi_guideline": f"विशेष गाइड '{query}' के लिए, कृपया नजदीकी स्वास्थ्य केंद्र या आशा कार्यकर्ता से संपर्क करें। स्वच्छ पानी पिएं, संतुलित आहार लें और रोजाना 7-8 घंटे सोएं।"
            }]
        }
        
    return {
        "status": "success",
        "results": results
    }

def retrieve_health_guideline(disease: str) -> Dict[str, Any]:
    """
    Retrieve specific WHO or health guideline for a disease.
    """
    disease_key = disease.lower().strip()
    if disease_key in KNOWLEDGE_BASE:
        return {
            "status": "success",
            "disease": disease,
            "data": KNOWLEDGE_BASE[disease_key]
        }
    return {
        "status": "error",
        "message": f"Guideline for '{disease}' not found in local MCP database. Available topics: {', '.join(KNOWLEDGE_BASE.keys())}"
    }

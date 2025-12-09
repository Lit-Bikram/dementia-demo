from flask import Flask, render_template, request, redirect, url_for, flash, session, g
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
import json
from datetime import datetime

# Simple translation dictionary. Keys map to template keys. Add more languages/keys as needed.
TRANSLATIONS = {
    'en': {
        'title': 'Dementia Predictor — Auth',
        'welcome': 'Welcome',
        'your_risk_is': 'Your estimated risk',
        'risk_low': 'Low risk',
        'risk_moderate': 'Moderate risk',
        'risk_high': 'High risk',
        'risk_very_high': 'Very high risk',
        'disclaimer': 'This tool is for informational purposes only. It does not replace professional medical advice. Please consult a healthcare professional for an accurate assessment.',
        'contact_doctor': 'Contact a doctor for evaluation',
        'submit': 'Submit responses',
        'section1': 'SECTION 1 — BASIC RISK FACTORS',
        'section2': 'SECTION 2 — LIFESTYLE & HEALTH RISKS',
        'section3': 'SECTION 3 — COGNITIVE EARLY SIGNS',
        'section4': 'SECTION 4 — BEHAVIOURAL / MOOD CHANGES',
        'section5': 'SECTION 5 — DAILY FUNCTIONAL ABILITY',
        'eye_track': 'eye track',
        'play_games': 'play games to access',
        'yes': 'Yes',
        'no': 'No',
        'language': 'Language'
    },
    'es': {
        'title': 'Predictor de Demencia — Autenticación',
        'welcome': 'Bienvenido',
        'your_risk_is': 'Su riesgo estimado',
        'risk_low': 'Bajo riesgo',
        'risk_moderate': 'Riesgo moderado',
        'risk_high': 'Alto riesgo',
        'risk_very_high': 'Riesgo muy alto',
        'disclaimer': 'Esta herramienta es solo para fines informativos. No sustituye el consejo médico profesional. Consulte a un profesional de la salud para una evaluación precisa.',
        'contact_doctor': 'Contacte a un médico para evaluación',
        'submit': 'Enviar respuestas',
        'section1': 'SECCIÓN 1 — FACTORES BÁSICOS DE RIESGO',
        'section2': 'SECCIÓN 2 — RIESGOS DE ESTILO DE VIDA Y SALUD',
        'section3': 'SECCIÓN 3 — SIGNOS TEMPRANOS COGNITIVOS',
        'section4': 'SECCIÓN 4 — CAMBIOS DE HUMOR / CONDUCTA',
        'section5': 'SECCIÓN 5 — HABILIDAD FUNCIONAL DIARIA',
        'eye_track': 'seguimiento ocular',
        'play_games': 'jugar para acceder',
        'yes': 'Sí',
        'no': 'No',
        'language': 'Idioma'
    }
}

# Add basic translations for several Indian languages (minimal keys)
INDIAN_LANGS = {
    'hi': {
        'title': 'डिमेंशिया भविष्यवक्ता — प्रमाणन',
        'welcome': 'स्वागत है',
        'submit': 'जवाब भेजें',
        'section1': 'अनुभाग 1 — बुनियादी जोखिम कारक',
        'section2': 'अनुभाग 2 — जीवनशैली और स्वास्थ्य जोखिम',
        'section3': 'अनुभाग 3 — संज्ञानात्मक प्रारंभिक संकेत',
        'section4': 'अनुभाग 4 — व्यवहार / मूड में परिवर्तन',
        'section5': 'अनुभाग 5 — दैनिक कार्य क्षमता',
        'eye_track': 'आंख ट्रैक',
        'play_games': 'पहुँचने के लिए खेल खेलें',
        'yes': 'हाँ',
        'no': 'नहीं',
        'language': 'भाषा'
    },
    'bn': {
        'title': 'ডিমেনশিয়া পূর্বাভাস — প্রমাণীকরণ',
        'welcome': 'স্বাগতম',
        'submit': 'জবাব জমা করুন',
        'section1': 'অধ্যায় 1 — মৌলিক ঝুঁকি ফ্যাক্টর',
        'section2': 'অধ্যায় 2 — জীবনধারা ও স্বাস্থ্য ঝুঁকি',
        'section3': 'অধ্যায় 3 — জ্ঞানীয় প্রারম্ভিক লক্ষণ',
        'section4': 'অধ্যায় 4 — আচরণ/মেজাজ পরিবর্তন',
        'section5': 'অध्यায় 5 — দৈনন্দিন কার্যক্ষমতা',
        'eye_track': 'চোখ ট্র্যাক',
        'play_games': 'অ্যাক্সেস পেতে গেম খেলুন',
        'yes': 'হ্যাঁ',
        'no': 'না',
        'language': 'ভাষা'
    },
    'ta': {
        'title': 'மெமரி கணிப்பு — அங்கீகாரம்',
        'welcome': 'வரவேற்கிறோம்',
        'submit': 'பதில் சமர்ப்பி',
        'section1': 'பிரிவு 1 — அடிப்படை ஆபத்து காரணிகள்',
        'section2': 'பிரிவு 2 — வாழ்க்கைச் சூழல் மற்றும் உடல்நல ஆபத்துகள்',
        'section3': 'பிரிவு 3 — அறிவுத் தொடக்க அறிகுறிகள்',
        'section4': 'பிரிவு 4 — நடத்தை/மனநிலை மாற்றங்கள்',
        'section5': 'பிரிவு 5 — தினசரி செயல்திறன்',
        'eye_track': 'கண் கண்காணிப்பு',
        'play_games': 'அடைவதற்கு விளையாடு',
        'yes': 'ஆம்',
        'no': 'இல்லை',
        'language': 'மொழி'
    },
    'te': {
        'title': 'డిమెన్షియా అంచనా — ప్రమాణీకరణ',
        'welcome': 'స్వాగతం',
        'submit': 'జవాబులనిచ్చి పంపించండి',
        'section1': 'విభాగం 1 — ప్రాథమిక ప్రమాద కారకాలు',
        'section2': 'విభాగం 2 — జీవనశైలి & ఆరోగ్యం ప్రమాదాలు',
        'section3': 'విభాగం 3 — జ్ఞాన సంబంధ ప్రారంభ సంకేతాలు',
        'section4': 'విభాగం 4 — ప్రవర్తన/మనోభావ మార్పులు',
        'section5': 'విభాగం 5 — దైనందిన సామర్థ్యం',
        'eye_track': 'కంటి ట్రాక్',
        'play_games': 'ప్రవేశం కోసం ఆటలు ఆటాడి',
        'yes': 'అవును',
        'no': 'కాదు',
        'language': 'భాష'
    },
    'mr': {
        'title': 'डिमेंशिया भाकीत — प्रमाणीकरण',
        'welcome': 'स्वागत आहे',
        'submit': 'प्रतिक्रिया सादर करा',
        'section1': 'विभाग 1 — मूलभूत जोखीम घटक',
        'section2': 'विभाग 2 — जीवनशैली आणि आरोग्य जोखीम',
        'section3': 'विभाग 3 — संज्ञानात्मक प्रारंभिक चिन्हे',
        'section4': 'विभाग 4 — वर्तन/मूड बदल',
        'section5': 'विभाग 5 — दैनिक कार्य क्षमता',
        'eye_track': 'डोळा ट्रॅक',
        'play_games': 'प्रवेशासाठी खेळ खेळा',
        'yes': 'होय',
        'no': 'नाही',
        'language': 'भाषा'
    }
}

# Merge INDIAN_LANGS into TRANSLATIONS so t() finds them
for k,v in INDIAN_LANGS.items():
    TRANSLATIONS[k] = v

# Question label translations (keys are q_<fieldname>)
Q_LABELS = {
    'en': {
        'q_age': 'What is your age?',
        'q_sleep_hours': 'How many hours of sleep do you get per night on average?',
        'q_exercise_days': 'How many days per week do you exercise (at least 30 minutes)?',
        'q_family_dementia': 'How many close family members (parents/grandparents) had dementia?',
        'q_long_term_diseases': 'How many long-term diseases do you have? (e.g., diabetes, hypertension)',
        'q_medications_daily': 'How many medications do you take daily?',
        'q_forgotten_times': 'How many times in the last month have you forgotten appointments or tasks?',
        'q_falls_past_year': 'How many falls or balance-related incidents have you had in the past year?',

        'q_smoke': 'Do you smoke?',
        'q_drink': 'Do you drink alcohol regularly (at least once per week)?',
        'q_diabetes': 'Do you have diabetes?',
        'q_high_bp': 'Do you have high blood pressure?',
        'q_high_cholesterol': 'Do you have high cholesterol?',
        'q_history_stroke': 'Do you have a history of stroke?',

        'q_forget_recent': 'Do you often forget recent conversations or events?',
        'q_misplace_objects': 'Do you frequently misplace objects (keys, phone, wallet)?',
        'q_confused_dates': 'Do you get confused about dates or time of day?',
        'q_trouble_instructions': 'Do you have trouble following instructions or familiar tasks (e.g., cooking)?',
        'q_difficult_concentrate': 'Do you find it difficult to concentrate for long periods?',
        'q_word_finding': 'Do you struggle to find the right words while speaking?',
        'q_get_lost': 'Do you get lost in familiar places?',

        'q_mood_changes': 'Have you experienced sudden mood changes recently?',
        'q_feel_irritable': 'Have you felt unusually irritable, confused, or anxious?',
        'q_others_noticed_change': 'Have others noticed a change in your personality or behaviour?',

        'q_need_help_daily': 'Do you need help with daily tasks (shopping, bills, medicines)?',
        'q_forget_meals_meds': 'Do you forget to eat meals or take medicine on time?',
        'q_struggle_money': 'Do you struggle to manage money or simple calculations?'
    }
}

# minimal translations for question labels in supported languages
def _add_translations(lang, mapping):
    base = TRANSLATIONS.get(lang, {})
    for k,v in mapping.items():
        base[k] = v
    TRANSLATIONS[lang] = base
_add_translations('en', Q_LABELS['en'])

# Spanish question labels
_add_translations('es', {
    'q_age': '¿Cuál es su edad?',
    'q_sleep_hours': '¿Cuántas horas duerme por noche en promedio?',
    'q_exercise_days': '¿Cuántos días a la semana hace ejercicio (al menos 30 minutos)?',
    'q_family_dementia': '¿Cuántos familiares cercanos tuvieron demencia?',
    'q_long_term_diseases': '¿Cuántas enfermedades crónicas tiene? (por ejemplo, diabetes, hipertensión)',
    'q_medications_daily': '¿Cuántos medicamentos toma diariamente?',
    'q_forgotten_times': '¿Cuántas veces en el último mes olvidó citas o tareas?',
    'q_falls_past_year': '¿Cuántas caídas o incidentes relacionados con el equilibrio ha tenido en el último año?',

    'q_smoke': '¿Fuma?',
    'q_drink': '¿Bebe alcohol regularmente (al menos una vez por semana)?',
    'q_diabetes': '¿Tiene diabetes?',
    'q_high_bp': '¿Tiene presión arterial alta?',
    'q_high_cholesterol': '¿Tiene colesterol alto?',
    'q_history_stroke': '¿Tiene antecedentes de accidente cerebrovascular?',

    'q_forget_recent': '¿Olvida con frecuencia conversaciones o eventos recientes?',
    'q_misplace_objects': '¿Pierde objetos con frecuencia (llaves, teléfono, cartera)?',
    'q_confused_dates': '¿Se confunde con las fechas o la hora del día?',
    'q_trouble_instructions': '¿Tiene problemas para seguir instrucciones o tareas familiares (por ejemplo, cocinar)?',
    'q_difficult_concentrate': '¿Le resulta difícil concentrarse durante mucho tiempo?',
    'q_word_finding': '¿Le cuesta encontrar las palabras correctas al hablar?',
    'q_get_lost': '¿Se pierde en lugares familiares?',

    'q_mood_changes': '¿Ha experimentado cambios de humor repentinos recientemente?',
    'q_feel_irritable': '¿Se ha sentido inusualmente irritable, confundido o ansioso?',
    'q_others_noticed_change': '¿Otros han notado un cambio en su personalidad o comportamiento?',

    'q_need_help_daily': '¿Necesita ayuda con las tareas diarias (compras, facturas, medicamentos)?',
    'q_forget_meals_meds': '¿Olvida comer o tomar medicamentos a tiempo?',
    'q_struggle_money': '¿Le resulta difícil manejar el dinero o hacer cálculos simples?'
})

# Hindi minimal translations
_add_translations('hi', {
    'q_age': 'आपकी आयु क्या है?',
    'q_sleep_hours': 'आप प्रति रात औसतन कितने घंटे सोते हैं?',
    'q_exercise_days': 'आप सप्ताह में कितने दिन व्यायाम करते हैं (कम से कम 30 मिनट)?',
    'q_family_dementia': 'आपके कितने करीबी परिवार के सदस्यों (माता-पिता/दादा-दादी) को डिमेंशिया था?',
    'q_long_term_diseases': 'आपको कितनी दीर्घकालिक बीमारियाँ हैं? (उदा., डायबिटीज, उच्च रक्तचाप)',
    'q_medications_daily': 'आप रोज कितनी दवाइयाँ लेते हैं?',
    'q_forgotten_times': 'पिछले महीने में आपने कितनी बार अपॉइंटमेंट या कार्य भूल गए?',
    'q_falls_past_year': 'पिछले वर्ष में आपके कितने पतन या संतुलन संबंधित घटनाएँ हुईं?',

    'q_smoke': 'क्या आप धूम्रपान करते हैं?',
    'q_drink': 'क्या आप नियमित रूप से शराब पीते हैं (कम से कम सप्ताह में एक बार)?',
    'q_diabetes': 'क्या आपको डायबिटीज है?',
    'q_high_bp': 'क्या आपको उच्च रक्तचाप है?',
    'q_high_cholesterol': 'क्या आपका कोलेस्ट्रॉल हाई है?',
    'q_history_stroke': 'क्या आपका स्ट्रोक का इतिहास है?',

    'q_forget_recent': 'क्या आप अक्सर हाल की बातचीत या घटनाएँ भूल जाते हैं?',
    'q_misplace_objects': 'क्या आप अक्सर वस्तुएँ misplaced करते हैं (चाबियाँ, फोन, वॉलेट)?',
    'q_confused_dates': 'क्या आप तारीख़ों या दिन के समय को लेकर भ्रमित होते हैं?',
    'q_trouble_instructions': 'क्या आपको निर्देशों या परिचित कार्यों (जैसे खाना बनाना) का पालन करने में कठिनाई होती है?',
    'q_difficult_concentrate': 'क्या लंबे समय तक ध्यान केंद्रित करने में आपको कठिनाई होती है?',
    'q_word_finding': 'क्या बोलते समय सही शब्द खोजने में आपको कठिनाई होती है?',
    'q_get_lost': 'क्या आप परिचित जगहों में खो जाते हैं?',

    'q_mood_changes': 'क्या आपने हाल ही में अचानक मूड में बदलाव अनुभव किया है?',
    'q_feel_irritable': 'क्या आप असामान्य रूप से चिड़चिड़ा, भ्रमित या चिंतित महसूस करते हैं?',
    'q_others_noticed_change': 'क्या दूसरों ने आपकी व्यक्तित्व या व्यवहार में बदलाव देखा है?',

    'q_need_help_daily': 'क्या आपको दैनिक कार्यों (खरीदारी, बिल, दवाइयाँ) में मदद चाहिए?',
    'q_forget_meals_meds': 'क्या आप भोजन खाना या दवा समय पर लेना भूल जाते हैं?',
    'q_struggle_money': 'क्या आपको पैसे प्रबंधित करने या सरल गणनाएँ करने में कठिनाई होती है?'
})

# For brevity, copy English labels into other Indian languages as placeholders; they can be replaced with better translations later.
# Bengali translations
_add_translations('bn', {
    'q_age': 'আপনার বয়স কত?',
    'q_sleep_hours': 'সাধারণত আপনি প্রতি রাতে কত ঘণ্টা ঘুমান?',
    'q_exercise_days': 'আপনি প্রতি সপ্তাহে কত দিন (কমপক্ষে ৩০ মিনিট) ব্যায়াম করেন?',
    'q_family_dementia': 'পরিবারে (মাতা/পিতা/দাদা/দাদি) কতজনের ডিমেনশিয়া ছিল?',
    'q_long_term_diseases': 'আপনার কতটি দীর্ঘস্থায়ী রোগ আছে? (যেমন ডায়াবেটিস, উচ্চ রক্তচাপ)',
    'q_medications_daily': 'আপনি প্রতিদিন কতটি ওষুধ নেন?',
    'q_forgotten_times': 'গত মাসে আপনি কতবার অ্যাপয়েন্টমেন্ট বা কাজ ভুলি?',
    'q_falls_past_year': 'গত বছরে আপনার কতটি পড়ে যাওয়ার বা ভারসাম্য হারানোর ঘটনা ঘটেছে?',

    'q_smoke': 'আপনি কি ধূমপান করেন?',
    'q_drink': 'আপনি কি নিয়মিত মদ্যপান করেন (সপ্তাহে অন্তত একবার)?',
    'q_diabetes': 'আপনাকে কি ডায়াবেটিস আছে?',
    'q_high_bp': 'আপনাকে কি উচ্চ রক্তচাপ আছে?',
    'q_high_cholesterol': 'আপনার কোলেস্টেরল কি বেশি?',
    'q_history_stroke': 'আপনার কি স্ট্রোকের ইতিহাস আছে?',

    'q_forget_recent': 'আপনি কি প্রায়ই সাম্প্রতিক কথোপকথন বা ঘটনা ভুলে যান?',
    'q_misplace_objects': 'আপনি কি প্রায়ই জিনিসপত্র হারিয়ে ফেলেন (চাবি, ফোন, পোর্টফোলিও)?',
    'q_confused_dates': 'আপনি কি তারিখ বা দিনের সময় সম্পর্কে দ্বিধাগ্রস্ত হন?',
    'q_trouble_instructions': 'আপনি কি নির্দেশাবলী বা পরিচিত কাজ (যেমন রান্না) অনুসরণ করতে সমস্যায় পড়েন?',
    'q_difficult_concentrate': 'আপনার কি দীর্ঘ সময় মনোযোগ বজায় রাখতে কষ্ট হয়?',
    'q_word_finding': 'আপনি কি কথা বলার সময় সঠিক শব্দ খুঁজে পেতে কষ্ট অনুভব করেন?',
    'q_get_lost': 'আপনি কি পরিচিত স্থানে হারিয়ে যান?',

    'q_mood_changes': 'আপনি কি সম্প্রতি হঠাৎ মেজাজ পরিবর্তন অনুভব করেছেন?',
    'q_feel_irritable': 'আপনি কি অস্বাভাবিকভাবে রাগান্বিত, বিভ্রান্ত বা উদ্বিগ্ন অনুভব করেছেন?',
    'q_others_noticed_change': 'অন্যরা কি আপনার ব্যক্তিত্ব বা আচরণে পরিবর্তন লক্ষ্য করেছে?',

    'q_need_help_daily': 'আপনি কি দৈনন্দিন কাজ (শপিং, বিল, ওষুধ) এ সাহায্য চান?',
    'q_forget_meals_meds': 'আপনি কি খাবার খেতে বা ওষুধ সময় মতো নিতে ভুলে যান?',
    'q_struggle_money': 'আপনি কি টাকা ব্যবস্থাপনা বা সহজ গণনা করতে কষ্ট পান?'
})

# Tamil translations
_add_translations('ta', {
    'q_age': 'உங்கள் வயது என்ன?',
    'q_sleep_hours': 'சராசரியாக நீங்கள் ஒரு இரவில் எத்தனை மணி நேரம் உறங்குகிறீர்கள்?',
    'q_exercise_days': 'நீங்கள் ஒரு வாரத்தில் எத்தனை நாட்கள் (குறைந்தபட்சம் 30 நிமிடங்கள்) உடற்பயிற்சி செய்கிறீர்கள்?',
    'q_family_dementia': 'உங்கள் குடும்பத்தில் (அம்மா/அப்பா/தந்தை/பாட்டி) எத்தனையோர் டிமென்ஷியா இருந்தது?',
    'q_long_term_diseases': 'உங்களுக்கு எத்தனை நீண்டகால நோய்கள் உள்ளன? (எ.கா., நீரிழிவு, உயர் இரத்தচাপ)',
    'q_medications_daily': 'நீங்கள் தினமும் எத்தனை மருந்துகள் எடுத்துக் கொள்கிறீர்கள்?',
    'q_forgotten_times': 'கடந்த மாதத்தில் நீங்கள் எத்தனை முறைகள் நியமனங்கள் அல்லது பணிகளை மறந்தீர்கள்?',
    'q_falls_past_year': 'கடந்த ஆண்டில் உங்களுக்கு எத்தனை விழுதுகள் அல்லது சமநிலை சம்பந்தமான சம்பவங்கள் ஏற்பட்டுள்ளன?',

    'q_smoke': 'நீங்கள் புகைத்துக் கொள்கிறீர்களா?',
    'q_drink': 'நீங்கள் பழக்கமாய் மதுபானம் குடிப்பீர்களா (வாரம் குறைந்தது ஒருமுறை)?',
    'q_diabetes': 'உங்களுக்கு நீரிழிவு இருக்கிறதா?',
    'q_high_bp': 'உங்களுக்கு உயர் இரத்த அழுத்தம் இருக்கிறதா?',
    'q_high_cholesterol': 'உங்களுக்கு கொலஸ்ட்ரோல் அதிகமாக இருக்கிறதா?',
    'q_history_stroke': 'உங்களுக்கு முந்தைய உடல்நல பிரச்சனை (ஸ்ட்ரோக்) இருந்ததா?',

    'q_forget_recent': 'சமீப கலந்துரையாடல்கள் அல்லது நிகழ்வுகளை நீங்கள் அடிக்கடி மறக்கிறீர்களா?',
    'q_misplace_objects': 'சாவிகள், தொலைபேசிகள் போன்ற பொருட்களை நீங்கள் அடிக்கடி க audiovisual end up?',
    'q_confused_dates': 'தேதிகள் அல்லது நாளின் நேரத்தைப் பற்றி நீங்கள் குழப்பமா?',
    'q_trouble_instructions': 'வழிமுறைகள் அல்லது பழக்கநடை பணிகளை பின்பற்றுவதில் சிக்கலாகுமா (எ.கா., சமையல்)?',
    'q_difficult_concentrate': 'நீண்ட நேரம் கவனம் செலுத்துவதில் சிரமமா?',
    'q_word_finding': 'பேசும்போது சரியான வார்த்தைகளை கண்டுபிடிக்க சிரமமா?',
    'q_get_lost': 'பற்றுப் போய்விடு familiar places?',

    'q_mood_changes': 'சமீபமாக நீங்கள் திடீர் மனநிலை மாற்றங்களை அனுபவித்தீர்களா?',
    'q_feel_irritable': 'நீங்கள் அசாதாரணமாக பதட்டம், குழப்பம் அல்லது பதட்டம் உணர்கிறீர்களா?',
    'q_others_noticed_change': 'மற்றவோர் உங்கள் பண்போரும் நடத்தையும் மாற்றமென கவனித்துள்ளார்களா?',

    'q_need_help_daily': 'கடந்த நாளின் பணிகளில் (ஷாப்பிங், பில்ல்கள், மருந்துகள்) உங்களுக்கு உதவி தேவைதா?',
    'q_forget_meals_meds': 'உங்கள் உணவோடை அல்லது மருந்துகளை நேரத்தில் தவறவிடுகிறீர்களா?',
    'q_struggle_money': 'பணத்தை நிர்வகிக்க அல்லது எளிய கணக்குகளை செய்ய நீங்கள் போராடுகிறீர்களா?'
})

# Telugu translations
_add_translations('te', {
    'q_age': 'మీ వయస్సు ఎంత?',
    'q_sleep_hours': 'సాధారణంగా మీరు ఒక్క రాత్రికి మధ్య ఎంత గంటలు నిద్రపోతారు?',
    'q_exercise_days': 'నిమ్నత (కనీసం 30 నిమిషాలు) పాటు మీరు వారంలో ఎంత రోజులు వ్యాయామం చేస్తారు?',
    'q_family_dementia': 'మీ కుటుంబంలో (తల్లిదండ్రులు/పొద్దు తల్లిదండ్రులు) ఎన్ని మంది డిమెన్షియా ఖాయం?',
    'q_long_term_diseases': 'మీకు ఎన్ని దీర్ఘకాలిక వ్యాధులు ఉన్నాయి? (ఉదా., మధుమేహం, రక్తపోటు)',
    'q_medications_daily': 'ప్రతి రోజు మీరు ఎంత మందిని మందులు తీసుకుంటారు?',
    'q_forgotten_times': 'గత నెలలో మీరు ఎంత సార్లు అపాయింట్‍మెంట్ లేదా పనులను మర్చిపోయారు?',
    'q_falls_past_year': 'గత వంశంలో మీకు ఎంత సార్లు పతనాలు లేదా సమతుల్య సంబంధించి ఘటనలు ఉన్నాయి?',

    'q_smoke': 'మీరు పొగత్రాగుతారా?',
    'q_drink': 'మీరు సాధారణంగా మద్యపానం (అత్యల్పంగా వారానికి ఒకసారి) చేస్తారా?',
    'q_diabetes': 'మీకు మధుమేహం ఉందా?',
    'q_high_bp': 'మీకు అధిక రక్తపోటు ఉందా?',
    'q_high_cholesterol': 'మీకు కొలెస్ట్రాల్ ఎక్కువదనా?',
    'q_history_stroke': 'మీకు స్ట్రోక్ చరిత్ర ఉందా?',

    'q_forget_recent': 'మీరు తరచుగా ఇటీవల సంభాషణలు లేదా సంఘటనలను మరవుతారా?',
    'q_misplace_objects': 'మీరు తరచూ వస్తువులను తప్పుగా ఉంచుతారా (తాళాలు, ఫోన్, వాలెట్)?',
    'q_confused_dates': 'మీరు తేదీల గురించి లేదా రోజుల సమయం గురించి గుజ్ఝుతారా?',
    'q_trouble_instructions': 'నిర్దేశాలను లేదా పరిచయ పనులను అనుసరించడానికి మీరు పని ఇబ్బంది పడుతున్నారా?',
    'q_difficult_concentrate': 'దీర్ఘకాలం ఫోకస్ చేయటానికి మీకు బంగారు ఉందా?',
    'q_word_finding': 'మాట్లాడేటప్పుడు సరైన పదాలను కనుగొనేందుకు మీకు ఇబ్బంది ఉంది?',
    'q_get_lost': 'మీరు పరిచయ ప్రదేశాల్లో తప్పిపోతారా?',

    'q_mood_changes': 'మీరు ఇటీవలి కాలంలో అకస్మాత్తుగా మూడ్ మార్పులను అనుభవించారా?',
    'q_feel_irritable': 'మీరు అసాధారణంగా చिड_behavioral or anxious?',
    'q_others_noticed_change': 'ఇతరులు మీ వ్యక్తిత్వం లేదా ప్రవర్తనలో మార్పును గమనించారా?',

    'q_need_help_daily': 'రోజూ పనులకు (షాపింగ్, బిల్లు, ఔషధాలు) మీకు సహాయం అవసరమా?',
    'q_forget_meals_meds': 'మీరు భోజనం లేదా మందులు సమయానికి తీసుకోవడం మర్చిపోతున్నారా?',
    'q_struggle_money': 'మీరు డబ్బు నిర్వహణ లేదా సులభ గణనలు చేయడంలో ఇబ్బంది పడుతున్నారా?'
})

# Marathi translations
_add_translations('mr', {
    'q_age': 'आपले वय किती आहे?',
    'q_sleep_hours': 'सामान्यतः आपल्याला एका रात्री किती तास झोप येते?',
    'q_exercise_days': 'आपण आठवड्यात किती दिवस (किमान 30 मिनिटे) व्यायाम करता?',
    'q_family_dementia': 'आपल्या कुटुंबातील किती नातेवाईकांना (पालक/आधिकार) डिमेंशिया झाले आहे?',
    'q_long_term_diseases': 'आपल्याला किती दीर्घकालीन आजार आहेत? (उदा., डायबेटीस, उच्च रक्तदाब)',
    'q_medications_daily': 'आपण दररोज किती औषधे घेत आहात?',
    'q_forgotten_times': 'गेल्या महिन्यात आपण किती वेळा अपॉइंटमेंट किंवा काम विसरले आहेत?',
    'q_falls_past_year': 'गेल्या वर्षात आपल्याला किती पडण्याचे किंवा संतुलन-संबंधित घटना झाल्या आहेत?',

    'q_smoke': 'आपण धूम्रपान करता का?',
    'q_drink': 'आपण नियमितपणे मद्यपान करता का (किमान आठवड्यात एकदा)?',
    'q_diabetes': 'आपल्याला मधुमेह आहे का?',
    'q_high_bp': 'आपल्याला उच्च रक्तदाब आहे का?',
    'q_high_cholesterol': 'आपला कोलेस्टेरॉल जास्त आहे का?',
    'q_history_stroke': 'आपला स्ट्रोकचा इतिहास आहे का?',

    'q_forget_recent': 'आपण नेहमी अलीकडील संभाषणे किंवा घटना विसरता का?',
    'q_misplace_objects': 'आपणे की, फोन, वॉलेट सारखी वस्तू सतत हरवता का?',
    'q_confused_dates': 'आपण तारखा किंवा दिवसाच्या वेळेबद्दल संभ्रमित होता का?',
    'q_trouble_instructions': 'आपण निर्देश किंवा परिचित कामे (उदा., स्वयंपाक) पाळण्यात त्रास होतो का?',
    'q_difficult_concentrate': 'लांब वेळ लक्ष केंद्रित करण्यात आपल्याला अडचण होते का?',
    'q_word_finding': 'बोलताना योग्य शब्द शोधण्यात आपल्याला अडचण आहे का?',
    'q_get_lost': 'आपण परिचित ठिकाणी हरवता का?',

    'q_mood_changes': 'आपण अलीकडे अचानक मूड बदल अनुभवले का?',
    'q_feel_irritable': 'आपण असामान्यरीत्या चिडचिडा, गोंधळलेला किंवा चिंताग्रस्त असा अनुभव घेत आहात का?',
    'q_others_noticed_change': 'इतरांनी आपल्या व्यक्तिमत्व किंवा वर्तनात बदल बघितला का?',

    'q_need_help_daily': 'आपण दररोजच्या कामांसाठी (खरेदी, बिले, औषधे) मदत आवश्यक आहे का?',
    'q_forget_meals_meds': 'आपण जेवण किंवा औषधे वेळेवर घेणे विसरता का?',
    'q_struggle_money': 'पैसे व्यवस्थापित करण्यात किंवा सोप्पे गणिते करण्यास आपण संघर्ष करता का?'
})

# Add general result/disclaimer labels to all supported languages (placeholders where necessary)
for L in ['en','es','hi','bn','ta','te','mr']:
    _add_translations(L, {
        'your_risk_is': TRANSLATIONS.get('en', {}).get('your_risk_is', 'Your estimated risk'),
        'risk_low': TRANSLATIONS.get('en', {}).get('risk_low', 'Low risk'),
        'risk_moderate': TRANSLATIONS.get('en', {}).get('risk_moderate', 'Moderate risk'),
        'risk_high': TRANSLATIONS.get('en', {}).get('risk_high', 'High risk'),
        'risk_very_high': TRANSLATIONS.get('en', {}).get('risk_very_high', 'Very high risk'),
        'disclaimer': TRANSLATIONS.get('en', {}).get('disclaimer', 'This tool is for informational purposes only.'),
        'contact_doctor': TRANSLATIONS.get('en', {}).get('contact_doctor', 'Contact a doctor for evaluation')
    })

BASE_DIR = os.path.dirname(__file__)
DATABASE = os.path.join(BASE_DIR, 'users.db')

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_secret_change_me')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.context_processor
def inject_helpers():
    def t(key):
        lang = session.get('lang', 'en')
        return TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)

    return dict(t=t, current_lang=session.get('lang', 'en'), username=session.get('username'))

def init_db():
    db = get_db()
    db.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    ''')
    # Store questionnaire responses as JSON per user
    db.execute('''
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            answers TEXT NOT NULL,
            created_at TEXT NOT NULL,
            risk_score REAL,
            risk_category TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    db.commit()
    # Ensure users table has a language column for persisting user preference
    try:
        db.execute("ALTER TABLE users ADD COLUMN language TEXT DEFAULT 'en'")
        db.commit()
    except sqlite3.OperationalError:
        # column probably already exists; ignore
        pass

    # Ensure responses table has risk columns (in case added after initial users)
    try:
        db.execute("ALTER TABLE responses ADD COLUMN risk_score REAL")
        db.execute("ALTER TABLE responses ADD COLUMN risk_category TEXT")
        db.commit()
    except sqlite3.OperationalError:
        pass


def compute_risk(answers: dict):
    """
    Compute a simple heuristic risk score (0-100) and category from the answers dict.
    This is a heuristic educational estimator and NOT a medical diagnosis.
    """
    score = 0.0

    # Section 1 numeric heuristics
    age = answers.get('age') or 0
    try:
        age = int(age)
    except Exception:
        age = 0
    if age >= 80:
        score += 40
    elif age >= 70:
        score += 30
    elif age >= 60:
        score += 15
    elif age >= 50:
        score += 5

    sleep = answers.get('sleep_hours')
    try:
        sleep = float(sleep) if sleep is not None else None
    except Exception:
        sleep = None
    if sleep is not None:
        if sleep < 5:
            score += 10
        elif sleep < 6:
            score += 6
        elif sleep > 9:
            score += 8
        elif sleep > 8:
            score += 4

    ex = answers.get('exercise_days') or 0
    try:
        ex = int(ex)
    except Exception:
        ex = 0
    if ex == 0:
        score += 8
    elif ex <= 2:
        score += 6
    elif ex <= 4:
        score += 3

    fam = answers.get('family_dementia') or 0
    try:
        fam = int(fam)
    except Exception:
        fam = 0
    score += min(fam * 10, 30)

    longt = answers.get('long_term_diseases') or 0
    try:
        longt = int(longt)
    except Exception:
        longt = 0
    score += min(longt * 5, 20)

    meds = answers.get('medications_daily') or 0
    try:
        meds = int(meds)
    except Exception:
        meds = 0
    score += min(meds * 1, 10)

    forgot = answers.get('forgotten_times') or 0
    try:
        forgot = int(forgot)
    except Exception:
        forgot = 0
    score += min(forgot * 2, 20)

    falls = answers.get('falls_past_year') or 0
    try:
        falls = int(falls)
    except Exception:
        falls = 0
    score += min(falls * 3, 15)

    # Binary questions: add weighted points
    yn_weights = {
        # section2
        'smoke': 5, 'drink': 4, 'diabetes': 8, 'high_bp': 8, 'high_cholesterol': 5, 'history_stroke': 15,
        # section3
        'forget_recent': 8, 'misplace_objects': 6, 'confused_dates': 7, 'trouble_instructions': 8, 'difficult_concentrate': 6, 'word_finding': 7, 'get_lost': 9,
        # section4
        'mood_changes': 4, 'feel_irritable': 4, 'others_noticed_change': 6,
        # section5
        'need_help_daily': 12, 'forget_meals_meds': 10, 'struggle_money': 10
    }

    for k,w in yn_weights.items():
        if answers.get(k) is True:
            score += w

    # Cap score to 100
    score = max(0.0, min(100.0, score))

    # Category
    if score < 25:
        cat = 'risk_low'
    elif score < 55:
        cat = 'risk_moderate'
    elif score < 75:
        cat = 'risk_high'
    else:
        cat = 'risk_very_high'

    return float(score), cat

# Some Flask versions (or environments) may not provide the
# `before_first_request` attribute on the app instance. Initialize the
# database explicitly using an application context instead.
with app.app_context():
    init_db()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    if 'user_id' in session:
        return render_template('layout.html', logged_in=True)
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')

        if not username or not email or not password:
            flash('Please fill out all fields.', 'danger')
            return render_template('register.html')
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        db = get_db()
        try:
            db.execute('INSERT INTO users (username, email, password, language) VALUES (?, ?, ?, ?)',
                       (username, email, generate_password_hash(password), session.get('lang', 'en')))
            db.commit()
            flash('Registration successful. Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already taken.', 'danger')
            return render_template('register.html')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            # load persisted language preference if available
            try:
                lang = user['language'] if 'language' in user.keys() and user['language'] else 'en'
            except Exception:
                lang = 'en'
            session['lang'] = lang
            flash('Logged in successfully.', 'success')
            return redirect(url_for('questionnaire_root'))
        flash('Invalid credentials.', 'danger')
        return render_template('login.html')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


def _require_login():
    if 'user_id' not in session:
        flash('Please log in to continue.', 'info')
        return False
    return True


@app.route('/questionnaire')
def questionnaire_root():
    # Redirect to section 1 by default
    return redirect(url_for('questionnaire_section', section=1))


@app.route('/questionnaire/<int:section>', methods=['GET', 'POST'])
def questionnaire_section(section):
    if not _require_login():
        return redirect(url_for('login'))

    # Section mapping and fields
    sections = {
        1: {
            'title_key': 'section1',
            'fields': ['age','sleep_hours','exercise_days','family_dementia','long_term_diseases','medications_daily','forgotten_times','falls_past_year'],
            'type': 'numeric'
        },
        2: {
            'title_key': 'section2',
            'fields': ['smoke','drink','diabetes','high_bp','high_cholesterol','history_stroke'],
            'type': 'yn'
        },
        3: {
            'title_key': 'section3',
            'fields': ['forget_recent','misplace_objects','confused_dates','trouble_instructions','difficult_concentrate','word_finding','get_lost'],
            'type': 'yn'
        },
        4: {
            'title_key': 'section4',
            'fields': ['mood_changes','feel_irritable','others_noticed_change'],
            'type': 'yn'
        },
        5: {
            'title_key': 'section5',
            'fields': ['need_help_daily','forget_meals_meds','struggle_money'],
            'type': 'yn'
        }
    }

    if section not in sections:
        return redirect(url_for('questionnaire_section', section=1))

    if request.method == 'POST':
        # save posted fields to session partial_answers
        partial = session.get('partial_answers', {})
        sec = sections[section]
        try:
            for f in sec['fields']:
                val = request.form.get(f, '').strip()
                if sec['type'] == 'numeric':
                    partial[f] = int(val) if val != '' else None
                else:
                    if val == 'yes':
                        partial[f] = True
                    elif val == 'no':
                        partial[f] = False
                    else:
                        partial[f] = None
        except ValueError:
            flash('Please provide valid numbers for numeric fields.', 'danger')
            return render_template('questionnaire_section.html', section=section, sec=sec)

        session['partial_answers'] = partial
        # if last section, commit to DB and compute risk
        if section == 5:
            db = get_db()
            # compute risk score and category
            try:
                risk_score, risk_cat = compute_risk(partial)
            except Exception:
                risk_score, risk_cat = 0.0, 'risk_low'

            db.execute('INSERT INTO responses (user_id, answers, created_at, risk_score, risk_category) VALUES (?, ?, ?, ?, ?)',
                       (session['user_id'], json.dumps(partial), datetime.utcnow().isoformat(), risk_score, risk_cat))
            db.commit()
            # clear partial answers
            session.pop('partial_answers', None)
            flash('Responses saved.', 'success')
            # redirect to result page to show risk and disclaimer
            return redirect(url_for('result'))

        # otherwise go to next section
        return redirect(url_for('questionnaire_section', section=section+1))

    # GET: render section form, prefill from session if present
    sec = sections[section]
    partial = session.get('partial_answers', {})
    return render_template('questionnaire_section.html', section=section, sec=sec, partial=partial)


@app.route('/access')
def access():
    if not _require_login():
        return redirect(url_for('login'))
    return render_template('access.html')


@app.route('/set_language', methods=['POST'])
def set_language():
    lang = request.form.get('lang', 'en')
    if lang not in TRANSLATIONS:
        lang = 'en'
    session['lang'] = lang
    # if user logged in, persist their language preference to the DB
    if 'user_id' in session:
        try:
            db = get_db()
            db.execute('UPDATE users SET language = ? WHERE id = ?', (lang, session['user_id']))
            db.commit()
        except Exception:
            pass
    # redirect back to referrer or home
    ref = request.headers.get('Referer') or url_for('index')
    return redirect(ref)


@app.route('/result')
def result():
    if not _require_login():
        return redirect(url_for('login'))
    db = get_db()
    # fetch latest response for this user
    row = db.execute('SELECT * FROM responses WHERE user_id = ? ORDER BY created_at DESC LIMIT 1', (session['user_id'],)).fetchone()
    if not row:
        flash('No responses found. Please complete the questionnaire.', 'info')
        return redirect(url_for('questionnaire_root'))

    try:
        answers = json.loads(row['answers']) if row['answers'] else {}
    except Exception:
        answers = {}

    # try to get stored risk, otherwise compute
    try:
        score = float(row['risk_score']) if 'risk_score' in row.keys() and row['risk_score'] is not None else None
    except Exception:
        score = None
    try:
        cat = row['risk_category'] if 'risk_category' in row.keys() and row['risk_category'] else None
    except Exception:
        cat = None

    if score is None or cat is None:
        try:
            score, cat = compute_risk(answers)
        except Exception:
            score, cat = 0.0, 'risk_low'

    return render_template('result.html', score=score, category_key=cat)


@app.route('/api/submit_final', methods=['POST'])
def api_submit_final():
    """API endpoint to accept final questionnaire data, compute risk, save it, and return JSON.
    This allows the front-end to show a modal/dialog with animated progress without a full redirect.
    """
    if not _require_login():
        return ({'error': 'not_logged_in'}, 401)

    # Reconstruct partial answers from form fields in POST
    sections = {
        1: {
            'fields': ['age','sleep_hours','exercise_days','family_dementia','long_term_diseases','medications_daily','forgotten_times','falls_past_year'],
            'type': 'numeric'
        },
        2: { 'fields': ['smoke','drink','diabetes','high_bp','high_cholesterol','history_stroke'], 'type': 'yn' },
        3: { 'fields': ['forget_recent','misplace_objects','confused_dates','trouble_instructions','difficult_concentrate','word_finding','get_lost'], 'type': 'yn' },
        4: { 'fields': ['mood_changes','feel_irritable','others_noticed_change'], 'type': 'yn' },
        5: { 'fields': ['need_help_daily','forget_meals_meds','struggle_money'], 'type': 'yn' }
    }

    # gather all posted fields into answers dict
    answers = {}
    for sec in sections.values():
        for f in sec['fields']:
            val = request.form.get(f, '').strip()
            if sec['type'] == 'numeric':
                try:
                    answers[f] = int(val) if val != '' else None
                except Exception:
                    answers[f] = None
            else:
                if val == 'yes':
                    answers[f] = True
                elif val == 'no':
                    answers[f] = False
                else:
                    answers[f] = None

    # compute risk
    try:
        score, cat = compute_risk(answers)
    except Exception:
        score, cat = 0.0, 'risk_low'

    # persist
    try:
        db = get_db()
        db.execute('INSERT INTO responses (user_id, answers, created_at, risk_score, risk_category) VALUES (?, ?, ?, ?, ?)',
                   (session['user_id'], json.dumps(answers), datetime.utcnow().isoformat(), score, cat))
        db.commit()
    except Exception:
        # don't fail the UI; return computed result even if DB save failed
        pass

    return ({'score': score, 'category_key': cat}, 200)

if __name__ == '__main__':
    app.run(debug=True)

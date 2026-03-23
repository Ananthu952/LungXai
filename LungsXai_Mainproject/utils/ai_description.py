import random

disease_data = {

# =========================
# 1️⃣ BACTERIAL PNEUMONIA
# =========================

"Bacterial Pneumonia": [

{
"definition": "Lobar consolidation is observed, consistent with bacterial pneumonia.",
"symptoms": "High-grade fever, productive cough, and pleuritic chest pain.",
"recommendation": "Immediate initiation of antibiotic therapy is recommended.",
"clinical_note": "Radiological pattern favors bacterial etiology.",
"severity": "Moderate to severe lung involvement.",
"possible_causes": "Streptococcus pneumoniae or other bacterial pathogens.",
"risk_factors": "Smoking, diabetes, elderly age group.",
"diagnostic_tests": "Sputum culture and complete blood count.",
"treatment_overview": "Broad-spectrum antibiotics with supportive care.",
"follow_up": "Repeat imaging in 10–14 days."
},

{
"definition": "Segmental consolidation detected in lower lung zone.",
"symptoms": "Persistent cough with purulent sputum.",
"recommendation": "Pulmonology consultation advised.",
"clinical_note": "Early treatment reduces complication risk.",
"severity": "Localized moderate infection.",
"possible_causes": "Community-acquired bacterial infection.",
"risk_factors": "Chronic lung disease and weakened immunity.",
"diagnostic_tests": "Chest CT scan and inflammatory markers.",
"treatment_overview": "Targeted antibiotic therapy.",
"follow_up": "Clinical reassessment within one week."
},

{
"definition": "Dense alveolar opacity suggesting acute bacterial infection.",
"symptoms": "Chills, fever, and shortness of breath.",
"recommendation": "Hospital admission if respiratory distress worsens.",
"clinical_note": "Monitor oxygen saturation closely.",
"severity": "Severe inflammatory involvement.",
"possible_causes": "Severe bacterial pneumonia.",
"risk_factors": "Cardiovascular comorbidities.",
"diagnostic_tests": "Arterial blood gas and blood culture.",
"treatment_overview": "Intravenous antibiotic therapy.",
"follow_up": "Continuous inpatient monitoring."
}

],

# =========================
# 2️⃣ VIRAL PNEUMONIA
# =========================

"Viral Pneumonia": [

{
"definition": "Diffuse interstitial infiltrates suggest viral pneumonia.",
"symptoms": "Dry cough, mild fever, and fatigue.",
"recommendation": "Supportive therapy and monitoring advised.",
"clinical_note": "Radiological pattern typical for viral etiology.",
"severity": "Mild to moderate involvement.",
"possible_causes": "Respiratory viral infection.",
"risk_factors": "Immunocompromised individuals.",
"diagnostic_tests": "Viral PCR testing.",
"treatment_overview": "Hydration and antiviral therapy if indicated.",
"follow_up": "Monitor symptoms over 7 days."
},

{
"definition": "Bilateral patchy opacities visible.",
"symptoms": "Shortness of breath and body aches.",
"recommendation": "Clinical observation recommended.",
"clinical_note": "Usually self-limiting in healthy individuals.",
"severity": "Moderate lung involvement.",
"possible_causes": "Influenza or respiratory viruses.",
"risk_factors": "Recent viral exposure.",
"diagnostic_tests": "Chest X-ray and viral panel.",
"treatment_overview": "Supportive respiratory care.",
"follow_up": "Re-evaluation if symptoms persist."
},

{
"definition": "Ground-glass opacities noted in both lungs.",
"symptoms": "Low-grade fever and persistent dry cough.",
"recommendation": "Oxygen monitoring suggested.",
"clinical_note": "Differentiation from COVID-19 required.",
"severity": "Moderate viral pneumonia.",
"possible_causes": "Respiratory syncytial virus or influenza.",
"risk_factors": "Elderly patients.",
"diagnostic_tests": "Inflammatory markers and viral screening.",
"treatment_overview": "Symptomatic treatment and rest.",
"follow_up": "Follow-up imaging if needed."
}

],

# =========================
# 3️⃣ TUBERCULOSIS
# =========================

"Tuberculosis": [

{
"definition": "Upper lobe infiltrates consistent with pulmonary tuberculosis.",
"symptoms": "Chronic cough, night sweats, and weight loss.",
"recommendation": "Sputum AFB testing required.",
"clinical_note": "Chronic granulomatous infection suspected.",
"severity": "Chronic infectious process.",
"possible_causes": "Mycobacterium tuberculosis infection.",
"risk_factors": "Close contact exposure.",
"diagnostic_tests": "GeneXpert and sputum smear.",
"treatment_overview": "Anti-tubercular therapy regimen.",
"follow_up": "Monthly clinical monitoring."
},

{
"definition": "Fibrotic changes and nodular densities observed.",
"symptoms": "Hemoptysis and persistent fatigue.",
"recommendation": "Specialist referral advised.",
"clinical_note": "Possible reactivation TB.",
"severity": "Moderate to advanced TB.",
"possible_causes": "Reactivation of latent infection.",
"risk_factors": "HIV infection.",
"diagnostic_tests": "Chest CT and microbiological confirmation.",
"treatment_overview": "Long-term ATT therapy.",
"follow_up": "Regular sputum testing."
},

{
"definition": "Cavitary lesions detected in upper lobes.",
"symptoms": "Chronic productive cough.",
"recommendation": "Immediate isolation and evaluation.",
"clinical_note": "High transmission risk.",
"severity": "Severe active tuberculosis.",
"possible_causes": "Active pulmonary TB.",
"risk_factors": "Malnutrition and immunosuppression.",
"diagnostic_tests": "Sputum culture and chest imaging.",
"treatment_overview": "Intensive phase ATT.",
"follow_up": "Strict adherence monitoring."
}

],

# =========================
# 4️⃣ CORONA VIRUS DISEASE
# =========================

"Corona Virus Disease": [

{
"definition": "Bilateral peripheral ground-glass opacities observed.",
"symptoms": "Fever, dry cough, and fatigue.",
"recommendation": "RT-PCR testing advised.",
"clinical_note": "Radiological pattern consistent with COVID-19.",
"severity": "Moderate viral involvement.",
"possible_causes": "SARS-CoV-2 infection.",
"risk_factors": "Elderly and comorbid patients.",
"diagnostic_tests": "RT-PCR and CRP levels.",
"treatment_overview": "Supportive care and oxygen therapy.",
"follow_up": "Home isolation with daily monitoring."
},

{
"definition": "Diffuse inflammatory lung changes detected.",
"symptoms": "Loss of smell and breathlessness.",
"recommendation": "Immediate physician consultation.",
"clinical_note": "Monitor oxygen saturation closely.",
"severity": "Moderate to severe COVID-19.",
"possible_causes": "Coronavirus infection.",
"risk_factors": "Diabetes and hypertension.",
"diagnostic_tests": "Chest CT and inflammatory markers.",
"treatment_overview": "Antiviral and supportive therapy.",
"follow_up": "Frequent reassessment."
},

{
"definition": "Subpleural opacities seen bilaterally.",
"symptoms": "Chills and persistent cough.",
"recommendation": "Isolation protocols required.",
"clinical_note": "Community transmission risk present.",
"severity": "Mild to moderate involvement.",
"possible_causes": "Viral pneumonia due to SARS-CoV-2.",
"risk_factors": "Recent exposure history.",
"diagnostic_tests": "PCR and oxygen monitoring.",
"treatment_overview": "Symptomatic treatment.",
"follow_up": "Follow public health guidance."
}

],

# =========================
# 5️⃣ NORMAL
# =========================

"Normal": [

{
"definition": "No radiographic evidence of pulmonary pathology.",
"symptoms": "No abnormal imaging findings detected.",
"recommendation": "Routine health monitoring advised.",
"clinical_note": "Lung fields appear clear.",
"severity": "No pathological severity.",
"possible_causes": "Normal anatomical variation.",
"risk_factors": "None identified.",
"diagnostic_tests": "No additional testing required.",
"treatment_overview": "No treatment necessary.",
"follow_up": "Consult physician if symptoms arise."
},

{
"definition": "Clear lung fields without consolidation.",
"symptoms": "No radiological abnormalities observed.",
"recommendation": "Preventive health practices recommended.",
"clinical_note": "Cardiothoracic ratio within normal limits.",
"severity": "Normal study.",
"possible_causes": "Healthy lung structure.",
"risk_factors": "None.",
"diagnostic_tests": "Routine check-up only.",
"treatment_overview": "No intervention required.",
"follow_up": "Annual health screening."
},

{
"definition": "No suspicious infiltrates or opacities.",
"symptoms": "Pulmonary structures preserved.",
"recommendation": "Continue regular health maintenance.",
"clinical_note": "No acute radiological concerns.",
"severity": "No abnormal findings.",
"possible_causes": "Normal chest X-ray.",
"risk_factors": "None.",
"diagnostic_tests": "Not indicated.",
"treatment_overview": "No medical treatment needed.",
"follow_up": "Seek care if symptoms develop."
}

]

}

def confidence_tone(confidence):
    if confidence >= 85:
        return "The model demonstrates a high level of certainty in this assessment."
    elif confidence >= 65:
        return "The model indicates a moderate probability for this finding."
    else:
        return "The confidence level is relatively low, and careful clinical correlation is essential."


def generate_ai_description(predicted_class, confidence):

    data = disease_data.get(predicted_class)

    if not data:
        return "AI detected an abnormal pattern. Further clinical evaluation is recommended."

    template = random.choice(data)  # since each class is a list of dicts

    paragraph = f"""
    {template['definition']} {template['symptoms']} {template['clinical_note']} 
    The overall severity is described as {template['severity']}. 
    Possible causes include {template['possible_causes']}. 
    Associated risk factors may include {template['risk_factors']}. 
    Recommended diagnostic evaluation includes {template['diagnostic_tests']}. 
    The general treatment strategy involves {template['treatment_overview']}. 
    {template['recommendation']} Follow-up advice: {template['follow_up']}.
    """

    return " ".join(paragraph.split())
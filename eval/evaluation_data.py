# evaluation_data.py

EVAL_DATA = [
    {
        "question": "What are standard procedures for BP measurement?",
        "ground_truth_answer": (
            "1. Patient preparation and position: Patient should be in a relaxed state for 5 minutes before measurement of BP. Patient should not have had caffeine in the past 1 hour or smoked in the past 30 minutes. Patient should be seated comfortably with back supported, with arm at heart level, and legs in an uncrossed position."
            "2. Choice of BP device: Mercury sphygmomanometer or any other device (including electronic digital oscillometric devices) which has been validated using a standard protocol, and has been calibrated regularly"
            "3. Cuff size and placement: The cuff size should be appropriate for the patient. Length of bladder should be 80% of arm circumference and width should be 40% of arm circumference, and a large adult cuff should be used for an obese patient. Patient should not wear any constrictive clothing. Place the midline of the cuff over the pulsations of the brachial artery, at a distance of 2-3 cm above the cubital fossa."
            "4.  Procedure to measure systolic and diastolic blood pressure: Palpate the radial pulse and then inflate the cuff to 30 mm beyond the disappearance of the radial pulse. Deflate the cuff at 2-3 mm per second and record by auscultation with the stethoscope over the brachial artery, the first and the last sounds as the systolic and diastolic blood pressure respectively. If the patient is diabetic or above 65 years measure the BP in supine position, and 2 minutes after assuming the standing position to check for postural hypotension"
            "5.  No. of measurements and recording the result: At least 2 readings should be taken at an interval of 1 minute. If the readings differ by more than 5 mm Hg takes a third reading. The lower of the readings should be taken as the representative SBP and DBP. "
        ),
        "relevant_sources": [
            "data/pdf_files/Hypertension.pdf"
        ]
    },
    {
        "question": "What is Cancer?",
        "ground_truth_answer": (
            "Cancer is the uncontrolled growth of abnormal cells anywhere in the body. These abnormal cells are termed cancer cells, malignant cells, or tumor cells."
        ),
        "relevant_sources": [
            "data/pdf_files/Cancernotes1.pdf"
        ]
    },
    {
        "question": "What are cancer symptoms and signs?",
        "ground_truth_answer": (
            """Symptoms and signs of cancer depend on the type of cancer, where it is located, and/or where the cancer cells have spread. For example, breast cancer may present as a lump in the breast or as nipple discharge while metastatic breast cancer may present with symptoms of pain (if spread to bones), extreme fatigue (lungs), or seizures (brain). A few patients show no signs or symptoms until the cancer is far advanced"""
        ),
        "relevant_sources": [
            "data/pdf_files/Cancernotes1.pdf"
        ]
    },
    {
        "question": "What are the causes of obesity?",
        "ground_truth_answer": (
            "Main causes of obesity are wrong choices of food (with high sugar & fat and/or fast food), excessive eating and lack of physical activity (sedentary life)"
        ),
        "relevant_sources": [
            "data/pdf_files/Obesity.pdf"
        ]
    }
     
]

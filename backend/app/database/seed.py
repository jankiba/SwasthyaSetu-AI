"""
SwasthyaSetu AI — Demo Data Seeder
Populates the database with realistic rural Gujarat healthcare data.

Demo accounts:
  patient@demo.com  / Demo@1234  (PATIENT)
  asha@demo.com     / Demo@1234  (ASHA_WORKER)
  phc@demo.com      / Demo@1234  (PHC_STAFF)
  admin@demo.com    / Demo@1234  (ADMIN)
"""
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.models.phc import PHC
from app.models.doctor import Doctor, DoctorAvailability
from app.models.asha_worker import ASHAWorker
from app.models.patient import Patient
from app.models.triage import TriageSession, SeverityLevel
from app.models.appointment import Appointment, AppointmentStatus, ConsultationType
from app.models.medicine import Medicine, MedicineStock
from app.models.followup import FollowUp, FollowUpPriority, FollowUpStatus
from app.models.notification import Notification
from app.services.auth_service import get_password_hash


def _days_ago(n: int) -> datetime:
    return datetime.utcnow() - timedelta(days=n)


def _date_str(offset_days: int) -> str:
    return (date.today() + timedelta(days=offset_days)).strftime("%Y-%m-%d")


def run_seed(db: Session):
    print("Seeding SwasthyaSetu AI demo data...")

    # ──────────────────────────────────────────
    # PHCs
    # ──────────────────────────────────────────
    waghai_phc = PHC(
        name="Waghai PHC",
        district="The Dangs",
        address="Waghai Main Road, The Dangs, Gujarat 394730",
        phone="02631-220101",
        total_beds=30,
    )
    nandod_phc = PHC(
        name="Nandod PHC",
        district="Narmada",
        address="Nandod Town, Narmada, Gujarat 393110",
        phone="02640-220202",
        total_beds=40,
    )
    chhota_udepur_phc = PHC(
        name="Chhota Udepur PHC",
        district="Chhota Udepur",
        address="Chhota Udepur Main Road, Gujarat 391165",
        phone="02669-220303",
        total_beds=35,
    )
    db.add_all([waghai_phc, nandod_phc, chhota_udepur_phc])
    db.flush()

    # ──────────────────────────────────────────
    # Doctors
    # ──────────────────────────────────────────
    doctors_data = [
        dict(name="Dr. Priya Shah", specialization="General Physician",
             phone="9876500001", email="priya.shah@swasthyasetu.in",
             years_experience=8, languages=["Hindi", "Gujarati", "English"], is_available=True),
        dict(name="Dr. Amit Patel", specialization="Pediatrician",
             phone="9876500002", email="amit.patel@swasthyasetu.in",
             years_experience=12, languages=["Hindi", "Gujarati"], is_available=True),
        dict(name="Dr. Neha Joshi", specialization="Internal Medicine",
             phone="9876500003", email="neha.joshi@swasthyasetu.in",
             years_experience=10, languages=["Hindi", "English"], is_available=True),
        dict(name="Dr. Rajesh Desai", specialization="Dermatology",
             phone="9876500004", email="rajesh.desai@swasthyasetu.in",
             years_experience=6, languages=["Gujarati", "Hindi"], is_available=True),
        dict(name="Dr. Meena Bhatt", specialization="Gynecology",
             phone="9876500005", email="meena.bhatt@swasthyasetu.in",
             years_experience=15, languages=["Gujarati", "Hindi", "English"], is_available=True),
    ]
    doctors = [Doctor(**d) for d in doctors_data]
    db.add_all(doctors)
    db.flush()

    # Availability: Mon–Sat (0–5) 09:00–17:00, 15-min slots
    for doc in doctors:
        for day in range(6):  # Monday to Saturday
            db.add(DoctorAvailability(
                doctor_id=doc.id,
                day_of_week=day,
                start_time="09:00",
                end_time="17:00",
                slot_duration_minutes=15,
                max_slots=20,
            ))
    db.flush()

    # ──────────────────────────────────────────
    # Users (demo accounts)
    # ──────────────────────────────────────────
    pwd = get_password_hash("Demo@1234")

    admin_user = User(email="admin@demo.com", hashed_password=pwd,
                      full_name="Admin User", role=UserRole.ADMIN, is_active=True)
    phc_user = User(email="phc@demo.com", hashed_password=pwd,
                    full_name="PHC Staff", role=UserRole.PHC_STAFF, is_active=True)
    asha_user1 = User(email="asha@demo.com", hashed_password=pwd,
                      full_name="Savitaben Rathva", role=UserRole.ASHA_WORKER, is_active=True)
    asha_user2 = User(email="asha2@demo.com", hashed_password=pwd,
                      full_name="Kamla Vasava", role=UserRole.ASHA_WORKER, is_active=True)
    asha_user3 = User(email="asha3@demo.com", hashed_password=pwd,
                      full_name="Nirmala Gamit", role=UserRole.ASHA_WORKER, is_active=True)
    patient_user = User(email="patient@demo.com", hashed_password=pwd,
                        full_name="Ramila Bhen", role=UserRole.PATIENT, is_active=True)

    db.add_all([admin_user, phc_user, asha_user1, asha_user2, asha_user3, patient_user])
    db.flush()

    # ──────────────────────────────────────────
    # ASHA Workers
    # ──────────────────────────────────────────
    asha1 = ASHAWorker(
        user_id=asha_user1.id,
        name="Savitaben Rathva",
        phone="9876501001",
        village="Waghai",
        district="The Dangs",
        phc_id=waghai_phc.id,
        assigned_villages=["Waghai", "Subir", "Ahwa"],
    )
    asha2 = ASHAWorker(
        user_id=asha_user2.id,
        name="Kamla Vasava",
        phone="9876501002",
        village="Rajpipla",
        district="Narmada",
        phc_id=nandod_phc.id,
        assigned_villages=["Rajpipla", "Nandod", "Garudeshwar"],
    )
    asha3 = ASHAWorker(
        user_id=asha_user3.id,
        name="Nirmala Gamit",
        phone="9876501003",
        village="Bodeli",
        district="Chhota Udepur",
        phc_id=chhota_udepur_phc.id,
        assigned_villages=["Bodeli", "Kawant", "Jetpur Pavi"],
    )
    db.add_all([asha1, asha2, asha3])
    db.flush()

    # ──────────────────────────────────────────
    # Patients (20 demo patients)
    # ──────────────────────────────────────────
    patients_data = [
        # The Dangs / Waghai
        dict(name="Ramila Bhen", age=34, sex="F", village="Waghai", district="The Dangs",
             phone="9876502001", preferred_language="gu", blood_group="B+",
             known_conditions="Anaemia", user_id=patient_user.id,
             assigned_asha_worker_id=asha1.id, phc_id=waghai_phc.id),
        dict(name="Kantibhai Vasava", age=52, sex="M", village="Waghai", district="The Dangs",
             phone="9876502002", preferred_language="gu", blood_group="O+",
             known_conditions="Hypertension, Diabetes",
             assigned_asha_worker_id=asha1.id, phc_id=waghai_phc.id),
        dict(name="Sunita Gamit", age=28, sex="F", village="Subir", district="The Dangs",
             phone="9876502003", preferred_language="gu", blood_group="A+",
             known_conditions="None",
             assigned_asha_worker_id=asha1.id, phc_id=waghai_phc.id),
        dict(name="Bhagvanbhai Tadvi", age=65, sex="M", village="Subir", district="The Dangs",
             phone="9876502004", preferred_language="gu", blood_group="AB+",
             known_conditions="Asthma, Arthritis",
             assigned_asha_worker_id=asha1.id, phc_id=waghai_phc.id),
        dict(name="Urmila Patel", age=22, sex="F", village="Ahwa", district="The Dangs",
             phone="9876502005", preferred_language="gu", blood_group="O-",
             known_conditions="Thalassemia minor",
             assigned_asha_worker_id=asha1.id, phc_id=waghai_phc.id),
        dict(name="Pravin Chaudhari", age=40, sex="M", village="Waghai", district="The Dangs",
             phone="9876502006", preferred_language="en", blood_group="B-",
             known_conditions="None",
             assigned_asha_worker_id=asha1.id, phc_id=waghai_phc.id),
        dict(name="Sushilaben Rathod", age=58, sex="F", village="Waghai", district="The Dangs",
             phone="9876502007", preferred_language="gu", blood_group="A-",
             known_conditions="Diabetes",
             assigned_asha_worker_id=asha1.id, phc_id=waghai_phc.id),
        # Narmada / Rajpipla
        dict(name="Dinesh Vasava", age=31, sex="M", village="Rajpipla", district="Narmada",
             phone="9876502008", preferred_language="gu", blood_group="B+",
             known_conditions="None",
             assigned_asha_worker_id=asha2.id, phc_id=nandod_phc.id),
        dict(name="Kokilaben Baria", age=45, sex="F", village="Nandod", district="Narmada",
             phone="9876502009", preferred_language="gu", blood_group="O+",
             known_conditions="Hypertension",
             assigned_asha_worker_id=asha2.id, phc_id=nandod_phc.id),
        dict(name="Rajendra Maida", age=19, sex="M", village="Garudeshwar", district="Narmada",
             phone="9876502010", preferred_language="en", blood_group="A+",
             known_conditions="None",
             assigned_asha_worker_id=asha2.id, phc_id=nandod_phc.id),
        dict(name="Hemlata Solanki", age=38, sex="F", village="Rajpipla", district="Narmada",
             phone="9876502011", preferred_language="gu", blood_group="AB-",
             known_conditions="Hypothyroidism",
             assigned_asha_worker_id=asha2.id, phc_id=nandod_phc.id),
        dict(name="Amrish Parmar", age=60, sex="M", village="Nandod", district="Narmada",
             phone="9876502012", preferred_language="gu", blood_group="B+",
             known_conditions="Diabetes, COPD",
             assigned_asha_worker_id=asha2.id, phc_id=nandod_phc.id),
        dict(name="Geeta Rathva", age=25, sex="F", village="Garudeshwar", district="Narmada",
             phone="9876502013", preferred_language="gu", blood_group="O+",
             known_conditions="None",
             assigned_asha_worker_id=asha2.id, phc_id=nandod_phc.id),
        # Chhota Udepur / Bodeli
        dict(name="Vijaybhai Bhuriya", age=47, sex="M", village="Bodeli", district="Chhota Udepur",
             phone="9876502014", preferred_language="gu", blood_group="O+",
             known_conditions="Diabetes",
             assigned_asha_worker_id=asha3.id, phc_id=chhota_udepur_phc.id),
        dict(name="Shantaben Gamit", age=55, sex="F", village="Kawant", district="Chhota Udepur",
             phone="9876502015", preferred_language="gu", blood_group="A+",
             known_conditions="Osteoporosis",
             assigned_asha_worker_id=asha3.id, phc_id=chhota_udepur_phc.id),
        dict(name="Nilesh Tadvi", age=15, sex="M", village="Bodeli", district="Chhota Udepur",
             phone="9876502016", preferred_language="gu", blood_group="B+",
             known_conditions="None",
             assigned_asha_worker_id=asha3.id, phc_id=chhota_udepur_phc.id),
        dict(name="Parvati Vasava", age=32, sex="F", village="Jetpur Pavi", district="Chhota Udepur",
             phone="9876502017", preferred_language="gu", blood_group="O-",
             known_conditions="Anaemia, Pregnancy",
             assigned_asha_worker_id=asha3.id, phc_id=chhota_udepur_phc.id),
        dict(name="Bhavesh Katara", age=29, sex="M", village="Kawant", district="Chhota Udepur",
             phone="9876502018", preferred_language="en", blood_group="AB+",
             known_conditions="None",
             assigned_asha_worker_id=asha3.id, phc_id=chhota_udepur_phc.id),
        dict(name="Sarla Bhen", age=70, sex="F", village="Bodeli", district="Chhota Udepur",
             phone="9876502019", preferred_language="gu", blood_group="A-",
             known_conditions="Heart disease, Diabetes, Hypertension",
             assigned_asha_worker_id=asha3.id, phc_id=chhota_udepur_phc.id),
        dict(name="Mahesh Bariya", age=42, sex="M", village="Jetpur Pavi", district="Chhota Udepur",
             phone="9876502020", preferred_language="gu", blood_group="B+",
             known_conditions="None",
             assigned_asha_worker_id=asha3.id, phc_id=chhota_udepur_phc.id),
    ]
    patients = [Patient(**p) for p in patients_data]
    db.add_all(patients)
    db.flush()

    # ──────────────────────────────────────────
    # Medicines
    # ──────────────────────────────────────────
    medicines_data = [
        dict(name="Paracetamol 500mg", generic_name="Paracetamol", category="Analgesic/Antipyretic", unit="tablets", description="For fever and mild-to-moderate pain"),
        dict(name="Amoxicillin 500mg", generic_name="Amoxicillin", category="Antibiotic", unit="capsules", description="Broad-spectrum antibiotic"),
        dict(name="ORS Sachets", generic_name="Oral Rehydration Salts", category="Rehydration", unit="sachets", description="For diarrhoea and dehydration"),
        dict(name="Iron + Folic Acid Tablets", generic_name="Ferrous Sulfate + Folic Acid", category="Nutritional Supplement", unit="tablets", description="For anaemia prevention and treatment"),
        dict(name="Vitamin D3 60000 IU", generic_name="Cholecalciferol", category="Nutritional Supplement", unit="capsules", description="Vitamin D deficiency treatment"),
        dict(name="Metformin 500mg", generic_name="Metformin", category="Antidiabetic", unit="tablets", description="For Type 2 diabetes management"),
        dict(name="Amlodipine 5mg", generic_name="Amlodipine", category="Antihypertensive", unit="tablets", description="For hypertension and angina"),
        dict(name="Omeprazole 20mg", generic_name="Omeprazole", category="PPI / Antacid", unit="capsules", description="For gastric acid reduction"),
        dict(name="Cetirizine 10mg", generic_name="Cetirizine", category="Antihistamine", unit="tablets", description="For allergy and urticaria"),
        dict(name="Albendazole 400mg", generic_name="Albendazole", category="Anthelmintic", unit="tablets", description="For intestinal worm infections"),
        dict(name="Zinc Sulfate 20mg", generic_name="Zinc", category="Nutritional Supplement", unit="tablets", description="For diarrhoea treatment in children"),
        dict(name="Folic Acid 5mg", generic_name="Folic Acid", category="Nutritional Supplement", unit="tablets", description="For pregnancy and anaemia"),
        dict(name="Cotrimoxazole 480mg", generic_name="Sulfamethoxazole + Trimethoprim", category="Antibiotic", unit="tablets", description="For UTI and respiratory infections"),
        dict(name="Chloroquine 250mg", generic_name="Chloroquine Phosphate", category="Antimalarial", unit="tablets", description="For malaria treatment and prophylaxis"),
        dict(name="Salbutamol Inhaler 100mcg", generic_name="Salbutamol", category="Bronchodilator", unit="inhalers", description="For asthma and COPD relief"),
    ]
    medicines = [Medicine(**m) for m in medicines_data]
    db.add_all(medicines)
    db.flush()

    # Medicine stock — some LOW/OUT for alerts
    stock_entries = [
        # Waghai PHC
        dict(medicine_id=medicines[0].id, phc_id=waghai_phc.id, available_quantity=250, minimum_threshold=50,
             expiry_date=date(2026, 6, 30)),
        dict(medicine_id=medicines[1].id, phc_id=waghai_phc.id, available_quantity=15, minimum_threshold=30,
             expiry_date=date(2025, 12, 31)),   # LOW
        dict(medicine_id=medicines[2].id, phc_id=waghai_phc.id, available_quantity=0, minimum_threshold=20,
             expiry_date=date(2026, 3, 31)),    # OUT
        dict(medicine_id=medicines[3].id, phc_id=waghai_phc.id, available_quantity=180, minimum_threshold=50,
             expiry_date=date(2026, 9, 30)),
        dict(medicine_id=medicines[4].id, phc_id=waghai_phc.id, available_quantity=8, minimum_threshold=20,
             expiry_date=date(2025, 11, 30)),   # LOW
        dict(medicine_id=medicines[5].id, phc_id=waghai_phc.id, available_quantity=120, minimum_threshold=30,
             expiry_date=date(2026, 6, 30)),
        dict(medicine_id=medicines[6].id, phc_id=waghai_phc.id, available_quantity=95, minimum_threshold=30,
             expiry_date=date(2026, 8, 31)),
        dict(medicine_id=medicines[7].id, phc_id=waghai_phc.id, available_quantity=70, minimum_threshold=30,
             expiry_date=date(2026, 4, 30)),
        dict(medicine_id=medicines[8].id, phc_id=waghai_phc.id, available_quantity=0, minimum_threshold=20,
             expiry_date=date(2025, 10, 31)),   # OUT
        dict(medicine_id=medicines[9].id, phc_id=waghai_phc.id, available_quantity=300, minimum_threshold=50,
             expiry_date=date(2027, 1, 31)),
        dict(medicine_id=medicines[10].id, phc_id=waghai_phc.id, available_quantity=200, minimum_threshold=50,
             expiry_date=date(2026, 12, 31)),
        dict(medicine_id=medicines[11].id, phc_id=waghai_phc.id, available_quantity=12, minimum_threshold=30,
             expiry_date=date(2026, 5, 31)),    # LOW
        dict(medicine_id=medicines[12].id, phc_id=waghai_phc.id, available_quantity=60, minimum_threshold=20,
             expiry_date=date(2026, 7, 31)),
        dict(medicine_id=medicines[13].id, phc_id=waghai_phc.id, available_quantity=50, minimum_threshold=20,
             expiry_date=date(2026, 2, 28)),
        dict(medicine_id=medicines[14].id, phc_id=waghai_phc.id, available_quantity=5, minimum_threshold=10,
             expiry_date=date(2026, 1, 31)),    # LOW
        # Nandod PHC
        dict(medicine_id=medicines[0].id, phc_id=nandod_phc.id, available_quantity=310, minimum_threshold=50,
             expiry_date=date(2026, 7, 31)),
        dict(medicine_id=medicines[1].id, phc_id=nandod_phc.id, available_quantity=0, minimum_threshold=30,
             expiry_date=date(2026, 1, 31)),    # OUT
        dict(medicine_id=medicines[5].id, phc_id=nandod_phc.id, available_quantity=88, minimum_threshold=30,
             expiry_date=date(2026, 6, 30)),
        dict(medicine_id=medicines[6].id, phc_id=nandod_phc.id, available_quantity=22, minimum_threshold=30,
             expiry_date=date(2026, 8, 31)),    # LOW
        dict(medicine_id=medicines[13].id, phc_id=nandod_phc.id, available_quantity=40, minimum_threshold=20,
             expiry_date=date(2026, 2, 28)),
        # Chhota Udepur PHC
        dict(medicine_id=medicines[0].id, phc_id=chhota_udepur_phc.id, available_quantity=190, minimum_threshold=50,
             expiry_date=date(2026, 5, 31)),
        dict(medicine_id=medicines[2].id, phc_id=chhota_udepur_phc.id, available_quantity=60, minimum_threshold=20,
             expiry_date=date(2026, 3, 31)),
        dict(medicine_id=medicines[3].id, phc_id=chhota_udepur_phc.id, available_quantity=10, minimum_threshold=50,
             expiry_date=date(2025, 12, 31)),   # LOW
        dict(medicine_id=medicines[9].id, phc_id=chhota_udepur_phc.id, available_quantity=250, minimum_threshold=50,
             expiry_date=date(2027, 1, 31)),
    ]
    stock_objs = [MedicineStock(**s) for s in stock_entries]
    db.add_all(stock_objs)
    db.flush()

    # ──────────────────────────────────────────
    # Triage Sessions (10 past sessions)
    # ──────────────────────────────────────────
    triage_sessions = [
        TriageSession(
            patient_id=patients[0].id,  # Ramila Bhen
            raw_input="I have been having headache and fever for 2 days. Also feeling very weak and tired.",
            input_language="en",
            extracted_symptoms=["headache", "fever", "weakness", "fatigue"],
            duration_description="2 days",
            severity=SeverityLevel.YELLOW,
            severity_score=45,
            reasoning_summary="Fever with headache and weakness for 2 days. Could be viral fever or early dengue. Monitor closely.",
            recommended_action="Visit nearest PHC for blood test. Rest and hydration advised. Return if fever exceeds 104°F.",
            requires_doctor=True,
            requires_emergency=False,
            ai_explanation="Symptoms suggest possible viral fever. Severity is moderate (YELLOW). A doctor visit is recommended within 24 hours.",
            created_at=_days_ago(10),
            created_by_id=asha_user1.id,
        ),
        TriageSession(
            patient_id=patients[1].id,  # Kantibhai
            raw_input="Chest pain, difficulty breathing, left arm pain since morning. Sweating a lot.",
            input_language="en",
            extracted_symptoms=["chest pain", "dyspnea", "left arm pain", "diaphoresis"],
            duration_description="since morning",
            severity=SeverityLevel.RED,
            severity_score=95,
            reasoning_summary="Classic symptoms of acute myocardial infarction (heart attack). EMERGENCY.",
            recommended_action="Call 108 IMMEDIATELY. Do not give anything by mouth. Keep patient calm and still. Rush to nearest hospital with cardiac care.",
            requires_doctor=True,
            requires_emergency=True,
            ai_explanation="RED ALERT: Symptoms strongly indicate cardiac emergency. Immediate hospitalization required. Every minute counts.",
            created_at=_days_ago(5),
            created_by_id=asha_user1.id,
        ),
        TriageSession(
            patient_id=patients[2].id,  # Sunita
            raw_input="Cough for 1 week, mild fever, runny nose. No chest pain.",
            input_language="en",
            extracted_symptoms=["cough", "mild fever", "rhinorrhea"],
            duration_description="1 week",
            severity=SeverityLevel.GREEN,
            severity_score=20,
            reasoning_summary="Common cold symptoms. Low risk. Self-care measures recommended.",
            recommended_action="Rest, hydration, warm fluids. Paracetamol for fever. Visit PHC if symptoms worsen after 3 days.",
            requires_doctor=False,
            requires_emergency=False,
            ai_explanation="GREEN: Common upper respiratory infection. Home management is appropriate.",
            created_at=_days_ago(7),
            created_by_id=asha_user1.id,
        ),
        TriageSession(
            patient_id=patients[3].id,  # Bhagvanbhai — asthma
            raw_input="Mara ne shvas leva ma taklif che, ghargharahat che, kal raat se. Inhaler lido pan aram nathi.",
            input_language="gu",
            extracted_symptoms=["dyspnea", "wheezing", "inhaler not relieving"],
            duration_description="since last night",
            severity=SeverityLevel.ORANGE,
            severity_score=72,
            reasoning_summary="Acute asthma exacerbation not responding to bronchodilator. Moderate-severe severity.",
            recommended_action="Immediate nebulization at PHC. May need systemic steroids. Monitor oxygen saturation. If SpO2 < 92% go to emergency.",
            requires_doctor=True,
            requires_emergency=False,
            ai_explanation="ORANGE: Asthma not controlled by inhaler. Urgent PHC visit within 2 hours required.",
            created_at=_days_ago(3),
            created_by_id=asha_user1.id,
        ),
        TriageSession(
            patient_id=patients[7].id,  # Dinesh Vasava
            raw_input="Diarrhea 5-6 times today, stomach cramps, feeling dizzy.",
            input_language="en",
            extracted_symptoms=["diarrhea", "abdominal cramps", "dizziness"],
            duration_description="1 day",
            severity=SeverityLevel.YELLOW,
            severity_score=50,
            reasoning_summary="Acute gastroenteritis with signs of early dehydration. Oral rehydration needed urgently.",
            recommended_action="Start ORS immediately. Avoid solid food for 4-6 hours. Visit PHC if no improvement in 6 hours or signs of severe dehydration.",
            requires_doctor=True,
            requires_emergency=False,
            ai_explanation="YELLOW: Significant fluid loss with dizziness. ORS essential. Doctor review if not improving.",
            created_at=_days_ago(14),
            created_by_id=asha_user2.id,
        ),
        TriageSession(
            patient_id=patients[8].id,  # Kokilaben — hypertension
            raw_input="Blood pressure reading 180/110. Severe headache and blurred vision for past 2 hours.",
            input_language="en",
            extracted_symptoms=["hypertensive crisis", "severe headache", "blurred vision"],
            duration_description="2 hours",
            severity=SeverityLevel.ORANGE,
            severity_score=78,
            reasoning_summary="Hypertensive urgency. BP 180/110 with end-organ symptoms (headache, visual changes).",
            recommended_action="Immediate PHC visit. Do NOT abruptly stop medications. Quiet environment. Oral antihypertensive as prescribed.",
            requires_doctor=True,
            requires_emergency=False,
            ai_explanation="ORANGE: Hypertensive urgency requiring same-day medical assessment.",
            created_at=_days_ago(8),
            created_by_id=asha_user2.id,
        ),
        TriageSession(
            patient_id=patients[13].id,  # Vijaybhai — diabetes
            raw_input="Sugar level 320 fasting. Excessive thirst, frequent urination, tired.",
            input_language="en",
            extracted_symptoms=["hyperglycemia", "polydipsia", "polyuria", "fatigue"],
            duration_description="3 days",
            severity=SeverityLevel.ORANGE,
            severity_score=68,
            reasoning_summary="Poorly controlled diabetes with blood glucose 320 mg/dL. Risk of DKA.",
            recommended_action="PHC visit today. Avoid carbohydrate-rich food. Hydrate well. Doctor to review medication dose.",
            requires_doctor=True,
            requires_emergency=False,
            ai_explanation="ORANGE: Dangerously high blood sugar. Requires same-day medical review to prevent diabetic ketoacidosis.",
            created_at=_days_ago(6),
            created_by_id=asha_user3.id,
        ),
        TriageSession(
            patient_id=patients[16].id,  # Parvati — pregnant
            raw_input="9 months pregnant. Severe abdominal pain since 1 hour, bleeding.",
            input_language="en",
            extracted_symptoms=["third trimester abdominal pain", "vaginal bleeding"],
            duration_description="1 hour",
            severity=SeverityLevel.RED,
            severity_score=90,
            reasoning_summary="Late pregnancy with acute abdominal pain and bleeding — possible placental abruption or labor complication.",
            recommended_action="CALL 108 IMMEDIATELY. Do not delay. Lie on left side. Do not eat or drink.",
            requires_doctor=True,
            requires_emergency=True,
            ai_explanation="RED ALERT: Obstetric emergency. Needs immediate hospitalization.",
            created_at=_days_ago(2),
            created_by_id=asha_user3.id,
        ),
        TriageSession(
            patient_id=patients[4].id,  # Urmila — thalassemia
            raw_input="Extreme fatigue, pale skin, dizziness when standing up.",
            input_language="en",
            extracted_symptoms=["extreme fatigue", "pallor", "orthostatic dizziness"],
            duration_description="5 days",
            severity=SeverityLevel.YELLOW,
            severity_score=55,
            reasoning_summary="Possible anaemia flare in known thalassemia patient. Needs Hb check.",
            recommended_action="Visit PHC for Hb/CBC test. Iron and folic acid review. Rest. Increase iron-rich food intake.",
            requires_doctor=True,
            requires_emergency=False,
            ai_explanation="YELLOW: Anaemia symptoms requiring blood test and doctor consultation within 24 hours.",
            created_at=_days_ago(4),
            created_by_id=asha_user1.id,
        ),
        TriageSession(
            patient_id=patients[9].id,  # Rajendra — young male
            raw_input="Skin rash on arms and legs, itching, small red bumps. Started 2 days ago.",
            input_language="en",
            extracted_symptoms=["skin rash", "pruritus", "erythematous papules"],
            duration_description="2 days",
            severity=SeverityLevel.GREEN,
            severity_score=15,
            reasoning_summary="Likely allergic dermatitis or insect bite reaction. Low risk.",
            recommended_action="Antihistamine (Cetirizine) once daily. Avoid scratching. Visit PHC if rash spreads or fever develops.",
            requires_doctor=False,
            requires_emergency=False,
            ai_explanation="GREEN: Allergic skin reaction. Home management with antihistamine is appropriate.",
            created_at=_days_ago(9),
            created_by_id=asha_user2.id,
        ),
    ]
    db.add_all(triage_sessions)
    db.flush()

    # ──────────────────────────────────────────
    # Appointments (8 appointments)
    # ──────────────────────────────────────────
    appointments = [
        Appointment(patient_id=patients[0].id, doctor_id=doctors[0].id,
                    triage_session_id=triage_sessions[0].id,
                    scheduled_date=_date_str(-8), scheduled_time="10:00",
                    duration_minutes=15, status=AppointmentStatus.COMPLETED,
                    consultation_type=ConsultationType.IN_PERSON,
                    notes="Fever resolved. Viral fever confirmed. Prescribed paracetamol."),
        Appointment(patient_id=patients[1].id, doctor_id=doctors[2].id,
                    triage_session_id=triage_sessions[1].id,
                    scheduled_date=_date_str(-4), scheduled_time="09:30",
                    duration_minutes=30, status=AppointmentStatus.COMPLETED,
                    consultation_type=ConsultationType.IN_PERSON,
                    notes="Post-cardiac event follow-up. Referred to district hospital."),
        Appointment(patient_id=patients[3].id, doctor_id=doctors[0].id,
                    triage_session_id=triage_sessions[3].id,
                    scheduled_date=_date_str(-2), scheduled_time="11:00",
                    duration_minutes=20, status=AppointmentStatus.COMPLETED,
                    consultation_type=ConsultationType.IN_PERSON,
                    notes="Asthma exacerbation treated. Salbutamol nebulization given."),
        Appointment(patient_id=patients[7].id, doctor_id=doctors[2].id,
                    triage_session_id=triage_sessions[4].id,
                    scheduled_date=_date_str(-13), scheduled_time="14:00",
                    duration_minutes=15, status=AppointmentStatus.COMPLETED,
                    consultation_type=ConsultationType.IN_PERSON,
                    notes="Gastroenteritis. ORS started. Recovered well."),
        Appointment(patient_id=patients[8].id, doctor_id=doctors[2].id,
                    triage_session_id=triage_sessions[5].id,
                    scheduled_date=_date_str(-7), scheduled_time="10:30",
                    duration_minutes=20, status=AppointmentStatus.COMPLETED,
                    consultation_type=ConsultationType.IN_PERSON,
                    notes="BP controlled with oral antihypertensive. Regular monitoring advised."),
        Appointment(patient_id=patients[13].id, doctor_id=doctors[0].id,
                    triage_session_id=triage_sessions[6].id,
                    scheduled_date=_date_str(2), scheduled_time="09:00",
                    duration_minutes=20, status=AppointmentStatus.SCHEDULED,
                    consultation_type=ConsultationType.IN_PERSON,
                    notes="Review blood glucose and medication."),
        Appointment(patient_id=patients[4].id, doctor_id=doctors[0].id,
                    triage_session_id=triage_sessions[8].id,
                    scheduled_date=_date_str(1), scheduled_time="11:30",
                    duration_minutes=15, status=AppointmentStatus.SCHEDULED,
                    consultation_type=ConsultationType.IN_PERSON,
                    notes="Anaemia review and CBC test."),
        Appointment(patient_id=patients[9].id, doctor_id=doctors[3].id,
                    triage_session_id=triage_sessions[9].id,
                    scheduled_date=_date_str(3), scheduled_time="15:00",
                    duration_minutes=15, status=AppointmentStatus.SCHEDULED,
                    consultation_type=ConsultationType.IN_PERSON,
                    notes="Skin rash evaluation by dermatologist."),
    ]
    db.add_all(appointments)
    db.flush()

    # ──────────────────────────────────────────
    # Follow-Ups (10 follow-ups)
    # ──────────────────────────────────────────
    followups = [
        FollowUp(patient_id=patients[0].id, triage_session_id=triage_sessions[0].id,
                 assigned_asha_id=asha1.id, reason="Post-fever recovery check",
                 scheduled_date=_date_str(-5), priority=FollowUpPriority.MEDIUM,
                 status=FollowUpStatus.COMPLETED, notes="Patient fully recovered. No further action needed."),
        FollowUp(patient_id=patients[1].id, triage_session_id=triage_sessions[1].id,
                 assigned_asha_id=asha1.id, reason="Cardiac event follow-up — daily BP monitoring",
                 scheduled_date=_date_str(1), priority=FollowUpPriority.URGENT,
                 status=FollowUpStatus.PENDING, notes="Check BP twice daily, ensure medications taken."),
        FollowUp(patient_id=patients[3].id, triage_session_id=triage_sessions[3].id,
                 assigned_asha_id=asha1.id, reason="Asthma follow-up — inhaler technique and compliance",
                 scheduled_date=_date_str(0), priority=FollowUpPriority.HIGH,
                 status=FollowUpStatus.PENDING, notes="Verify patient is using inhaler correctly."),
        FollowUp(patient_id=patients[7].id, triage_session_id=triage_sessions[4].id,
                 assigned_asha_id=asha2.id, reason="Post-gastroenteritis hydration check",
                 scheduled_date=_date_str(-10), priority=FollowUpPriority.LOW,
                 status=FollowUpStatus.COMPLETED, notes="Patient hydrated. Diet normal. Discharged."),
        FollowUp(patient_id=patients[8].id, triage_session_id=triage_sessions[5].id,
                 assigned_asha_id=asha2.id, reason="BP monitoring and medication compliance",
                 scheduled_date=_date_str(-3), priority=FollowUpPriority.HIGH,
                 status=FollowUpStatus.MISSED, notes="Patient was not available at scheduled time."),
        FollowUp(patient_id=patients[8].id, triage_session_id=triage_sessions[5].id,
                 assigned_asha_id=asha2.id, reason="Rescheduled BP follow-up",
                 scheduled_date=_date_str(2), priority=FollowUpPriority.HIGH,
                 status=FollowUpStatus.RESCHEDULED, notes="Rescheduled from earlier missed visit."),
        FollowUp(patient_id=patients[13].id, triage_session_id=triage_sessions[6].id,
                 assigned_asha_id=asha3.id, reason="Diabetes medication adherence check",
                 scheduled_date=_date_str(1), priority=FollowUpPriority.HIGH,
                 status=FollowUpStatus.PENDING, notes="Check if patient has started adjusted Metformin dose."),
        FollowUp(patient_id=patients[4].id, triage_session_id=triage_sessions[8].id,
                 assigned_asha_id=asha1.id, reason="Anaemia treatment follow-up",
                 scheduled_date=_date_str(0), priority=FollowUpPriority.MEDIUM,
                 status=FollowUpStatus.PENDING, notes="Confirm iron tablet compliance."),
        FollowUp(patient_id=patients[16].id, triage_session_id=triage_sessions[7].id,
                 assigned_asha_id=asha3.id, reason="Post-obstetric emergency follow-up",
                 scheduled_date=_date_str(5), priority=FollowUpPriority.URGENT,
                 status=FollowUpStatus.PENDING, notes="Verify mother and baby status post-hospitalization."),
        FollowUp(patient_id=patients[5].id, triage_session_id=None,
                 assigned_asha_id=asha1.id, reason="Routine health check",
                 scheduled_date=_date_str(7), priority=FollowUpPriority.LOW,
                 status=FollowUpStatus.PENDING, notes="Annual wellness visit."),
    ]
    db.add_all(followups)
    db.flush()

    # ──────────────────────────────────────────
    # Notifications
    # ──────────────────────────────────────────
    notifications = [
        # Admin
        Notification(user_id=admin_user.id, title="System Seeded",
                     message="Demo data has been successfully loaded into SwasthyaSetu AI.",
                     type="SUCCESS", is_read=False),
        Notification(user_id=admin_user.id, title="Medicine Stock Alert",
                     message="3 medicines are OUT OF STOCK at Waghai PHC: ORS Sachets, Cetirizine.",
                     type="WARNING", is_read=False),
        # PHC Staff
        Notification(user_id=phc_user.id, title="Low Stock Alert — Waghai PHC",
                     message="Amoxicillin 500mg is running LOW (15 units remaining, threshold: 30).",
                     type="ALERT", is_read=False),
        Notification(user_id=phc_user.id, title="Upcoming Appointments",
                     message="3 appointments scheduled for tomorrow. Please confirm patient availability.",
                     type="INFO", is_read=True),
        # ASHA Worker
        Notification(user_id=asha_user1.id, title="🚨 Emergency Triage — Kantibhai Vasava",
                     message="RED alert triage for Kantibhai Vasava. Cardiac emergency symptoms reported. Please follow up.",
                     type="ALERT", is_read=False),
        Notification(user_id=asha_user1.id, title="Follow-Up Due Today",
                     message="Bhagvanbhai Tadvi asthma follow-up is due today. Please visit.",
                     type="INFO", is_read=False),
        Notification(user_id=asha_user1.id, title="Follow-Up Due Today",
                     message="Urmila Patel anaemia follow-up is due today. Please confirm iron tablet compliance.",
                     type="INFO", is_read=False),
        # ASHA 3
        Notification(user_id=asha_user3.id, title="🚨 Emergency Triage — Parvati Vasava",
                     message="RED alert: Obstetric emergency for Parvati Vasava. 108 called. Please follow up.",
                     type="ALERT", is_read=False),
        Notification(user_id=asha_user3.id, title="Urgent Follow-Up Scheduled",
                     message="Post-obstetric emergency follow-up for Parvati Vasava on " + _date_str(5),
                     type="WARNING", is_read=False),
        # Patient
        Notification(user_id=patient_user.id, title="Appointment Confirmed",
                     message="Your appointment with Dr. Priya Shah is confirmed for " + _date_str(-8),
                     type="SUCCESS", is_read=True),
        Notification(user_id=patient_user.id, title="Follow-Up Reminder",
                     message="You have a follow-up visit scheduled. Please be available.",
                     type="INFO", is_read=False),
    ]
    db.add_all(notifications)
    db.commit()
    print("Seeding complete! Demo accounts ready.")
    print("   patient@demo.com / Demo@1234")
    print("   asha@demo.com    / Demo@1234")
    print("   phc@demo.com     / Demo@1234")
    print("   admin@demo.com   / Demo@1234")

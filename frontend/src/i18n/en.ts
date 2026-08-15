const en = {
  // Nav
  'nav.brand': 'SwasthyaSetu AI',
  'nav.logout': 'Logout',
  'nav.notifications': 'Notifications',
  'nav.profile': 'Profile',

  // Landing
  'landing.hero_title': 'SwasthyaSetu AI',
  'landing.hero_subtitle': 'AI-powered health triage for rural Gujarat. Speak your symptoms in your language and get instant health guidance.',
  'landing.start_check': 'Start Health Check',
  'landing.speak_symptoms': 'Speak Your Symptoms',
  'landing.feature_voice': 'Voice Triage',
  'landing.feature_voice_desc': 'Describe symptoms in Gujarati or English using your voice',
  'landing.feature_consult': 'Teleconsultation',
  'landing.feature_consult_desc': 'Connect with qualified doctors from your village',
  'landing.feature_support': 'Healthcare Support',
  'landing.feature_support_desc': 'ASHA workers guided by AI insights',
  'landing.feature_followup': 'Follow-up Care',
  'landing.feature_followup_desc': 'Automated reminders and follow-up scheduling',
  'landing.footer': 'SwasthyaSetu AI — Gujarat Hackathon 2026 | IBM Granite Powered',

  // Login
  'login.title': 'Sign In',
  'login.subtitle': 'Enter your credentials to continue',
  'login.email': 'Email Address',
  'login.password': 'Password',
  'login.submit': 'Login',
  'login.demo': 'Demo Accounts',
  'login.quick_login': 'Quick Login',

  // Triage
  'triage.heading': 'How are you feeling today?',
  'triage.placeholder': 'Describe what you are feeling... e.g. I have a headache, fever for 2 days and feel very tired',
  'triage.analyze': 'Analyze Symptoms',
  'triage.recording': 'Listening... speak your symptoms',
  'triage.stop': 'Stop Recording',
  'triage.voice_unavailable': 'Voice input not available in this browser',
  'triage.or': 'OR type your symptoms',
  'triage.example_prefix': 'Example:',
  'triage.processing.1': 'Understanding symptoms...',
  'triage.processing.2': 'Checking warning signs...',
  'triage.processing.3': 'Assessing urgency...',
  'triage.processing.4': 'Preparing recommendation...',

  // Result
  'result.title': 'Triage Assessment',
  'result.symptoms': 'Detected Symptoms',
  'result.severity': 'Severity Level',
  'result.action': 'Recommended Action',
  'result.duration': 'Duration',
  'result.reasoning': 'Why this assessment?',
  'result.disclaimer': 'AI-generated preliminary triage only. This system does not replace a qualified medical professional. Always consult a doctor for medical advice.',
  'result.book': 'Book Teleconsultation',
  'result.save': 'Save Result',
  'result.emergency': 'Go to Emergency',
  'result.back': 'New Health Check',
  'result.doctor_consult': 'Doctor consultation recommended',

  // Emergency
  'emergency.title': '⚠ Urgent Medical Attention Required',
  'emergency.subtitle': 'Your symptoms require immediate medical care',
  'emergency.guidance': 'Please go to the nearest hospital or call emergency services immediately.',
  'emergency.number': '108 — Emergency Ambulance (Free)',
  'emergency.symptoms_detected': 'Symptoms Detected',
  'emergency.disclaimer': 'This is an AI-generated alert. Seek immediate professional medical attention.',
  'emergency.back': 'Back',

  // Dashboard
  'dashboard.welcome': 'Welcome',
  'dashboard.patients': 'Total Patients',
  'dashboard.high_risk': 'High Risk Cases',
  'dashboard.followups': "Today's Follow-ups",
  'dashboard.consultations': 'Pending Consultations',
  'dashboard.new_check': 'New Health Check',
  'dashboard.upcoming_appointments': 'Upcoming Appointments',
  'dashboard.recent_triage': 'Recent Triage Results',
  'dashboard.pending_followups': 'Pending Follow-ups',
  'dashboard.low_stock': 'Low Stock Medicines',
  'dashboard.medicine_alerts': 'Medicine Alerts',
  'dashboard.asha_activity': 'ASHA Worker Activity',

  // Medicine
  'medicine.name': 'Medicine Name',
  'medicine.category': 'Category',
  'medicine.qty': 'Available Qty',
  'medicine.threshold': 'Min Threshold',
  'medicine.status': 'Status',
  'medicine.expiry': 'Expiry Date',
  'medicine.actions': 'Actions',
  'medicine.in_stock': 'In Stock',
  'medicine.low_stock': 'Low Stock',
  'medicine.out_of_stock': 'Out of Stock',
  'medicine.restock': 'Request Restock',
  'medicine.filter_all': 'All',

  // Severity
  'severity.GREEN': 'Mild — Home Care',
  'severity.YELLOW': 'Moderate — Monitor Closely',
  'severity.ORANGE': 'Significant — See Doctor Soon',
  'severity.RED': 'Critical — Emergency',

  // Appointments
  'appointments.title': 'My Appointments',
  'appointments.book': 'Book Appointment',
  'appointments.scheduled': 'Scheduled',
  'appointments.completed': 'Completed',
  'appointments.cancelled': 'Cancelled',
  'appointments.no_show': 'No Show',
  'appointments.select_doctor': 'Select Doctor',
  'appointments.select_slot': 'Select Time Slot',
  'appointments.confirm': 'Confirm Appointment',

  // Follow-ups
  'followups.title': 'Follow-ups',
  'followups.due': 'Due Date',
  'followups.pending': 'Pending',
  'followups.completed': 'Completed',
  'followups.missed': 'Missed',
  'followups.mark_complete': 'Mark Complete',

  // Common
  'common.loading': 'Loading...',
  'common.error': 'Something went wrong. Please try again.',
  'common.save': 'Save',
  'common.cancel': 'Cancel',
  'common.back': 'Back',
  'common.view_all': 'View All',
  'common.no_data': 'No data available',
  'common.search': 'Search...',
  'common.filter': 'Filter',
  'common.refresh': 'Refresh',
} as const

export type TranslationKey = keyof typeof en
export default en

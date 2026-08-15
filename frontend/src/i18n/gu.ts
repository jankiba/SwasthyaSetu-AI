import type { TranslationKey } from './en'

const gu: Record<TranslationKey, string> = {
  // Nav
  'nav.brand': 'સ્વાસ્થ્ય સેતુ AI',
  'nav.logout': 'લોગ આઉટ',
  'nav.notifications': 'સૂચનાઓ',
  'nav.profile': 'પ્રોફાઇલ',

  // Landing
  'landing.hero_title': 'સ્વાસ્થ્ય સેતુ AI',
  'landing.hero_subtitle': 'ગ્રામીણ ગુજરાત માટે AI-સંચાલિત સ્વાસ્થ્ય ટ્રાયેજ. તમારી ભાષામાં લક્ષણો કહો અને તાત્કાલિક સ્વાસ્થ્ય માર્ગદર્શન મેળવો.',
  'landing.start_check': 'સ્વાસ્થ્ય તપાસ શરૂ કરો',
  'landing.speak_symptoms': 'લક્ષણો બોલો',
  'landing.feature_voice': 'વૉઇસ ટ્રાયેજ',
  'landing.feature_voice_desc': 'ગુજરાતી અથવા અંગ્રેજીમાં અવાજ દ્વારા લક્ષણો જણાવો',
  'landing.feature_consult': 'ટેલિ-કન્સલ્ટેશન',
  'landing.feature_consult_desc': 'તમારા ગામથી લાયક ડૉક્ટરો સાથે જોડાઓ',
  'landing.feature_support': 'આરોગ્ય સહાય',
  'landing.feature_support_desc': 'AI આંતરદૃષ્ટિ દ્વારા માર્ગદર્શિત ASHA કર્મચારીઓ',
  'landing.feature_followup': 'ફોલો-અપ કેર',
  'landing.feature_followup_desc': 'સ્વચાલિત રીમાઇન્ડર અને ફોલો-અપ શેડ્યૂલ',
  'landing.footer': 'સ્વાસ્થ્ય સેતુ AI — ગુજરાત હૅકૅથૉન ૨૦૨૬ | IBM Granite સંચાલિત',

  // Login
  'login.title': 'સાઇન ઇન',
  'login.subtitle': 'ચાલુ રાખવા માટે તમારી ઓળખપત્ર દાખલ કરો',
  'login.email': 'ઇ-મેઇલ સરનામું',
  'login.password': 'પાસવર્ડ',
  'login.submit': 'લૉગ ઇન',
  'login.demo': 'ડેમો એકાઉન્ટ',
  'login.quick_login': 'ઝડપી લૉગિન',

  // Triage
  'triage.heading': 'આજે તમે કેવું અનુભવો છો?',
  'triage.placeholder': 'તમે કેવું અનુભવો છો તે જણાવો... દા.ત. મને ૨ દિવસથી માથાનો દુ:ખાવો, તાવ છે અને ખૂબ થાક લાગે છે',
  'triage.analyze': 'લક્ષણો વિશ્લેષણ કરો',
  'triage.recording': 'સાંભળી રહ્યા છીએ... તમારા લક્ષણો બોલો',
  'triage.stop': 'રેકોર્ડિંગ બંધ કરો',
  'triage.voice_unavailable': 'આ બ્રાઉઝરમાં વૉઇસ ઇનપુટ ઉપલબ્ધ નથી',
  'triage.or': 'અથવા તમારા લક્ષણો ટાઇપ કરો',
  'triage.example_prefix': 'ઉદાહરણ:',
  'triage.processing.1': 'લક્ષણો સમજી રહ્યા છીએ...',
  'triage.processing.2': 'ચેતવણી ચિહ્નો તપાસી રહ્યા છીએ...',
  'triage.processing.3': 'તાત્કાલિકતા મૂલ્યાંકન કરી રહ્યા છીએ...',
  'triage.processing.4': 'ભલામણ તૈયાર કરી રહ્યા છીએ...',

  // Result
  'result.title': 'ટ્રાયેજ મૂલ્યાંકન',
  'result.symptoms': 'શોધાયેલ લક્ષણો',
  'result.severity': 'ગંભીરતા સ્તર',
  'result.action': 'ભલામણ કરેલ ક્રિયા',
  'result.duration': 'અવધિ',
  'result.reasoning': 'આ મૂલ્યાંકન શા માટે?',
  'result.disclaimer': 'ફક્ત AI-જનિત પ્રારંભિક ટ્રાયેજ. આ સિસ્ટમ લાયક તબીબી વ્યાવસાયિકને બદલતી નથી. હંમેશા ડૉક્ટરની સલાહ લો.',
  'result.book': 'ટેલિ-કન્સલ્ટેશન બૂક કરો',
  'result.save': 'પરિણામ સાચવો',
  'result.emergency': 'ઇમર્જન્સી પર જાઓ',
  'result.back': 'નવી સ્વાસ્થ્ય તપાસ',
  'result.doctor_consult': 'ડૉક્ટરની સલાહ ભલામણ',

  // Emergency
  'emergency.title': '⚠ તાત્કાલિક તબીબી સહાય જરૂરી',
  'emergency.subtitle': 'તમારા લક્ષણો માટે તાત્કાલિક તબીબી સારવાર જરૂરી છે',
  'emergency.guidance': 'કૃપા કરીને તાત્કાલિક નજીકની હૉસ્પિટલ જાઓ અથવા ઇમર્જન્સી સેવાઓ કૉલ કરો.',
  'emergency.number': '108 — ઇમર્જન્સી એમ્બ્યુલન્સ (મફત)',
  'emergency.symptoms_detected': 'શોધાયેલ લક્ષણો',
  'emergency.disclaimer': 'આ AI-જનિત ચેતવણી છે. તાત્કાલિક વ્યાવસાયિક તબીબી સહાય મેળવો.',
  'emergency.back': 'પાછળ',

  // Dashboard
  'dashboard.welcome': 'સ્વાગત',
  'dashboard.patients': 'કુલ દર્દીઓ',
  'dashboard.high_risk': 'ઉચ્ચ જોખમ કેસ',
  'dashboard.followups': 'આજના ફોલો-અપ',
  'dashboard.consultations': 'પ્રતીક્ષિત પરામર્શ',
  'dashboard.new_check': 'નવી સ્વાસ્થ્ય તપાસ',
  'dashboard.upcoming_appointments': 'આગામી એપોઇન્ટમેન્ટ',
  'dashboard.recent_triage': 'તાજેતરના ટ્રાયેજ પરિણામો',
  'dashboard.pending_followups': 'પ્રતીક્ષિત ફોલો-અપ',
  'dashboard.low_stock': 'ઓછો સ્ટૉક',
  'dashboard.medicine_alerts': 'દવા ચેતવણીઓ',
  'dashboard.asha_activity': 'ASHA કર્મચારી પ્રવૃત્તિ',

  // Medicine
  'medicine.name': 'દવાનું નામ',
  'medicine.category': 'વર્ગ',
  'medicine.qty': 'ઉપલબ્ધ જથ્થો',
  'medicine.threshold': 'ન્યૂનતમ મર્યાદા',
  'medicine.status': 'સ્થિતિ',
  'medicine.expiry': 'સમાપ્તિ તારીખ',
  'medicine.actions': 'ક્રિયાઓ',
  'medicine.in_stock': 'સ્ટૉકમાં',
  'medicine.low_stock': 'ઓછો સ્ટૉક',
  'medicine.out_of_stock': 'સ્ટૉક ખૂટ્યો',
  'medicine.restock': 'ફરીથી સ્ટૉક વિનંતી',
  'medicine.filter_all': 'બધા',

  // Severity
  'severity.GREEN': 'હળવું — ઘરે સારવાર',
  'severity.YELLOW': 'મધ્યમ — નજીકથી નિગરાની',
  'severity.ORANGE': 'નોંધપાત્ર — જલ્દી ડૉક્ટર જુઓ',
  'severity.RED': 'ગંભીર — ઇમર્જન્સી',

  // Appointments
  'appointments.title': 'મારી એપોઇન્ટમેન્ટ',
  'appointments.book': 'એપોઇન્ટમેન્ટ બૂક કરો',
  'appointments.scheduled': 'સુનિશ્ચિત',
  'appointments.completed': 'પૂર્ણ',
  'appointments.cancelled': 'રદ',
  'appointments.no_show': 'ગેરહાજર',
  'appointments.select_doctor': 'ડૉક્ટર પસંદ કરો',
  'appointments.select_slot': 'સમય સ્લૉટ પસંદ કરો',
  'appointments.confirm': 'એપોઇન્ટમેન્ટ કન્ફર્મ કરો',

  // Follow-ups
  'followups.title': 'ફોલો-અપ',
  'followups.due': 'નિયત તારીખ',
  'followups.pending': 'પ્રતીક્ષિત',
  'followups.completed': 'પૂર્ણ',
  'followups.missed': 'ચૂકી ગયા',
  'followups.mark_complete': 'પૂર્ણ તરીકે ચિહ્નિત કરો',

  // Common
  'common.loading': 'લોડ થઈ રહ્યું છે...',
  'common.error': 'કંઈક ખોટું થયું. કૃપા કરીને ફરી પ્રયત્ન કરો.',
  'common.save': 'સાચવો',
  'common.cancel': 'રદ કરો',
  'common.back': 'પાછળ',
  'common.view_all': 'બધા જુઓ',
  'common.no_data': 'ડેટા ઉપલબ્ધ નથી',
  'common.search': 'શોધો...',
  'common.filter': 'ફિલ્ટર',
  'common.refresh': 'રિફ્રેશ',
}

export default gu

// Metadata for all 25 modular SaaS features grouped into the 4 R&D packaging tiers.
export const MODULE_TIERS = [
  {
    id: 'core',
    name: 'Tier 1 — Core Platform',
    badge: 'Always On',
    description: 'Essential institutional operations for CBSE, ICSE, State, IB & Cambridge schools.',
    alwaysOn: true,
  },
  {
    id: 'ops',
    name: 'Tier 2 — Campus Operations Pack',
    badge: 'Toggleable Add-on',
    description: 'Fleet GPS, hostel, library, inventory, gatepass security & HR payroll.',
    alwaysOn: false,
  },
  {
    id: 'pedagogy',
    name: 'Tier 3 — Pedagogy & Holistic Growth',
    badge: 'Toggleable Add-on',
    description: 'LMS, digital portfolios, sports metrics, coaching & student leadership.',
    alwaysOn: false,
  },
  {
    id: 'ai_voice',
    name: 'Tier 4 — Smart AI & Voice Pack',
    badge: 'Signature Tier',
    description: 'Protected voice/chat, multilingual TTS, emergency leave, early-warning & AI.',
    alwaysOn: false,
  },
];

export const MODULES = [
  // Tier 1 — Core Platform (Always On) [8 Modules]
  { key: 'tenant_settings', name: 'Tenant & Board Config', tier: 'core', icon: 'Settings', route: '/modules/tenant_settings', summary: 'Multi-tenant school profile, board rules (CBSE/ICSE/IB) & pack toggles' },
  { key: 'admissions', name: 'Admissions & Enquiry CRM', tier: 'core', icon: 'UserPlus', route: '/modules/admissions', summary: 'Lead funnel, entrance assessments & automated admission conversion' },
  { key: 'student_lifecycle', name: 'Student Lifecycle & TC', tier: 'core', icon: 'GraduationCap', route: '/modules/student_lifecycle', summary: 'Student profiles, ID cards, bonafide & single-click TC clearance' },
  { key: 'attendance', name: 'Multi-Mode Attendance', tier: 'core', icon: 'CalendarCheck', route: '/modules/attendance', summary: 'Class, biometric & offline-first attendance with instant alerts' },
  { key: 'fees', name: 'Fee Management & UPI', tier: 'core', icon: 'IndianRupee', route: '/modules/fees', summary: 'Term invoicing, UPI/QR instant receipts, concessions & defaulters' },
  { key: 'exams', name: 'Exams & Report Cards', tier: 'core', icon: 'FileSpreadsheet', route: '/modules/exams', summary: 'Board-aligned grading, marks entry & digitally signed report cards' },
  { key: 'timetable', name: 'Timetable & Substitution', tier: 'core', icon: 'Clock', route: '/modules/timetable', summary: 'Master schedules, period allocation & automated teacher substitution' },
  { key: 'notices', name: 'Omnichannel Notices', tier: 'core', icon: 'Megaphone', route: '/modules/notices', summary: 'Circulars & announcements via App, WhatsApp & SMS' },
  { key: 'audit_logs', name: 'Audit Logs & Compliance', tier: 'core', icon: 'FileSearch', route: '/modules/audit_logs', summary: 'Immutable activity trail, RBAC changes, financial & voice-chat audit logs' },

  // Tier 2 — Campus Operations Pack [6 Modules]
  { key: 'transport', name: 'Transport & Bus GPS', tier: 'ops', icon: 'Bus', route: '/modules/transport', summary: 'Fleet routes, live GPS telemetry & 1-km geofence parent alerts' },
  { key: 'hostel', name: 'Hostel & Rooms', tier: 'ops', icon: 'Building2', route: '/modules/hostel', summary: 'Boarding dorms, bed allocation, warden logs & mess dietary plans' },
  { key: 'library', name: 'Library & Fines', tier: 'ops', icon: 'BookOpen', route: '/modules/library', summary: 'Barcode/QR book circulation, due reminders & automated overdue fines' },
  { key: 'inventory', name: 'Inventory & Assets', tier: 'ops', icon: 'Package', route: '/modules/inventory', summary: 'Sports, lab & stationery stock levels with low-stock reorder alerts' },
  { key: 'gatepass', name: 'Visitor & OTP Gatepass', tier: 'ops', icon: 'ShieldCheck', route: '/modules/gatepass', summary: 'Photo-verified visitor check-ins & SMS-OTP student exit passes' },
  { key: 'hr_payroll', name: 'HR, Staff & Payroll', tier: 'ops', icon: 'Briefcase', route: '/modules/hr_payroll', summary: 'Staff directory, biometric sync, leave ledger & monthly pay slips' },

  // Tier 3 — Pedagogy & Holistic Growth Pack [5 Modules]
  { key: 'lms', name: 'LMS & Lesson Planning', tier: 'pedagogy', icon: 'Laptop', route: '/modules/lms', summary: 'Unit/daily lesson plans, video lessons, quizzes & homework' },
  { key: 'portfolios', name: 'Digital Portfolios', tier: 'pedagogy', icon: 'FolderKanban', route: '/modules/portfolios', summary: 'Visual evidence of projects, reflections & holistic growth' },
  { key: 'sports', name: 'Sports & Fitness Metrics', tier: 'pedagogy', icon: 'Trophy', route: '/modules/sports', summary: 'BMI, stamina, shuttle-run benchmarks & inter-house tournaments' },
  { key: 'coaching', name: 'Summer & Annual Coaching', tier: 'pedagogy', icon: 'Flame', route: '/modules/coaching', summary: 'Camps, live seat counters, coach rosters & specialized billing' },
  { key: 'leadership', name: 'Student Leadership', tier: 'pedagogy', icon: 'Award', route: '/modules/leadership', summary: 'School council elections, manifestos, voting & duty logs' },

  // Tier 4 — Smart AI & Voice Pack [6 Modules]
  { key: 'voice_chat', name: 'Advisor–Parent Voice/Chat', tier: 'ai_voice', icon: 'Mic', route: '/modules/voice_chat', summary: 'Privacy-protected async voice notes & chat with quiet-hours guard' },
  { key: 'tts_translation', name: 'Multilingual Text-to-Voice', tier: 'ai_voice', icon: 'Languages', route: '/modules/tts_translation', summary: 'Instant translation & natural audio synthesis (EN, HI, TA, TE, MR)' },
  { key: 'emergency_leave', name: 'Emergency Leave & Closure', tier: 'ai_voice', icon: 'AlertTriangle', route: '/modules/emergency_leave', summary: 'One-touch sick leave, auto-substitution & weather closure triggers' },
  { key: 'early_warning', name: 'AI Early-Warning Analytics', tier: 'ai_voice', icon: 'Activity', route: '/modules/early_warning', summary: 'Predictive risk flags for attendance & grade drops' },
  { key: 'ai_assistant', name: 'AI Paper & Comment Gen', tier: 'ai_voice', icon: 'Sparkles', route: '/modules/ai_assistant', summary: 'Generate board-aligned question papers & report card remarks' },
  { key: 'executive_analytics', name: 'Executive Roll-up & Audit', tier: 'ai_voice', icon: 'BarChart3', route: '/modules/executive_analytics', summary: 'Cross-campus KPIs, audit trails & compliance reporting' },
];

export const ALL_MODULE_KEYS = MODULES.map((m) => m.key);
export const CORE_MODULE_KEYS = MODULES.filter((m) => m.tier === 'core').map((m) => m.key);

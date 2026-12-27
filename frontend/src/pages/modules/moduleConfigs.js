// Domain-specific columns, sample records, and interactive action labels for all 25 modules.
import { MODULE_SAMPLE_RECORDS } from '../../data/mockData.js';

export const MODULE_CONTENT = {
  tenant_settings: {
    actionLabel: 'Save Board & Pack Config',
    columns: [
      { key: 'setting', label: 'Configuration Key' },
      { key: 'value', label: 'Active Value' },
      { key: 'scope', label: 'Scope' },
    ],
    rows: [
      { setting: 'Academic Board', value: 'CBSE + IB Continuum', scope: 'Tenant-Wide' },
      { setting: 'Academic Year', value: '2026–2027', scope: 'Tenant-Wide' },
      { setting: 'Quiet Hours (Voice/Chat)', value: '7:00 PM – 7:00 AM IST', scope: 'Advisor–Parent' },
      { setting: 'Offline Sync Mode', value: 'IndexedDB + Auto-Flush', scope: 'Teacher & Driver PWA' },
    ],
  },
  admissions: {
    actionLabel: '+ New Enquiry',
    columns: [
      { key: 'id', label: 'Enquiry ID' },
      { key: 'student', label: 'Applicant Name' },
      { key: 'grade', label: 'Target Grade' },
      { key: 'stage', label: 'Pipeline Stage' },
      { key: 'feeStatus', label: 'Reg. Fee' },
      { key: 'counselor', label: 'Counselor' },
    ],
    rows: MODULE_SAMPLE_RECORDS.admissions,
  },
  student_lifecycle: {
    actionLabel: 'Generate TC / Bonafide',
    columns: [
      { key: 'admNo', label: 'Admission No.' },
      { key: 'name', label: 'Student' },
      { key: 'classSec', label: 'Class & Section' },
      { key: 'clearance', label: 'Exit Clearance' },
      { key: 'status', label: 'Lifecycle Status' },
    ],
    rows: [
      { admNo: 'NPA-2023-0142', name: 'Aarav Sharma', classSec: 'Grade 9-A', clearance: 'Active Student', status: 'Verified' },
      { admNo: 'NPA-2022-0089', name: 'Kabir Malhotra', classSec: 'Grade 9-B', clearance: 'Library & Fees Cleared', status: 'TC Pending Sign-off' },
      { admNo: 'NPA-2024-0311', name: 'Diya Sharma', classSec: 'Grade 5-B', clearance: 'Active Student', status: 'Verified' },
    ],
  },
  attendance: {
    actionLabel: 'Sync Offline Marks',
    columns: [
      { key: 'classSec', label: 'Class / Section' },
      { key: 'present', label: 'Present' },
      { key: 'absent', label: 'Absent' },
      { key: 'mode', label: 'Capture Mode' },
      { key: 'alerts', label: '15-Min Alerts' },
    ],
    rows: [
      { classSec: 'Grade 9-A', present: '40 / 42', absent: '2', mode: 'Teacher PWA + Biometric', alerts: 'WhatsApp Sent' },
      { classSec: 'Grade 5-B', present: '37 / 38', absent: '1', mode: 'Teacher PWA', alerts: 'WhatsApp Sent' },
      { classSec: 'Grade 10-A', present: '44 / 45', absent: '1', mode: 'Biometric Gate', alerts: 'SMS + App Sent' },
    ],
  },
  fees: {
    actionLabel: 'Issue UPI / Cash Receipt',
    columns: [
      { key: 'receiptNo', label: 'Receipt #' },
      { key: 'student', label: 'Student' },
      { key: 'term', label: 'Fee Head' },
      { key: 'amount', label: 'Amount' },
      { key: 'mode', label: 'Payment Mode' },
      { key: 'status', label: 'Status' },
    ],
    rows: MODULE_SAMPLE_RECORDS.fees,
  },
  exams: {
    actionLabel: 'Publish Report Cards',
    columns: [
      { key: 'exam', label: 'Assessment' },
      { key: 'grade', label: 'Grade' },
      { key: 'marksStatus', label: 'Marks Entry' },
      { key: 'signOff', label: 'Principal Sign-off' },
    ],
    rows: [
      { exam: 'Pre-Final Term 2', grade: 'Grade 10 (CBSE)', marksStatus: '100% Entered', signOff: 'Pending Approval' },
      { exam: 'Unit Test 2', grade: 'Grade 9 (CBSE)', marksStatus: '94% Entered', signOff: 'In Progress' },
      { exam: 'PYP Inquiry Showcase', grade: 'Grade 5 (IB)', marksStatus: '100% Rubric Graded', signOff: 'Signed' },
    ],
  },
  timetable: {
    actionLabel: 'Auto-Assign Substitutes',
    columns: [
      { key: 'period', label: 'Period' },
      { key: 'classSec', label: 'Class' },
      { key: 'subject', label: 'Subject' },
      { key: 'teacher', label: 'Assigned Faculty' },
      { key: 'status', label: 'Schedule Status' },
    ],
    rows: [
      { period: 'Period 1 (8:30 AM)', classSec: '9-A', subject: 'Mathematics', teacher: 'Arvind Krishnan', status: 'Regular' },
      { period: 'Period 2 (9:20 AM)', classSec: '9-A', subject: 'Physics', teacher: 'Mrs. Kavitha R. -> Sub: R. Iyer', status: 'Auto-Substituted' },
      { period: 'Period 3 (10:15 AM)', classSec: '9-A', subject: 'English', teacher: 'Pooja Bhatia', status: 'Regular' },
    ],
  },
  notices: {
    actionLabel: '+ Broadcast Circular',
    columns: [
      { key: 'date', label: 'Date' },
      { key: 'title', label: 'Circular Title' },
      { key: 'channels', label: 'Channels' },
      { key: 'audience', label: 'Audience' },
    ],
    rows: [
      { date: 'Dec 27, 2026', title: 'Annual Sports Meet & PTM Schedule', channels: 'App + WhatsApp + TTS', audience: 'All Parents & Students' },
      { date: 'Dec 24, 2026', title: 'Winter Break Homework & LMS Portal', channels: 'App + SMS', audience: 'Grades 1–12' },
    ],
  },
  transport: {
    actionLabel: 'Send Proximity Alert',
    columns: [
      { key: 'route', label: 'Bus Route' },
      { key: 'busNo', label: 'Vehicle Reg.' },
      { key: 'driver', label: 'Driver' },
      { key: 'speed', label: 'Live Speed' },
      { key: 'eta', label: 'Geofence ETA' },
      { key: 'status', label: 'Status' },
    ],
    rows: MODULE_SAMPLE_RECORDS.transport,
  },
  hostel: {
    actionLabel: 'Allocate Room',
    columns: [
      { key: 'block', label: 'Hostel Block' },
      { key: 'room', label: 'Room #' },
      { key: 'occupants', label: 'Occupancy' },
      { key: 'warden', label: 'Warden' },
      { key: 'mess', label: 'Dietary Plan' },
    ],
    rows: [
      { block: 'Senior Boys — Nilgiri', room: 'N-204', occupants: '2 / 2', warden: 'Mr. S. K. Rao', mess: 'Standard Veg/Non-Veg' },
      { block: 'Senior Girls — Cauvery', room: 'C-108', occupants: '2 / 2', warden: 'Mrs. Deepa N.', mess: 'Jain / Allergy-Safe' },
    ],
  },
  library: {
    actionLabel: 'Issue / Return (QR)',
    columns: [
      { key: 'isbn', label: 'Barcode / ID' },
      { key: 'title', label: 'Book Title' },
      { key: 'borrower', label: 'Borrower' },
      { key: 'dueDate', label: 'Due Date' },
      { key: 'fine', label: 'Overdue Fine' },
    ],
    rows: [
      { isbn: 'LIB-4091', title: 'Concepts of Physics — H.C. Verma', borrower: 'Aarav Sharma (9-A)', dueDate: 'Dec 30, 2026', fine: '₹0' },
      { isbn: 'LIB-2188', title: 'Wings of Fire — A.P.J. Abdul Kalam', borrower: 'Neha Reddy (9-A)', dueDate: 'Dec 20, 2026', fine: '₹35 (7 days)' },
    ],
  },
  inventory: {
    actionLabel: 'Create Purchase Order',
    columns: [
      { key: 'sku', label: 'Asset SKU' },
      { key: 'item', label: 'Item Name' },
      { key: 'stock', label: 'Current Stock' },
      { key: 'threshold', label: 'Reorder Level' },
      { key: 'status', label: 'Alert' },
    ],
    rows: [
      { sku: 'INV-EX-01', item: 'A4 Exam Answer Sheets', stock: '14 Reams', threshold: '50 Reams', status: 'Low Stock' },
      { sku: 'INV-SP-12', item: 'Cricket Leather Balls (U-16)', stock: '8 Units', threshold: '25 Units', status: 'Low Stock' },
      { sku: 'INV-LB-04', item: 'Microscope Slide Boxes', stock: '42 Boxes', threshold: '15 Boxes', status: 'Healthy' },
    ],
  },
  gatepass: {
    actionLabel: 'Verify OTP Gatepass',
    columns: [
      { key: 'passId', label: 'Pass ID' },
      { key: 'visitor', label: 'Visitor / Pickup Person' },
      { key: 'purpose', label: 'Purpose / Student' },
      { key: 'otpStatus', label: 'SMS-OTP Status' },
      { key: 'time', label: 'Check-In' },
    ],
    rows: [
      { passId: 'GP-902', visitor: 'Karthik Sharma (Parent)', purpose: 'Early Pickup — Aarav Sharma', otpStatus: 'OTP Verified', time: '1:15 PM' },
      { passId: 'GP-903', visitor: 'R. Subramanian (CBSE Inspector)', purpose: 'Lab Audit', otpStatus: 'Photo + ID Logged', time: '10:30 AM' },
    ],
  },
  hr_payroll: {
    actionLabel: 'Run Monthly Payroll',
    columns: [
      { key: 'empId', label: 'Staff ID' },
      { key: 'name', label: 'Employee' },
      { key: 'dept', label: 'Department' },
      { key: 'attendance', label: 'Biometric Days' },
      { key: 'netPay', label: 'Net Salary' },
    ],
    rows: [
      { empId: 'EMP-104', name: 'Arvind Krishnan', dept: 'Senior Math/Physics', attendance: '24 / 24', netPay: '₹68,400' },
      { empId: 'EMP-118', name: 'Pooja Bhatia', dept: 'English', attendance: '23 / 24', netPay: '₹61,200' },
    ],
  },
  lms: {
    actionLabel: '+ Publish Lesson Unit',
    columns: [
      { key: 'unit', label: 'Lesson / Unit' },
      { key: 'subject', label: 'Subject & Grade' },
      { key: 'type', label: 'Format' },
      { key: 'completion', label: 'Class Completion' },
    ],
    rows: [
      { unit: 'Quadratic Equations — Interactive Lab', subject: 'Math · 9-A', type: 'Video + Quiz', completion: '81% (34/42)' },
      { unit: 'Newtonian Mechanics Simulation', subject: 'Physics · 9-A', type: 'Assignment PDF', completion: '67% (28/42)' },
    ],
  },
  portfolios: {
    actionLabel: '+ Add Evidence Artifact',
    columns: [
      { key: 'student', label: 'Student' },
      { key: 'artifact', label: 'Portfolio Artifact' },
      { key: 'category', label: 'Domain' },
      { key: 'badge', label: 'Verified Badge' },
    ],
    rows: [
      { student: 'Aarav Sharma (9-A)', artifact: 'Solar Water Purifier Prototype', category: 'STEM & Innovation', badge: 'IB/CBSE Showcase' },
      { student: 'Diya Sharma (5-B)', artifact: 'Watercolour Ecology Journal', category: 'Visual Arts', badge: 'Term 2 Star' },
    ],
  },
  sports: {
    actionLabel: '+ Log Fitness Metric',
    columns: [
      { key: 'student', label: 'Student' },
      { key: 'sport', label: 'Primary Sport' },
      { key: 'bmi', label: 'BMI Index' },
      { key: 'shuttleRun', label: 'Shuttle Run' },
      { key: 'house', label: 'House' },
    ],
    rows: MODULE_SAMPLE_RECORDS.sports,
  },
  coaching: {
    actionLabel: 'Manage Enrollments',
    columns: [
      { key: 'program', label: 'Coaching Program' },
      { key: 'coach', label: 'Lead Coach' },
      { key: 'schedule', label: 'Schedule' },
      { key: 'seatsLeft', label: 'Live Seats' },
      { key: 'fee', label: 'Program Fee' },
    ],
    rows: MODULE_SAMPLE_RECORDS.coaching,
  },
  leadership: {
    actionLabel: 'Open Council Ballot',
    columns: [
      { key: 'role', label: 'Council Position' },
      { key: 'nominees', label: 'Candidates' },
      { key: 'turnout', label: 'Voter Turnout' },
      { key: 'status', label: 'Election Status' },
    ],
    rows: [
      { role: 'Sapphire House Captain', nominees: 'Neha Reddy, Vivaan Joshi', turnout: '86%', status: 'Voting Open' },
      { role: 'Head Boy / Head Girl', nominees: 'Aryan Sen, Meera Iyer', turnout: '92%', status: 'Results Certified' },
    ],
  },
  voice_chat: {
    actionLabel: 'Record Protected Voice Note',
    columns: [
      { key: 'thread', label: 'Advisor–Parent Thread' },
      { key: 'lastMsg', label: 'Latest Transcript' },
      { key: 'quietHours', label: 'Quiet-Hours Guard' },
      { key: 'privacy', label: 'Phone Privacy' },
    ],
    rows: [
      { thread: 'Arvind Krishnan <-> Karthik Sharma', lastMsg: '[Voice 0:18] Aarav performed well in today’s Math quiz.', quietHours: 'Active (7 PM–7 AM)', privacy: 'Protected Proxy' },
      { thread: 'Arvind Krishnan <-> Meera Jain', lastMsg: '[Voice 0:24] Requesting parent check-in on homework.', quietHours: 'Active (7 PM–7 AM)', privacy: 'Protected Proxy' },
    ],
  },
  tts_translation: {
    actionLabel: 'Synthesize Multilingual Audio',
    columns: [
      { key: 'notice', label: 'Source Notice (EN)' },
      { key: 'languages', label: 'Synthesized Languages' },
      { key: 'duration', label: 'Audio Length' },
      { key: 'delivery', label: 'Parent Plays' },
    ],
    rows: [
      { notice: 'Annual Sports Meet & PTM Circular', languages: 'EN, HI, TA, TE, MR', duration: '0:42', delivery: '1,412 / 1,620 Parents' },
      { notice: 'Term 3 Fee & Bus Route Update', languages: 'EN, HI, TA', duration: '0:35', delivery: '1,290 / 1,620 Parents' },
    ],
  },
  emergency_leave: {
    actionLabel: 'Trigger Emergency Action',
    columns: [
      { key: 'event', label: 'Leave / Closure Event' },
      { key: 'triggeredBy', label: 'Initiated By' },
      { key: 'autoActions', label: 'Automated Actions' },
      { key: 'status', label: 'Status' },
    ],
    rows: [
      { event: 'Sick Leave — Aarav Sharma (9-A)', triggeredBy: 'Parent One-Touch', autoActions: 'Advisor + Bus #4 + Infirmary Notified', status: 'Active Today' },
      { event: 'Teacher Leave — Mrs. Kavitha R.', triggeredBy: 'HR Approved', autoActions: 'Period 2 Auto-Substituted (R. Iyer)', status: 'Rescheduled' },
    ],
  },
  early_warning: {
    actionLabel: 'Assign Advisor Intervention',
    columns: [
      { key: 'student', label: 'Student' },
      { key: 'attendance', label: 'Attendance' },
      { key: 'gradeDrop', label: 'Academic Signal' },
      { key: 'riskLevel', label: 'AI Risk Tier' },
      { key: 'action', label: 'Recommended Action' },
    ],
    rows: MODULE_SAMPLE_RECORDS.early_warning,
  },
  ai_assistant: {
    actionLabel: 'Generate Question Paper',
    columns: [
      { key: 'task', label: 'AI Generation Task' },
      { key: 'board', label: 'Curriculum Alignment' },
      { key: 'output', label: 'Generated Artifact' },
      { key: 'status', label: 'Review Status' },
    ],
    rows: [
      { task: 'Grade 9 Physics — Motion & Force', board: 'CBSE Competency-Based', output: '40-Mark Question Paper + Key', status: 'Ready to Print' },
      { task: 'Term 2 Report Card Remarks (9-A)', board: 'Holistic Progress Card', output: '42 Personalized Comments', status: 'Reviewed by Advisor' },
    ],
  },
  executive_analytics: {
    actionLabel: 'Export Audit Report (PDF)',
    columns: [
      { key: 'metric', label: 'Executive KPI' },
      { key: 'current', label: 'Current Value' },
      { key: 'benchmark', label: 'Target / Benchmark' },
      { key: 'audit', label: 'Audit Status' },
    ],
    rows: [
      { metric: 'Multi-Branch Fee Collection', current: '₹3.98 Cr', benchmark: '₹4.30 Cr (92.5%)', audit: 'Reconciled' },
      { metric: 'Overall Student Attendance', current: '96.7%', benchmark: '95.0%', audit: 'Verified' },
      { metric: 'RBAC & Minor Data Consent', current: '100% Signed', benchmark: '100%', audit: 'Compliant' },
    ],
  },
};

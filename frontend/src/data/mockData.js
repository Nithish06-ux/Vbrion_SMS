// Realistic Indian K-12 mock data for dashboards, Recharts visualizations, and all 25 modules.
export const DEMO_USERS = {
  ADMIN: {
    userId: 'usr-admin-01',
    tenantId: 'tenant-dps-blr',
    tenantName: 'National Public Academy, Bengaluru',
    board: 'CBSE + IB Continuum',
    name: 'Vikramaditya Nair',
    email: 'admin@npa-blr.edu.in',
    role: 'ADMIN',
  },
  PRINCIPAL: {
    userId: 'usr-prin-01',
    tenantId: 'tenant-dps-blr',
    tenantName: 'National Public Academy, Bengaluru',
    board: 'CBSE + IB Continuum',
    name: 'Dr. Meenakshi Sundaram',
    email: 'principal@npa-blr.edu.in',
    role: 'PRINCIPAL',
  },
  HR: {
    userId: 'usr-hr-01',
    tenantId: 'tenant-dps-blr',
    tenantName: 'National Public Academy, Bengaluru',
    board: 'CBSE + IB Continuum',
    name: 'Ananya Deshmukh',
    email: 'hr@npa-blr.edu.in',
    role: 'HR',
  },
  OFFICE_ACCOUNTANT: {
    userId: 'usr-off-01',
    tenantId: 'tenant-dps-blr',
    tenantName: 'National Public Academy, Bengaluru',
    board: 'CBSE + IB Continuum',
    name: 'Rajeshwari Iyer',
    email: 'accounts@npa-blr.edu.in',
    role: 'OFFICE_ACCOUNTANT',
  },
  TEACHER: {
    userId: 'usr-tchr-01',
    tenantId: 'tenant-dps-blr',
    tenantName: 'National Public Academy, Bengaluru',
    board: 'CBSE + IB Continuum',
    name: 'Arvind Krishnan (Class 9-A Advisor)',
    email: 'arvind.k@npa-blr.edu.in',
    role: 'TEACHER',
  },
  STUDENT: {
    userId: 'usr-std-01',
    tenantId: 'tenant-dps-blr',
    tenantName: 'National Public Academy, Bengaluru',
    board: 'CBSE + IB Continuum',
    name: 'Aarav Sharma (Grade 9-A)',
    email: 'aarav.s@npa-blr.edu.in',
    role: 'STUDENT',
  },
  PARENT: {
    userId: 'usr-par-01',
    tenantId: 'tenant-dps-blr',
    tenantName: 'National Public Academy, Bengaluru',
    board: 'CBSE + IB Continuum',
    name: 'Priya & Karthik Sharma',
    email: 'karthik.sharma@gmail.com',
    role: 'PARENT',
  },
};

export const PARENT_CHILDREN = [
  { id: 'child-1', name: 'Aarav Sharma', grade: 'Grade 9-A (CBSE)', rollNo: '09A-14', busRoute: 'Route #4 - Indiranagar', attendanceRate: '96.4%', pendingFee: 18500 },
  { id: 'child-2', name: 'Diya Sharma', grade: 'Grade 5-B (CBSE)', rollNo: '05B-08', busRoute: 'Route #4 - Indiranagar', attendanceRate: '98.1%', pendingFee: 0 },
];

export const ADMIN_CHARTS = {
  usersByRole: [
    { name: 'Students', value: 1840, color: '#0EA5E9' },
    { name: 'Parents', value: 1620, color: '#2563EB' },
    { name: 'Teachers', value: 118, color: '#38B6FF' },
    { name: 'Office/HR', value: 28, color: '#1B365D' },
    { name: 'Admin/Mgmt', value: 8, color: '#29D8FF' },
  ],
  tierAdoption: [
    { tier: 'Tier 1: Core', adoption: 100 },
    { tier: 'Tier 2: Ops', adoption: 86 },
    { tier: 'Tier 3: Pedagogy', adoption: 78 },
    { tier: 'Tier 4: AI & Voice', adoption: 92 },
  ],
  syncHealth: [
    { day: 'Mon', synced: 99.4, offlineQueued: 18 },
    { day: 'Tue', synced: 99.8, offlineQueued: 9 },
    { day: 'Wed', synced: 98.9, offlineQueued: 32 },
    { day: 'Thu', synced: 99.7, offlineQueued: 12 },
    { day: 'Fri', synced: 99.9, offlineQueued: 6 },
    { day: 'Sat', synced: 99.5, offlineQueued: 4 },
  ],
};

export const PRINCIPAL_CHARTS = {
  attendanceAcademic: [
    { month: 'Jul', attendance: 94.2, avgScore: 78 },
    { month: 'Aug', attendance: 95.1, avgScore: 80 },
    { month: 'Sep', attendance: 93.8, avgScore: 82 },
    { month: 'Oct', attendance: 96.0, avgScore: 85 },
    { month: 'Nov', attendance: 95.4, avgScore: 84 },
    { month: 'Dec', attendance: 96.7, avgScore: 88 },
  ],
  feeVsTarget: [
    { term: 'Term 1', collected: 142, target: 150 },
    { term: 'Term 2', collected: 138, target: 145 },
    { term: 'Term 3', collected: 118, target: 135 },
  ],
  atRiskByGrade: [
    { grade: 'Gr 6', attendanceRisk: 4, academicRisk: 6 },
    { grade: 'Gr 7', attendanceRisk: 3, academicRisk: 5 },
    { grade: 'Gr 8', attendanceRisk: 6, academicRisk: 8 },
    { grade: 'Gr 9', attendanceRisk: 7, academicRisk: 11 },
    { grade: 'Gr 10', attendanceRisk: 5, academicRisk: 9 },
  ],
};

export const HR_CHARTS = {
  staffAttendance: [
    { name: 'Present (Biometric)', value: 132, color: '#0EA5E9' },
    { name: 'On Approved Leave', value: 8, color: '#38B6FF' },
    { name: 'Late Check-in', value: 4, color: '#2563EB' },
    { name: 'Absent / Unplanned', value: 2, color: '#1B365D' },
  ],
  leaveByDept: [
    { dept: 'Primary', requests: 5 },
    { dept: 'Middle', requests: 4 },
    { dept: 'Senior', requests: 6 },
    { dept: 'Admin/Ops', requests: 3 },
    { dept: 'Sports', requests: 2 },
  ],
  payrollTrend: [
    { month: 'Aug', netPayLakhs: 44.2, deductionsLakhs: 5.4 },
    { month: 'Sep', netPayLakhs: 44.8, deductionsLakhs: 5.5 },
    { month: 'Oct', netPayLakhs: 46.1, deductionsLakhs: 5.8 },
    { month: 'Nov', netPayLakhs: 45.9, deductionsLakhs: 5.7 },
    { month: 'Dec', netPayLakhs: 46.5, deductionsLakhs: 5.9 },
  ],
};

export const OFFICE_CHARTS = {
  dailyCollection: [
    { day: 'Mon', upi: 3.8, cash: 0.9 },
    { day: 'Tue', upi: 4.5, cash: 1.1 },
    { day: 'Wed', upi: 3.2, cash: 0.7 },
    { day: 'Thu', upi: 5.4, cash: 1.2 },
    { day: 'Fri', upi: 6.1, cash: 0.8 },
    { day: 'Sat', upi: 2.9, cash: 0.5 },
  ],
  feeStatus: [
    { name: 'Paid in Full', value: 1480, color: '#0EA5E9' },
    { name: 'Partial / Installment', value: 245, color: '#38B6FF' },
    { name: 'Overdue (>15d)', value: 115, color: '#1B365D' },
  ],
  admissionsFunnel: [
    { stage: 'Enquiries', count: 420 },
    { stage: 'Campus Visit', count: 310 },
    { stage: 'Assessment', count: 240 },
    { stage: 'Docs Verified', count: 195 },
    { stage: 'Enrolled', count: 178 },
  ],
};

export const TEACHER_CHARTS = {
  classAttendance: [
    { week: 'Wk 1', rate: 94.5 },
    { week: 'Wk 2', rate: 96.2 },
    { week: 'Wk 3', rate: 93.8 },
    { week: 'Wk 4', rate: 97.1 },
  ],
  subjectAvg: [
    { subject: 'Math', classAvg: 81, schoolAvg: 76 },
    { subject: 'Science', classAvg: 84, schoolAvg: 79 },
    { subject: 'English', classAvg: 87, schoolAvg: 82 },
    { subject: 'Social', classAvg: 79, schoolAvg: 77 },
    { subject: 'CS', classAvg: 91, schoolAvg: 85 },
  ],
  assignmentStatus: [
    { name: 'Submitted', value: 34, color: '#0EA5E9' },
    { name: 'Pending Review', value: 5, color: '#38B6FF' },
    { name: 'Overdue', value: 3, color: '#1B365D' },
  ],
};

export const STUDENT_CHARTS = {
  subjectRadar: [
    { subject: 'Math', score: 92 },
    { subject: 'Physics', score: 88 },
    { subject: 'Chemistry', score: 84 },
    { subject: 'English', score: 90 },
    { subject: 'CS', score: 96 },
    { subject: 'Sports', score: 89 },
  ],
  attendanceStreak: [
    { month: 'Aug', days: 22 },
    { month: 'Sep', days: 21 },
    { month: 'Oct', days: 23 },
    { month: 'Nov', days: 20 },
    { month: 'Dec', days: 18 },
  ],
  fitnessTrend: [
    { month: 'Aug', staminaIndex: 72 },
    { month: 'Sep', staminaIndex: 76 },
    { month: 'Oct', staminaIndex: 81 },
    { month: 'Nov', staminaIndex: 85 },
    { month: 'Dec', staminaIndex: 89 },
  ],
};

export const PARENT_CHARTS = {
  gradeTrend: [
    { term: 'Unit 1', percentage: 84 },
    { term: 'Mid-Term', percentage: 87 },
    { term: 'Unit 2', percentage: 89 },
    { term: 'Pre-Final', percentage: 91 },
  ],
  attendanceDonut: [
    { name: 'Present', value: 112, color: '#0EA5E9' },
    { name: 'Medical Leave', value: 3, color: '#38B6FF' },
    { name: 'Absent', value: 1, color: '#1B365D' },
  ],
  fitnessProgress: [
    { metric: 'BMI Index', score: 86 },
    { metric: '100m Sprint', score: 91 },
    { metric: 'Flexibility', score: 82 },
    { metric: 'Endurance', score: 88 },
  ],
};

export const MODULE_SAMPLE_RECORDS = {
  admissions: [
    { id: 'ADM-2026-104', student: 'Rohan Kulkarni', grade: 'Grade 6 (CBSE)', stage: 'Docs Verified', feeStatus: 'Paid ₹2,500', counselor: 'Rajeshwari Iyer' },
    { id: 'ADM-2026-105', student: 'Anika Menon', grade: 'Grade 1 (IB PYP)', stage: 'Assessment Scheduled', feeStatus: 'Paid ₹2,500', counselor: 'Rajeshwari Iyer' },
    { id: 'ADM-2026-106', student: 'Kabir Malhotra', grade: 'Grade 9 (CBSE)', stage: 'Enrolled', feeStatus: 'Paid ₹45,000', counselor: 'Vikramaditya Nair' },
  ],
  fees: [
    { receiptNo: 'RCP-8821', student: 'Aarav Sharma (9-A)', term: 'Term 3 Tuition + Lab', amount: '₹18,500', mode: 'UPI / QR', status: 'Pending' },
    { receiptNo: 'RCP-8820', student: 'Diya Sharma (5-B)', term: 'Term 3 Tuition', amount: '₹15,000', mode: 'UPI / Razorpay', status: 'Paid' },
    { receiptNo: 'RCP-8819', student: 'Ishaan Verma (10-A)', term: 'Term 3 + Transport', amount: '₹24,200', mode: 'Cashier Desk', status: 'Paid' },
    { receiptNo: 'RCP-8818', student: 'Sanya Gupta (8-C)', term: 'Term 2 & 3 Balance', amount: '₹31,000', mode: 'Pending', status: 'Overdue' },
  ],
  transport: [
    { route: 'Route #4 - Indiranagar', busNo: 'KA-01-F-4412', driver: 'Manjunath R.', speed: '34 km/h', eta: '6 mins (1.2 km away)', status: 'On Time' },
    { route: 'Route #7 - Whitefield', busNo: 'KA-01-F-4419', driver: 'Suresh Babu', speed: '28 km/h', eta: '11 mins (3.4 km away)', status: 'On Time' },
    { route: 'Route #2 - Koramangala', busNo: 'KA-01-F-4408', driver: 'Ramesh K.', speed: '0 km/h', eta: 'At Campus Gate 2', status: 'Arrived' },
  ],
  sports: [
    { student: 'Aarav Sharma (9-A)', sport: 'Athletics & Swimming', bmi: '19.4 (Healthy)', shuttleRun: '9.2s (Gold)', house: 'Sapphire House' },
    { student: 'Neha Reddy (9-A)', sport: 'Badminton Singles', bmi: '18.8 (Healthy)', shuttleRun: '9.5s (Silver)', house: 'Emerald House' },
    { student: 'Vivaan Joshi (8-B)', sport: 'Football U-14', bmi: '20.1 (Healthy)', shuttleRun: '9.0s (Gold)', house: 'Ruby House' },
  ],
  coaching: [
    { program: 'Summer Robotics & AI Bootcamp', coach: 'Dr. S. Raghavan', schedule: 'May 4 – May 24 (9 AM)', seatsLeft: '6 / 30', fee: '₹4,500' },
    { program: 'Annual Swimming & Athletics Squad', coach: 'Coach Prakash P.', schedule: 'Mon/Wed/Fri (4 PM)', seatsLeft: '11 / 40', fee: '₹3,200/term' },
    { program: 'CBSE Olympiad Math Intensive', coach: 'Arvind Krishnan', schedule: 'Sat (10 AM – 1 PM)', seatsLeft: '4 / 25', fee: '₹2,800' },
  ],
  early_warning: [
    { student: 'Rishabh Jain (9-B)', attendance: '71%', gradeDrop: '-14% in Math', riskLevel: 'High Risk', action: 'Advisor Call Triggered' },
    { student: 'Tanvi Rao (10-A)', attendance: '78%', gradeDrop: '-9% in Physics', riskLevel: 'Moderate', action: 'Remedial LMS Assigned' },
  ],
};

// Teacher Dashboard: Classroom & Care Workspace with 4 KPIs, 3 Recharts charts, quick attendance & voice recorder.
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CalendarCheck, BookOpen, Mic, Sparkles, Clock, CheckCircle2 } from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import ChartCard from '../../components/common/ChartCard.jsx';
import { TEACHER_CHARTS } from '../../data/mockData.js';

export default function TeacherDashboard() {
  const navigate = useNavigate();
  const [roster, setRoster] = useState([
    { roll: '09A-12', name: 'Aditi Rao', present: true },
    { roll: '09A-14', name: 'Aarav Sharma', present: true },
    { roll: '09A-16', name: 'Neha Reddy', present: true },
    { roll: '09A-19', name: 'Rishabh Jain', present: false },
  ]);
  const [recording, setRecording] = useState(false);

  const togglePresent = (roll) => {
    setRoster((prev) => prev.map((s) => (s.roll === roll ? { ...s, present: !s.present } : s)));
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="font-display font-bold text-2xl text-[#071F38]">Classroom &amp; Care Workspace</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Class 9-A Advisor · Own-Class Attendance, Marks, LMS &amp; Protected Parent Voice/Chat
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs font-semibold text-emerald-700">
              <Clock className="w-3.5 h-3.5" /> Quiet Hours: 7 PM – 7 AM
            </span>
            <button
              onClick={() => navigate('/modules/ai_assistant')}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-ocean-gradient text-white text-xs font-semibold shadow-md"
            >
              <Sparkles className="w-4 h-4" /> AI Question Paper
            </button>
          </div>
        </div>

        {/* 4 KPIs */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard title="Class 9-A Attendance" value="97.1%" subtitle="40 / 42 students present today" trend="+1.8%" icon={CalendarCheck} variant="blue" />
          <StatCard title="Periods Today" value="5 / 6" subtitle="Next: 11:30 AM · Physics (9-A)" icon={Clock} variant="navy" />
          <StatCard title="LMS Submissions" value="34 / 42" subtitle="Quadratic Equations Quiz" icon={BookOpen} variant="cyan" />
          <StatCard title="Parent Voice Notes" value="3 Unread" subtitle="Protected channel · No phone exposed" icon={Mic} variant="indigo" />
        </div>

        {/* 3 Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <ChartCard title="Class 9-A Attendance Rate (%)" subtitle="Weekly trend this month">
            <ResponsiveContainer width="100%" height={240}>
              <AreaChart data={TEACHER_CHARTS.classAttendance}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="week" tick={{ fontSize: 11 }} />
                <YAxis domain={[88, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Area type="monotone" dataKey="rate" stroke="#0EA5E9" fill="#BAE6FD" strokeWidth={2.5} />
              </AreaChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Subject-wise Average Score" subtitle="Class 9-A vs School Avg">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={TEACHER_CHARTS.subjectAvg}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="subject" tick={{ fontSize: 11 }} />
                <YAxis domain={[60, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="classAvg" name="My Class" fill="#0EA5E9" radius={[6, 6, 0, 0]} />
                <Bar dataKey="schoolAvg" name="School Avg" fill="#1B365D" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Assignment Submission Status" subtitle="42 students in Class 9-A">
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={TEACHER_CHARTS.assignmentStatus} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={3}>
                  {TEACHER_CHARTS.assignmentStatus.map((e) => (
                    <Cell key={e.name} fill={e.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* Quick Attendance & Voice Note Recorder */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card">
            <h2 className="font-display font-bold text-lg text-[#071F38] mb-3">Quick Mark Attendance (9-A)</h2>
            <div className="space-y-2.5">
              {roster.map((st) => (
                <div key={st.roll} className="p-3 rounded-xl bg-[#F0F6FC] border border-blue-100 flex items-center justify-between">
                  <div>
                    <span className="text-xs font-bold text-sky-700 mr-2">{st.roll}</span>
                    <span className="text-sm font-semibold text-[#071F38]">{st.name}</span>
                  </div>
                  <button
                    onClick={() => togglePresent(st.roll)}
                    className={`px-3 py-1 rounded-lg text-xs font-bold transition ${
                      st.present ? 'bg-emerald-600 text-white' : 'bg-rose-100 text-rose-700'
                    }`}
                  >
                    {st.present ? 'Present' : 'Absent'}
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-navy-gradient text-white rounded-2xl p-6 shadow-xl flex flex-col justify-between">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-[#29D8FF]">
                Protected Class Advisor Channel
              </span>
              <h2 className="font-display font-bold text-xl mt-1">Async Parent Voice Note</h2>
              <p className="text-xs text-sky-100/80 mt-2">
                Send a voice update to Rishabh Jain&apos;s parents. Auto-transcribed for audit &amp; translated into Hindi/Tamil if preferred.
              </p>
            </div>
            <div className="mt-6 p-4 rounded-xl bg-white/10 border border-white/15 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <button
                  onClick={() => setRecording(!recording)}
                  className={`w-11 h-11 rounded-full flex items-center justify-center transition ${
                    recording ? 'bg-rose-500 animate-pulse' : 'bg-[#29D8FF] text-[#071F38]'
                  }`}
                >
                  <Mic className="w-5 h-5" />
                </button>
                <div className="text-xs">
                  <div className="font-bold">{recording ? 'Recording Voice Note... 0:08' : 'Tap mic to record voice note'}</div>
                  <div className="text-sky-200/75">Zero personal phone number exposure</div>
                </div>
              </div>
              <CheckCircle2 className="w-5 h-5 text-[#29D8FF]" />
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

// Student Dashboard: Personal Learning & Growth Hub with 4 KPIs, Radar/Bar/Area charts, Coaching & Voting.
import { useState } from 'react';
import { BookOpen, Trophy, Flame, Award, CheckCircle2 } from 'lucide-react';
import {
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  Radar,
  BarChart,
  Bar,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import ChartCard from '../../components/common/ChartCard.jsx';
import { STUDENT_CHARTS } from '../../data/mockData.js';

export default function StudentDashboard() {
  const [enrolled, setEnrolled] = useState(false);
  const [votedCandidate, setVotedCandidate] = useState('');

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="font-display font-bold text-2xl text-[#071F38]">Personal Learning &amp; Growth Hub</h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Aarav Sharma · Grade 9-A (CBSE) · Sapphire House
          </p>
        </div>

        {/* 4 KPIs */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard title="Attendance Streak" value="96.4%" subtitle="18 days present in Dec" trend="+2.0%" icon={CheckCircle2} variant="blue" />
          <StatCard title="Pending Homework" value="2 Due" subtitle="Physics Lab & English Essay" icon={BookOpen} variant="navy" />
          <StatCard title="Fitness & Stamina" value="89 / 100" subtitle="Gold tier · 9.2s shuttle run" trend="+4 pts" icon={Trophy} variant="cyan" />
          <StatCard title="Portfolio Badges" value="14" subtitle="Robotics, Athletics & Debate" icon={Award} variant="indigo" />
        </div>

        {/* 3 Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <ChartCard title="Subject Performance Radar" subtitle="Term 2 weighted scores">
            <ResponsiveContainer width="100%" height={240}>
              <RadarChart data={STUDENT_CHARTS.subjectRadar}>
                <PolarGrid stroke="#CBD5E1" />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 11 }} />
                <Radar name="Score" dataKey="score" stroke="#0EA5E9" fill="#0EA5E9" fillOpacity={0.35} />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Monthly Attendance Streak" subtitle="Days attended per month">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={STUDENT_CHARTS.attendanceStreak}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="days" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Personal Fitness Progress" subtitle="Stamina & PE assessment index">
            <ResponsiveContainer width="100%" height={240}>
              <AreaChart data={STUDENT_CHARTS.fitnessTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis domain={[60, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Area type="monotone" dataKey="staminaIndex" stroke="#0EA5E9" fill="#BAE6FD" strokeWidth={2.5} />
              </AreaChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* Action Cards: Homework, Coaching Enrollment, Leadership Election */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <div className="bg-white rounded-2xl border border-blue-100 p-5 shadow-blue-card">
            <h2 className="font-display font-bold text-base text-[#071F38] mb-3">Upcoming Homework</h2>
            <div className="space-y-2.5 text-xs">
              <div className="p-3 rounded-xl bg-[#F0F6FC] border border-blue-100">
                <div className="font-bold text-[#071F38]">Physics — Laws of Motion Lab Report</div>
                <div className="text-sky-600 font-semibold mt-0.5">Due Tomorrow · 5:00 PM</div>
              </div>
              <div className="p-3 rounded-xl bg-[#F0F6FC] border border-blue-100">
                <div className="font-bold text-[#071F38]">English — Persuasive Essay Draft</div>
                <div className="text-slate-500 mt-0.5">Due Dec 30 · LMS Upload</div>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-blue-100 p-5 shadow-blue-card flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-sky-600 flex items-center gap-1">
                  <Flame className="w-4 h-4" /> Summer Coaching
                </span>
                <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200">
                  {enrolled ? '5 / 30 Seats Left' : '6 / 30 Seats Left'}
                </span>
              </div>
              <h3 className="font-display font-bold text-base text-[#071F38] mt-2">
                Robotics &amp; AI Bootcamp
              </h3>
              <p className="text-xs text-slate-600 mt-1">May 4 – May 24 · Coach: Dr. S. Raghavan · ₹4,500</p>
            </div>
            <button
              onClick={() => setEnrolled(true)}
              className={`mt-4 w-full py-2 rounded-xl text-xs font-bold transition ${
                enrolled ? 'bg-emerald-600 text-white' : 'bg-ocean-gradient text-white shadow-md'
              }`}
            >
              {enrolled ? '✓ Enrolled (Seat Confirmed)' : 'Enroll Now'}
            </button>
          </div>

          <div className="bg-white rounded-2xl border border-blue-100 p-5 shadow-blue-card">
            <h2 className="font-display font-bold text-base text-[#071F38] mb-2">
              Student Council Elections
            </h2>
            <p className="text-xs text-slate-500 mb-3">Cast your vote for Sapphire House Captain</p>
            <div className="space-y-2">
              {['Neha Reddy (9-A)', 'Vivaan Joshi (9-B)'].map((cand) => (
                <button
                  key={cand}
                  onClick={() => setVotedCandidate(cand)}
                  className={`w-full p-2.5 rounded-xl border text-left text-xs font-semibold flex items-center justify-between transition ${
                    votedCandidate === cand
                      ? 'bg-ocean-gradient text-white border-transparent'
                      : 'bg-[#F0F6FC] border-blue-100 text-[#071F38] hover:bg-blue-100'
                  }`}
                >
                  <span>{cand}</span>
                  {votedCandidate === cand && <span>✓ Voted</span>}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

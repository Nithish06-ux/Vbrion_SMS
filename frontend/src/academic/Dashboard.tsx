import {
  BarChart,
  Bar,
  AreaChart,
  Area,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  CartesianGrid,
} from "recharts";
import {
  GraduationCap,
  Users,
  BookOpen,
  ClipboardCheck,
  FileCheck2,
  CalendarDays,
  ArrowUpRight,
} from "lucide-react";
import { Link } from "react-router-dom";
import { Header, useData, State, human } from "./shared";
import { useSchool } from "./Shell";
const icons = [
  GraduationCap,
  Users,
  BookOpen,
  ClipboardCheck,
  FileCheck2,
  CalendarDays,
];
export default function Dashboard() {
  const { branch, year, pages, version, context } = useSchool();
  const { data, error } = useData(
    year ? "dashboard?branch=" + branch + "&year=" + year : "",
    version,
  );
  if (!year && context) return <State empty />;
  if (!data) return <State error={error} />;
  return (
    <>
      <Header
        title="Academic overview"
        subtitle={
          context.name +
          " · " +
          context.years.find((y) => y.id === year)?.year_name
        }
      />
      <div className="grid grid-cols-2 md:grid-cols-3 2xl:grid-cols-6 gap-3 mb-5">
        {Object.entries(data.stats).map(([k, v]: any, i) => {
          const Icon = icons[i];
          return (
            <div className="panel p-4" key={k}>
              <div className="flex justify-between gap-1 sub">
                {k}
                <Icon size={18} className="text-indigo-400 shrink-0" />
              </div>
              <div className="font-semibold text-2xl mt-2 tabular-nums">
                {v ?? "—"}
              </div>
            </div>
          );
        })}
      </div>
      <div className="flex flex-wrap mb-5 gap-2">
        {pages
          .filter((p) =>
            [
              "students",
              "admissions",
              "attendance",
              "timetable_slots",
              "exam_results",
            ].includes(p.key),
          )
          .map((p) => (
            <Link key={p.key} className="btn" to={"/academic/" + p.key}>
              {p.name}
              <ArrowUpRight size={14} />
            </Link>
          ))}
      </div>
      <div className="grid xl:grid-cols-2 gap-4">
        {Object.entries(data.charts).map(([title, rows]: any, i) => {
          const line =
            title.startsWith("Weekly") || title.startsWith("Applications");
          const Chart = line ? AreaChart : BarChart;
          return (
            <section className="panel p-5 min-w-0" key={title}>
              <h2 className="title mb-5">{title}</h2>
              {rows.length ? (
                <ResponsiveContainer width="100%" height={190}>
                  <Chart data={rows}>
                    <CartesianGrid stroke="var(--line)" vertical={false} />
                    <XAxis
                      dataKey="name"
                      fontSize={11}
                      tickLine={false}
                      axisLine={false}
                    />
                    <YAxis
                      width={34}
                      fontSize={11}
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip />
                    {line ? (
                      <Area
                        dataKey="value"
                        stroke="#4f46e5"
                        fill="#818cf8"
                        fillOpacity={0.16}
                        strokeWidth={2}
                        dot
                      />
                    ) : (
                      <Bar
                        dataKey="value"
                        fill={i % 2 ? "#818cf8" : "#4f46e5"}
                        maxBarSize={42}
                        radius={[5, 5, 0, 0]}
                      />
                    )}
                  </Chart>
                </ResponsiveContainer>
              ) : (
                <State empty />
              )}
            </section>
          );
        })}
      </div>
      <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4 mt-4">
        {Object.entries({
          ...data.lists,
          "Recent notifications": context.notifications.map((n) => ({
            name: n.title,
            detail: n.message_body,
          })),
        }).map(([k, rows]: any) => (
          <section key={k} className="panel p-5">
            <h2 className="title mb-3">{k}</h2>
            {rows.length ? (
              rows.map((r, i) => (
                <div
                  className="flex justify-between gap-4 py-3 border-t line"
                  key={i}
                >
                  {r.name}
                  <span className="sub">{human(r.detail)}</span>
                </div>
              ))
            ) : (
              <p className="sub">No records for this selection</p>
            )}
          </section>
        ))}
      </div>
    </>
  );
}

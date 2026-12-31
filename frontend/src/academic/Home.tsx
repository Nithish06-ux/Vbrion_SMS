import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  BookOpen,
  CalendarDays,
  ClipboardCheck,
  FileText,
  Users,
} from "lucide-react";
import { Header, State, human } from "./shared";
import { useSchool } from "./Shell";
const icons = {
  Attendance: ClipboardCheck,
  Timetable: CalendarDays,
  Examinations: FileText,
  Students: Users,
};
export default function Home() {
  const { context, pages, user } = useSchool();
  if (!context) return <State />;
  const groups = Array.from(new Set<string>(pages.map((p) => p.group)));
  return (
    <>
      <Header
        title={"Welcome, " + user.name}
        subtitle={context.name + " · " + human(user.backendRoles.join(", "))}
      />
      <div className="grid sm:grid-cols-2 xl:grid-cols-3 gap-4">
        {groups.map((group) => {
          const Icon = icons[group] || BookOpen;
          return (
            <section className="panel p-5" key={group}>
              <div className="flex gap-3 mb-4 items-center">
                <span className="badge p-2">
                  <Icon size={19} />
                </span>
                <h2 className="title">{group}</h2>
              </div>
              {pages
                .filter((p) => p.group === group)
                .map((p) => (
                  <Link
                    className="flex items-center justify-between py-3 border-t line hover:text-indigo-500"
                    key={p.key}
                    to={"/academic/" + p.key}
                  >
                    {p.name}
                    <ArrowUpRight size={15} />
                  </Link>
                ))}
            </section>
          );
        })}
      </div>
      <section className="panel p-5 mt-5">
        <h2 className="title">Recent notifications</h2>
        {context.notifications.map((n) => (
          <div key={n.id} className="mt-3 border-t line pt-3">
            <strong>{n.title}</strong>
            <p className="sub">{n.message_body}</p>
          </div>
        ))}
        {!context.notifications.length && (
          <p className="sub mt-3">No recent notifications</p>
        )}
      </section>
    </>
  );
}

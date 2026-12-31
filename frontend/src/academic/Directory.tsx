import Operations from "./Operations";
import { useState, useEffect } from "react";
<<<<<<< Updated upstream
import { Link, useParams, useLocation, useNavigate } from "react-router-dom";
=======
import { Link, useParams, useLocation } from "react-router-dom";
>>>>>>> Stashed changes
import {
  Plus,
  Search,
  Download,
  ArrowUpDown,
  Eye,
  Pencil,
  ChevronLeft,
  ChevronRight,
  UserRound,
} from "lucide-react";
import { Action, api, Badge, human, Header, State, useData } from "./shared";
import { useSchool } from "./Shell";
import { RecordForm, Settings } from "./Forms";
import Details from "./Details";
import Attendance from "./Attendance";
import Dashboard from "./Dashboard";

<<<<<<< Updated upstream
function revealCurrent(node: HTMLAnchorElement | null) {
  const strip = node?.parentElement;
  if (!node || !strip) return;
  const left =
    node.getBoundingClientRect().left - strip.getBoundingClientRect().left;
  if (left < 0 || left + node.offsetWidth > strip.clientWidth)
    strip.scrollLeft += left - (strip.clientWidth - node.offsetWidth) / 2;
}

export default function Page({ page }: any) {
  const navigate = useNavigate();
=======
export default function Page({ page }: any) {
>>>>>>> Stashed changes
  const { key } = useParams();
  const k = page || key;
  const { pages, branch, year, context, version } = useSchool();
  const resource = pages.find((p) => p.key === k);
  if (!context) return <State />;
  if (k === "dashboard") return <Dashboard />;
  if (!resource)
    return <State error="This page is unavailable for your role or school." />;
  const suffix = "?branch=" + branch + (year ? "&year=" + year : "");
  const siblings = pages.filter((p) => p.group === resource.group);
  const props = { resource, suffix, version };
  return (
    <div key={k}>
      <div className="sub mb-2">
        {resource.group} / {resource.name}
      </div>
      {siblings.length > 1 && (
<<<<<<< Updated upstream
        <nav aria-label={resource.group} className="section-nav mb-4">
          <select
            className="field md:hidden w-full"
            aria-label={"Go to a page in " + resource.group}
            value={k}
            onChange={(e) => navigate("/academic/" + e.target.value)}
          >
            {siblings.map((p) => (
              <option key={p.key} value={p.key}>
                {p.name}
              </option>
            ))}
          </select>
          <div className="hidden md:flex gap-2 overflow-x-auto pb-2">
            {siblings.map((p) => (
              <Link
                aria-current={p.key === k ? "page" : undefined}
                ref={p.key === k ? revealCurrent : undefined}
                className={"btn " + (p.key === k ? "selected" : "")}
                key={p.key}
                to={"/academic/" + p.key}
              >
                {p.name}
              </Link>
            ))}
          </div>
=======
        <nav className="flex gap-2 overflow-x-auto pb-3 mb-2">
          {siblings.map((p) => (
            <Link
              className={"btn " + (p.key === k ? "selected" : "")}
              key={p.key}
              to={"/academic/" + p.key}
            >
              {p.name}
            </Link>
          ))}
>>>>>>> Stashed changes
        </nav>
      )}
      {!year && !["academic_years", "settings", "branches"].includes(k) ? (
        <State error="Create an academic year first." />
      ) : resource.area ? (
        <Operations key={suffix} {...props} />
      ) : k === "settings" ? (
        <Settings {...props} />
      ) : k === "attendance" ? (
        <Attendance {...props} />
      ) : (
        <Directory {...props} />
      )}
    </div>
  );
}

const cols = {
  students:
    "first_name last_name admission_number class_section parent_contact admission_date enrollment_status",
  teachers:
    "employee_id employee_code qualifications subjects experience_years employment_status",
  admissions:
    "application_number applicant_first_name applicant_last_name applied_class_id parent_name application_status verification_status",
  exam_results:
    "student_id exam_name subject_name marks_obtained max_marks grade_label result_status approval_status",
  exams: "exam_name exam_type start_date end_date status",
  timetable_substitutions:
    "timetable_slot_id substitute_teacher_id substitution_date status",
};
const days = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];
function Directory({ resource, suffix, version }: any) {
  const k = resource.key;
  const url = (key) => "/academic/records/" + key + suffix;
  const { data, error } = useData("records/" + k + suffix, version);
  const [search, query] = useState(""),
    [filters, filter] = useState<any>({}),
    [sort, order] = useState(""),
    [desc, reverse] = useState(false);
  const [view, mode] = useState(k === "timetable_slots" ? "Week" : "Table"),
    [page, go] = useState(0);
  const [editing, edit] = useState<any>(null),
    [detail, show] = useState(null);
  const location = useLocation();
  useEffect(() => {
    const id = new URLSearchParams(location.search).get("record");
    if (id && data) show(data.rows.find((r) => r.id === id) || null);
  }, [location.key, !!data]);
  if (!data) return <State error={error} />;
  const { fields } = data;
  const rows = data.rows.map((row) => ({ ...row }));
  const options = Object.fromEntries(
    fields
      .filter((f) => f.options)
      .map((f) => [
        f.key,
        new Map(f.options.map((o) => [String(o.id), o.label])),
      ]),
  );
  function display(f, v) {
    if (v == null) return "—";
    if (f === "day_of_week") return days[Number(v) - 1];
    if (typeof v === "boolean") return v ? "Yes" : "No";
    return String(
      options[f]?.get(String(v)) ?? (f.endsWith("_id") ? "—" : v),
    ).replaceAll("_", " ");
  }
  const columns = (cols[k]?.split(" ") || [...fields.map((f) => f.key)]).filter(
    (f) =>
      !["user_id", "medical_summary", "allergies", "photo_url"].includes(f) &&
      (!rows.length || f in rows[0]),
  );
  if (k === "students") {
    for (const row of rows) row.class_name = row.class_section?.split(" / ")[0];
  }
  const categories = Array.from(
    new Set([
      ...fields.map((f) => f.key),
      ...columns,
      ...(k === "students" ? ["class_name"] : []),
    ]),
  ).filter(
    (f: string) =>
      (k === "students" && f === "class_name") ||
      /status|^is_active|section_id|class_id|subject_id|teacher_id|classroom_id|department_id|exam_id|student_id|^kind$/.test(
        f,
      ),
  );
  const filtered = rows.filter(
    (r) =>
      Object.entries(filters).every(([f, v]) => !v || String(r[f]) === v) &&
      Object.entries(r).some(([f, v]) =>
        display(f, v).toLowerCase().includes(search.toLowerCase()),
      ),
  );
  if (sort)
    filtered.sort(
      (a, b) =>
        (desc ? -1 : 1) *
        display(sort, a[sort]).localeCompare(
          display(sort, b[sort]),
          undefined,
          { numeric: true },
        ),
    );
  const size = 12,
    last = Math.max(0, Math.ceil(filtered.length / size) - 1),
    current = Math.min(page, last);
  const visible = filtered.slice(current * size, (current + 1) * size);
  const views = [
    "Table",
    ...({
      admissions: ["Kanban"],
      teachers: ["Cards"],
      timetable_slots: ["Week"],
      exam_results: ["Report"],
    }[k] || []),
  ];
  const status = (f) => /status|^is_active/.test(f);
  function csv() {
    const lines = [
      columns.map(human),
      ...filtered.map((r) => columns.map((f) => display(f, r[f]))),
    ];
    const blob = new Blob(
      [
        lines
          .map((row) =>
            row
              .map(
                (v) =>
                  '"' +
                  String(v)
                    .replace(/^([=+@\-\t\r])/, "'$1")
                    .replaceAll('"', '""') +
                  '"',
              )
              .join(","),
          )
          .join("\r\n"),
      ],
      { type: "text/csv" },
    );
    const a = document.createElement("a");
    a.download = k + ".csv";
    a.href = URL.createObjectURL(blob);
    a.click();
    URL.revokeObjectURL(a.href);
  }
  const actions = (r) => (
    <div className="flex gap-2">
      <Action
        title="View details"
        aria-label="View details"
        onClick={() => show(r)}
      >
        <Eye size={15} />
      </Action>
      {resource.write &&
        k !== "timetable_substitutions" &&
        (!r.application_status ||
          ["draft", "submitted"].includes(r.application_status)) &&
        !["approved", "published"].includes(r.approval_status || r.status) && (
          <Action title="Edit" aria-label="Edit" onClick={() => edit(r)}>
            <Pencil size={15} />
          </Action>
        )}
    </div>
  );
  const stage = (r) =>
    ({
      draft: "Enquiry",
      submitted: "Application",
      under_review: "Verification",
      approved: r.admission_fee_paid ? "Fee processed" : "Approval",
      enrolled: "Enrolled",
    })[r.application_status] || human(r.application_status);
  const groupBy = (items, fn) =>
    Array.from(new Set<string>(items.map(fn))).map((label) => [
      label,
      items.filter((r) => fn(r) === label),
    ]);
  const boards =
    view === "Week"
      ? days.map((day, i) => [
          day,
          filtered
            .filter((r) => r.day_of_week === i + 1)
            .sort((a, b) => a.start_time.localeCompare(b.start_time)),
        ])
      : view === "Report"
        ? groupBy(
            filtered,
            (r) => display("student_id", r.student_id) + " · " + r.exam_name,
          )
        : view === "Kanban"
          ? groupBy(filtered, stage)
          : [["", visible]];
  return (
    <>
      <Header
        title={resource.name}
        subtitle={filtered.length + " records in this selection"}
      >
        {k === "students" && filtered.length > 0 && (
          <Action onClick={csv}>
            <Download size={16} />
            Export CSV
          </Action>
        )}
        {resource.write && (
          <Action primary onClick={() => edit({})}>
            <Plus size={16} />
            Add record
          </Action>
        )}
      </Header>
      {["admissions", "exams", "exam_results"].includes(k) && (
        <div className="flex flex-wrap gap-3 mb-5">
          {groupBy(rows, (r) =>
            k === "admissions"
              ? stage(r)
              : human(r.status || r.approval_status),
          ).map(([name, items]) => (
            <div key={name} className="panel px-4 py-3">
              <span className="sub">{name}</span>{" "}
              <strong className="ml-3">{items.length}</strong>
            </div>
          ))}
        </div>
      )}
      <section className="panel min-w-0 overflow-hidden">
        <div className="flex items-center flex-wrap gap-2 p-4 border-b line">
          <label className="flex gap-2 items-center min-w-0">
            <Search size={17} />
            <input
              className="field w-full"
              type="search"
              value={search}
              placeholder="Search records"
              onChange={(e) => {
                query(e.target.value);
                go(0);
              }}
            />
          </label>
          {categories.map((f: string) => (
            <select
              key={f}
              aria-label={human(f)}
              className="field"
              value={filters[f] || ""}
              onChange={(e) => {
                filter({ ...filters, [f]: e.target.value });
                go(0);
              }}
            >
              <option value="">{human(f)} · All</option>
              {Array.from(
                new Set<any>(rows.map((r) => r[f]).filter((v) => v != null)),
              ).map((v) => (
                <option key={String(v)} value={String(v)}>
                  {display(f, v)}
                </option>
              ))}
            </select>
          ))}
          {views.length > 1 && (
            <div className="ml-auto flex gap-1">
              {views.map((v) => (
                <Action
                  key={v}
                  className={view === v ? "selected" : ""}
                  onClick={() => mode(v)}
                >
                  {v}
                </Action>
              ))}
            </div>
          )}
        </div>
        {!filtered.length ? (
          <State empty />
        ) : view === "Table" ? (
          <div className="overflow-x-auto">
            <table className="gridtable">
              <thead>
                <tr>
                  {columns.map((f) => (
                    <th key={f}>
                      <button
                        className="flex items-center gap-1"
                        onClick={() => {
                          reverse(sort === f && !desc);
                          order(f);
                        }}
                      >
                        {human(f)}
                        <ArrowUpDown size={13} />
                      </button>
                    </th>
                  ))}
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {visible.map((r) => (
                  <tr key={r.id}>
                    {columns.map((f, i) => (
                      <td key={f} title={display(f, r[f])}>
                        {status(f) ? (
                          <Badge value={r[f]} />
                        ) : i ? (
                          display(f, r[f])
                        ) : (
                          <button
                            className="flex items-center gap-2 font-semibold"
                            onClick={() => show(r)}
                          >
                            {k === "students" &&
                              (r.photo_url ? (
                                <img
                                  alt=""
                                  className="w-8 h-8 rounded-full object-cover"
                                  src={r.photo_url}
                                />
                              ) : (
                                <UserRound size={17} />
                              ))}
                            {display(f, r[f])}
                          </button>
                        )}
                      </td>
                    ))}
                    <td>{actions(r)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div
            className={
              view === "Cards" ? "p-4" : "flex overflow-x-auto p-4 gap-3"
            }
          >
            {boards.map(([name, items]) => (
              <div
                key={name}
                className={
                  view === "Cards"
                    ? "grid md:grid-cols-2 xl:grid-cols-3 gap-3"
                    : "w-64 shrink-0 space-y-3"
                }
              >
                {name && (
                  <h3 className="title">
                    {name} · {items.length}
                  </h3>
                )}
                {view === "Report" && (
                  <div className="badge">
                    Total{" "}
                    {items.reduce(
                      (sum, r) => sum + Number(r.marks_obtained),
                      0,
                    )}{" "}
                    / {items.reduce((sum, r) => sum + Number(r.max_marks), 0)}
                  </div>
                )}
                {items.map((r, i) => (
                  <article
                    key={r.id}
                    className="panel p-4 space-y-2"
                    style={{
                      borderTop:
                        "3px solid " +
                        ["#4f46e5", "#16a34a", "#d97706", "#818cf8"][i % 4],
                    }}
                  >
                    {columns.map((f) => (
                      <p key={f} className="text-sm">
                        <span className="sub">{human(f)} </span>
                        {display(f, r[f])}
                      </p>
                    ))}
                    {actions(r)}
                  </article>
                ))}
              </div>
            ))}
          </div>
        )}
        {["Table", "Cards"].includes(view) && (
          <footer className="flex items-center justify-end gap-3 p-3">
            <span className="sub">
              Page {current + 1} of {last + 1}
            </span>
            <Action
              aria-label="Previous page"
              disabled={!current}
              onClick={() => go(current - 1)}
            >
              <ChevronLeft size={16} />
            </Action>
            <Action
              aria-label="Next page"
              disabled={current === last}
              onClick={() => go(current + 1)}
            >
              <ChevronRight size={16} />
            </Action>
          </footer>
        )}
      </section>
      {editing && (
        <RecordForm
          {...{ resource, fields, url }}
          row={editing}
          close={() => edit(null)}
        />
      )}
      {detail && (
        <Details
          {...{ resource, suffix, display }}
          row={detail}
          close={() => show(null)}
        />
      )}
    </>
  );
}

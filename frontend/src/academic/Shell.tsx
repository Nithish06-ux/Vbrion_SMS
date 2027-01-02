import { Wallet, BriefcaseBusiness, Banknote } from "lucide-react";
import React, { createContext, useContext, useState, useEffect } from "react";
import { NavLink, useLocation, useNavigate } from "react-router-dom";
import {
  Bell,
  BookOpen,
  CalendarDays,
  ChevronDown,
  ClipboardCheck,
  Contact,
  FileCheck2,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  PanelLeft,
  Search,
  Settings,
  Sun,
  UserPlus,
  Users,
  School,
  X,
  Grid2X2,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { MODULES } from "../config/modules";
import { canAccessModule } from "../config/rbacConfig";
import { Action, Modal, useData, State } from "./shared";
const Context = createContext<any>(null);
export const useSchool = () => useContext(Context);
const groups: any = {
  "School configuration": School,
  "Academic master": BookOpen,
  Teachers: Contact,
  Admissions: UserPlus,
  Students: GraduationCap,
  Parents: Users,
  Attendance: ClipboardCheck,
  Timetable: CalendarDays,
  Examinations: FileCheck2,
  Finance: Wallet,
  "Human resources": BriefcaseBusiness,
  Payroll: Banknote,
  "School operations": Grid2X2,
  Transport: Grid2X2,
  Hostel: School,
  Library: BookOpen,
  Inventory: ClipboardCheck,
  "Gate pass": FileCheck2,
  Communication: Contact,
  Settings: Settings,
  "Other modules": Grid2X2,
};
export const replaced: any = {
  transport: "transport_vehicles",
  hostel: "hostel_buildings",
  library: "library_books",
  inventory: "inventory_items",
  gatepass: "gatepass_visitors",
  fees: "finance_invoices",
  hr_payroll: "hr_attendance",
  tenant_settings: "settings",
  student_lifecycle: "students",
  attendance: "attendance",
  exams: "exams",
  admissions: "admissions",
  timetable: "timetable_slots",
};
export default function Shell({ children }: any) {
  const { user, logout, selectedChild, childrenList, setSelectedChildId } =
    useAuth();
  const [version, refresh] = React.useReducer((x) => x + 1, 0);
  const [open, toggle] = useState(false),
    [compact, collapse] = useState(false);
  const [dark, theme] = useState(localStorage.getItem("erp-theme") === "dark");
  const [dialog, show] = useState(""),
    [query, search] = useState("");
  const navigate = useNavigate(),
    loc = useLocation();
  const key = user.tenantId + ":" + user.id;
  const [branch, setB] = useState(
    () =>
      user.branches.find((b) => b.id === sessionStorage.getItem(key + "branch"))
        ?.id ||
      user.branches[0]?.id ||
      "",
  );
  const [selected, setY] = useState(sessionStorage.getItem(key + "year"));
  const { data, error } = useData(
    user.isPlatformAdmin ? "" : "context?branch=" + branch,
    version,
  );
  const year =
    data?.years.find((y) => y.id === selected)?.id || data?.years[0]?.id || "";
  const pages = [...(data?.pages || []), ...(data?.operations || [])];
  const [term, setTerm] = useState("");
  useEffect(() => {
    const id = setTimeout(() => setTerm(query.trim()), 250);
    return () => clearTimeout(id);
  }, [query]);
  const { data: results, error: searchError } = useData(
    dialog === "Search" && term.length >= 2 && year
      ? "search?branch=" +
          branch +
          "&year=" +
          year +
          "&q=" +
          encodeURIComponent(term)
      : "",
    version,
  );
  const path = (p: string) => (p.startsWith("/") ? p : "/academic/" + p);
  const links = [
    ...pages,
    ...(process.env.NODE_ENV === "development" && !user.isPlatformAdmin
      ? [
          {
            name: "Demo overview",
            key: user.dashboardPath.replace("/dashboard", "/overview"),
            group: "Other modules",
          },
        ]
      : []),
    ...(user.role === "ADMIN" && user.backendPermissions.includes("users.read")
      ? [{ name: "User management", key: "/admin/users", group: "Settings" }]
      : []),
    ...MODULES.filter(
      (m) =>
        !replaced[m.key] &&
        user.activeModules.includes(m.key) &&
        canAccessModule(user.role, m.key),
    ).map((m) => ({ name: m.name, key: m.route, group: "Other modules" })),
  ];
  const [notice, notify] = useState("");
  useEffect(() => {
    if (notice) {
      const id = setTimeout(() => notify(""), 5000);
      return () => clearTimeout(id);
    }
  }, [notice]);
  useEffect(() => {
    toggle(false);
    show("");
  }, [loc.pathname]);
  const nav = (
    <div className="rail flex flex-col h-full">
      <div className="flex items-center gap-3 px-4 h-20 border-b border-white/10 shrink-0">
        {data?.logo ? (
          <img src={data.logo} alt="" className="w-9 h-9 rounded" />
        ) : (
          <GraduationCap size={28} className="shrink-0 text-indigo-300" />
        )}
        {!compact && (
          <div className="min-w-0">
            <strong className="block text-white">Vbrion</strong>
            <div className="truncate text-xs text-indigo-200">
              {data?.name || user.tenantName}
            </div>
          </div>
        )}
        {open && (
          <button
            className="ml-auto"
            aria-label="Close menu"
            onClick={() => toggle(false)}
          >
            <X />
          </button>
        )}
      </div>
      <nav className="p-3 flex-1 overflow-y-auto space-y-1">
        <NavLink
          onClick={() => toggle(false)}
          title="Dashboard"
          to={user.dashboardPath}
        >
          <LayoutDashboard size={18} />
          {!compact && "Dashboard"}
        </NavLink>
        {Object.entries(groups).map(([name, Icon]: any) => {
          const items = links.filter((p) => p.group === name);
          if (!items.length) return null;
          const active = items.some((p) => path(p.key) === loc.pathname);
          if (
            (items.length === 1 &&
              name !== "Other modules" &&
              name !== "Settings") ||
            compact
          )
            return (
              <NavLink
                title={name}
                key={name}
                to={path(items[0].key)}
                onClick={() => {
                  toggle(false);
                  collapse(false);
                }}
              >
                <Icon size={18} />
                {!compact && name}
              </NavLink>
            );
          return (
            <details key={name} open={active || undefined}>
              <summary>
                <Icon size={18} />
                {name}
                <ChevronDown size={14} className="ml-auto" />
              </summary>
              <div className="ml-5 border-l border-indigo-300/20 pl-2">
                {items.map((p) => (
                  <NavLink
                    key={p.key}
                    onClick={() => toggle(false)}
                    to={path(p.key)}
                  >
                    {p.name}
                  </NavLink>
                ))}
              </div>
            </details>
          );
        })}
      </nav>
      <button
        className="flex gap-3 p-5 border-t border-white/10"
        title="Logout"
        onClick={async () => {
          await logout();
          navigate("/login");
        }}
      >
        <LogOut size={18} />
        {!compact && "Logout"}
      </button>
    </div>
  );
  return (
    <Context.Provider
      value={{
        user,
        branch,
        year,
        pages,
        version,
        refresh,
        notify,
        context: data,
      }}
    >
      <div className={"erp flex " + (dark ? "dark" : "")}>
        <aside
          className={
            "hidden lg:block sticky top-0 h-screen shrink-0 " +
            (compact ? "w-[72px]" : "w-[256px]")
          }
        >
          {!open && nav}
        </aside>
        {open && (
          <Modal title="Navigation" close={() => toggle(false)}>
            {nav}
          </Modal>
        )}
        <div className="min-w-0 flex-1">
          <div
            className="sticky top-0 z-30 flex flex-wrap gap-2 items-center px-4 lg:px-7 py-3 border-b line"
            style={{ background: "var(--card)" }}
          >
            <button
              aria-label="Navigation"
              className="p-2"
              onClick={() => {
                if (innerWidth < 1024) {
                  collapse(false);
                  toggle(true);
                } else collapse(!compact);
              }}
            >
              <PanelLeft size={19} className="hidden lg:block" />
              <Menu size={19} className="lg:hidden" />
            </button>
            <div className="hidden xl:block truncate max-w-[210px] font-semibold mr-1">
              {data?.name || user.tenantName}
            </div>
            {branch && (
              <select
                className="field max-w-[160px] flex-1 sm:flex-none"
                aria-label="Branch"
                value={branch}
                onChange={(e) => {
                  sessionStorage.setItem(key + "branch", e.target.value);
                  setB(e.target.value);
                }}
              >
                {user.branches.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.branch_name}
                  </option>
                ))}
              </select>
            )}
            {year && (
              <select
                className="field"
                aria-label="Academic year"
                value={year}
                onChange={(e) => {
                  sessionStorage.setItem(key + "year", e.target.value);
                  setY(e.target.value);
                }}
              >
                {data.years.map((y) => (
                  <option key={y.id} value={y.id}>
                    {y.year_name}
                  </option>
                ))}
              </select>
            )}
            {selectedChild && (
              <select
                className="field"
                aria-label="Child"
                value={selectedChild.id}
                onChange={(e) => setSelectedChildId(e.target.value)}
              >
                {childrenList.map((c) => (
                  <option value={c.id} key={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            )}
            <div className="ml-auto flex items-center gap-1">
              {!user.isPlatformAdmin && (
                <button
                  className="btn"
                  aria-label="Search"
                  onClick={() => show("Search")}
                >
                  <Search size={16} />
                  <span className="hidden xl:inline sub">Search</span>
                </button>
              )}
              <button
                className="p-2"
                aria-label="Change theme"
                onClick={() => {
                  localStorage.setItem("erp-theme", dark ? "light" : "dark");
                  theme(!dark);
                }}
              >
                {dark ? <Sun size={19} /> : <Moon size={19} />}
              </button>
              {!user.isPlatformAdmin && (
                <button
                  className="p-2"
                  aria-label="Notifications"
                  onClick={() => show("Notifications")}
                >
                  <Bell size={19} />
                </button>
              )}
              <button
                className="w-9 h-9 rounded-full bg-indigo-100 text-indigo-800 font-semibold"
                aria-label="Profile"
                onClick={() => show("Profile")}
              >
                {user.name
                  .split(" ")
                  .map((w) => w[0])
                  .slice(0, 2)
                  .join("")}
              </button>
            </div>
          </div>
          <main
            className="p-4 lg:p-7 max-w-[1600px] mx-auto"
            key={branch + year}
          >
            {error && <State error={error} />}
            {children}
          </main>
        </div>
        {notice && (
          <button
            role="status"
            className="fixed right-5 bottom-5 bg-indigo-700 text-white p-4 rounded-xl shadow-lg z-50"
            onClick={() => notify("")}
          >
            {notice}
          </button>
        )}
        {dialog && (
          <Modal title={dialog} close={() => show("")}>
            {dialog === "Search" ? (
              <>
                <input
                  autoFocus
                  className="field w-full mb-3"
                  placeholder="Find a page or module"
                  maxLength={80}
                  value={query}
                  onChange={(e) => search(e.target.value)}
                />
                {links
                  .filter((l) =>
                    l.name.toLowerCase().includes(query.toLowerCase()),
                  )
                  .map((p) => (
                    <NavLink
                      key={p.key}
                      className="block py-2"
                      onClick={() => show("")}
                      to={path(p.key)}
                    >
                      {p.name}
                    </NavLink>
                  ))}
                {searchError && <State error={searchError} />}
                {results?.map((r) => (
                  <NavLink
                    className="block border-t line py-3"
                    key={r.id}
                    onClick={() => show("")}
                    to={path(r.page) + "?record=" + r.id}
                  >
                    {r.label} <small className="sub">{r.page}</small>
                  </NavLink>
                ))}
                {results?.length === 0 && (
                  <p className="sub">No matching records</p>
                )}
              </>
            ) : dialog === "Profile" ? (
              <>
                <strong>{user.name}</strong>
                <p>{user.email}</p>
                <p className="sub">{user.backendRoles.join(", ")}</p>
                <Action
                  className="mt-4"
                  onClick={async () => {
                    await logout();
                    navigate("/login");
                  }}
                >
                  Logout
                </Action>
              </>
            ) : data?.notifications.length ? (
              data.notifications.map((n) => (
                <div key={n.id} className="border-b line py-3">
                  <strong>{n.title}</strong>
                  <p>{n.message_body}</p>
                </div>
              ))
            ) : (
              <State empty />
            )}
          </Modal>
        )}
      </div>
    </Context.Provider>
  );
}

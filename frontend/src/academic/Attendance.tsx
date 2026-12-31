import { useState, useEffect, useRef } from "react";
import { openDB } from "idb";
import { CloudUpload, History, RefreshCw } from "lucide-react";
import {
  Action,
  api,
  Badge,
  Header,
  human,
  message,
  Modal,
  State,
  today,
  useData,
} from "./shared";
import { useSchool } from "./Shell";

const store = openDB("vbrion-attendance", 1, {
  upgrade(db) {
    db.createObjectStore("pending", { keyPath: "id" });
  },
});
const labels = {
  present: "Present",
  absent: "Absent",
  late: "Late",
  excused: "Approved leave",
};
function HistoryPanel({ id, suffix, close }: any) {
  const { data, error } = useData(
    "attendance/history" + suffix + "&student=" + id,
  );
  return (
    <Modal title="Student attendance history" close={close}>
      {data?.length ? (
        data.map((r, i) => (
          <p key={i} className="py-3 border-b line">
            {r.attendance_date} ·{" "}
            {r.period_number ? "Period " + r.period_number : "Daily"} ·{" "}
            {labels[r.status] || human(r.status)} · Notification{" "}
            {human(r.notification_status)}
          </p>
        ))
      ) : (
        <State empty={!!data} error={error} />
      )}
    </Modal>
  );
}
export default function Attendance({ resource, suffix, version }: any) {
  const { user, refresh, notify } = useSchool();
  const [day, date] = useState(today()),
    [period, slot] = useState(""),
    [section, select] = useState(""),
    [search, query] = useState("");
  const [marks, set] = useState<any>({}),
    [history, show] = useState(""),
    [pending, count] = useState(0),
    [error, fail] = useState(""),
    [busy, wait] = useState(false);
  const [page, go] = useState(0);
  const owner = user.tenantId + ":" + user.id + ":" + suffix;
  const path =
    "attendance" + suffix + "&day=" + day + (period ? "&period=" + period : "");
  const { data, error: loadError } = useData(path, version);
  const lock = useRef(false);
  const queued = async () =>
    (await (await store).getAll("pending"))
      .filter((q) => q.owner === owner)
      .sort((a, b) => a.time - b.time);
  async function sync() {
    if (lock.current) return;
    lock.current = true;
    wait(true);
    fail("");
    try {
      const db = await store,
        items = await queued();
      count(items.length);
      for (const item of items) {
        await api.post("/academic/attendance" + suffix, item.body);
        await db.delete("pending", item.id);
        count((await queued()).length);
      }
      if (items.length) {
        notify("Attendance synchronized");
        set({});
        refresh();
      }
    } catch (e) {
      fail(
        e.response
          ? message(e)
          : "Unable to sync. Saved on this device for retry.",
      );
    } finally {
      lock.current = false;
      wait(false);
    }
  }
  useEffect(() => {
    if (!resource.write) return;
    sync();
    window.addEventListener("online", sync);
    const timer = setInterval(() => {
      if (navigator.onLine) sync();
    }, 60000);
    return () => {
      window.removeEventListener("online", sync);
      clearInterval(timer);
    };
  }, [owner]);
  useEffect(() => {
    set({});
    go(0);
  }, [day, period, section]);
  const group = (data || []).filter(
    (r) => !section || section === r.section_id,
  );
  const filtered = group.filter((r) =>
    r.name.toLowerCase().includes(search.toLowerCase()),
  );
  const status = (r) => marks[r.id] || r.status || "";
  async function submit() {
    const entries = group.filter(
      (r) => marks[r.id] && marks[r.id] !== r.status,
    );
    if (!entries.length) {
      fail("Choose at least one changed status.");
      return;
    }
    if (!confirm("Submit " + entries.length + " changes for " + day + "?"))
      return;
    const id = crypto.randomUUID();
    const body = {
      actor_id: user.id,
      request_id: id,
      date_marked: day,
      period: period ? Number(period) : null,
      section_id: section,
      marks: Object.fromEntries(entries.map((r) => [r.id, marks[r.id]])),
      versions: Object.fromEntries(
        entries.filter((r) => r.updated_at).map((r) => [r.id, r.updated_at]),
      ),
    };
    try {
      await (await store).put("pending", { owner, id, time: Date.now(), body });
      await sync();
    } catch (e) {
      fail(
        "Could not save offline. Keep this register open and enable device storage.",
      );
    }
  }
  return (
    <>
      <Header
        title="Attendance"
        subtitle={
          resource.write
            ? pending + " queued on this device"
            : "Attendance history and daily reports"
        }
      >
        {resource.write && (
          <Action disabled={busy} onClick={sync}>
            <RefreshCw size={15} />
            Retry sync
          </Action>
        )}
        {pending > 0 && (
          <Action
            onClick={async () => {
              if (
                confirm(
                  "Discard all unsynced entries for this branch and year on this device?",
                )
              ) {
                for (const q of await queued())
                  await (await store).delete("pending", q.id);
                count(0);
                fail("");
                set({});
                refresh();
              }
            }}
          >
            Discard queue
          </Action>
        )}
      </Header>
      <div className="panel p-4 flex flex-wrap gap-3 mb-4">
        <input
          className="field"
          aria-label="Date"
          type="date"
          max={today()}
          value={day}
          onChange={(e) => date(e.target.value)}
        />
        <input
          className="field w-40"
          aria-label="Period number"
          placeholder="Daily · all day"
          type="number"
          min="1"
          max="40"
          value={period}
          onChange={(e) => slot(e.target.value)}
        />
        <select
          className="field"
          aria-label="Class and section"
          value={section}
          onChange={(e) => select(e.target.value)}
        >
          <option value="">All sections</option>
          {Array.from(
            new Map<string, string>(
              (data || []).map((r) => [r.section_id, r.section]),
            ),
          ).map(([id, label]) => (
            <option key={id} value={id}>
              {label}
            </option>
          ))}
        </select>
        <input
          className="field"
          placeholder="Search students"
          value={search}
          onChange={(e) => {
            query(e.target.value);
            go(0);
          }}
        />
      </div>
      <div className="flex flex-wrap gap-3 mb-4">
        {Object.entries({ ...labels, "": "Not marked" }).map(([v, l]) => (
          <span className="badge" key={v}>
            {l} · {group.filter((r) => status(r) === v).length}
          </span>
        ))}
      </div>
      {error && (
        <div role="alert" className="bad mb-3">
          {error}
        </div>
      )}
      {resource.write && (
        <div className="flex gap-2 flex-wrap mb-3">
          {section ? (
            <>
              <select
                className="field"
                aria-label="Bulk attendance"
                value=""
                onChange={(e) =>
                  set({
                    ...marks,
                    ...Object.fromEntries(
                      filtered.map((r) => [r.id, e.target.value]),
                    ),
                  })
                }
              >
                <option value="">Mark all filtered students...</option>
                {Object.entries(labels).map(([v, l]) => (
                  <option key={v} value={v}>
                    {l}
                  </option>
                ))}
              </select>
              <Action disabled={busy || !!pending} primary onClick={submit}>
                <CloudUpload size={16} />
                Submit register
              </Action>
            </>
          ) : (
            <p className="sub">Choose a section to mark attendance.</p>
          )}
        </div>
      )}
      {!filtered.length ? (
        <State error={loadError} empty={!!data} />
      ) : (
        <div className="panel overflow-x-auto">
          <table className="gridtable">
            <thead>
              <tr>
                {[
                  "Student",
                  "Class",
                  "Status",
                  "Absence notice",
                  "History",
                ].map((x) => (
                  <th key={x}>{x}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtered.slice(page * 25, page * 25 + 25).map((r) => (
                <tr key={r.id}>
                  <td>
                    {r.roll_number ? r.roll_number + " · " : ""}
                    {r.name}
                  </td>
                  <td>{r.section}</td>
                  <td>
                    {resource.write && section ? (
                      <select
                        className="field"
                        aria-label={r.name}
                        value={status(r)}
                        onChange={(e) =>
                          set({ ...marks, [r.id]: e.target.value })
                        }
                      >
                        <option value="">Not marked</option>
                        {Object.entries(labels).map(([v, l]) => (
                          <option key={v} value={v}>
                            {l}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <Badge
                        value={
                          labels[r.status] || human(r.status || "Not marked")
                        }
                      />
                    )}
                  </td>
                  <td>{human(r.notification_status)}</td>
                  <td>
                    <Action
                      aria-label="Attendance history"
                      onClick={() => show(r.id)}
                    >
                      <History size={16} />
                    </Action>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {filtered.length > 25 && (
            <div className="flex gap-3 p-3">
              <Action disabled={!page} onClick={() => go(page - 1)}>
                Previous
              </Action>
              <Action
                disabled={filtered.length <= (page + 1) * 25}
                onClick={() => go(page + 1)}
              >
                Next
              </Action>
            </div>
          )}
        </div>
      )}
      {history && (
        <HistoryPanel id={history} suffix={suffix} close={() => show("")} />
      )}
    </>
  );
}

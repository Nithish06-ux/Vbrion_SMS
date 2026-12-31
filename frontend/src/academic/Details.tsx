import { useState } from "react";
import { Action, api, human, message, Modal, State, useData } from "./shared";
import { useSchool } from "./Shell";

export function FileList({ row, resource, suffix, rows, done }: any) {
  const [error, set] = useState("");
  const path = "/academic/files/" + resource.key + "/" + row.id;
  async function upload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    const form = new FormData();
    form.append("file", file);
    try {
      await api.post(path + suffix, form);
      done("Uploaded document");
    } catch (e) {
      set(message(e));
    }
  }
  async function download(r) {
    try {
      const res = await api.get(path + "/" + r.id + suffix, {
        responseType: "blob",
      });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(res.data);
      a.download = r.filename;
      a.click();
      URL.revokeObjectURL(a.href);
    } catch (e) {
      set(message(e));
    }
  }
  return (
    <div className="space-y-3">
      {rows.map((r) => (
        <Action key={r.id} onClick={() => download(r)}>
          {r.filename}
        </Action>
      ))}
      {resource.write &&
        (resource.key === "students" ||
          ["draft", "submitted"].includes(row.application_status)) && (
          <label className="grid gap-2">
            Upload PDF, JPEG or PNG · 5 MB maximum
            <input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg"
              onChange={upload}
            />
          </label>
        )}
      {!rows.length && <State empty />}
      {error && <p className="bad">{error}</p>}
    </div>
  );
}

export default function Details({
  row,
  resource,
  suffix,
  display,
  close,
}: any) {
  const { version, user, notify, refresh } = useSchool();
  const k = resource.key;
  const [tab, choose] = useState("Overview"),
    [error, set] = useState(""),
    [busy, wait] = useState(false);
  const [section, select] = useState(""),
    [number, change] = useState("");
  const profile = ["students", "teachers", "parents", "admissions"].includes(k);
  const { data, error: loadError } = useData(
    profile ? "profiles/" + k + "/" + row.id + suffix : "",
    version,
  );
  const done = (s) => {
    close();
    refresh();
    notify(s);
  };
  const actions = [];
  if (k === "admissions") {
    if (user.role === "PRINCIPAL" && row.application_status === "under_review")
      actions.push("approve", "reject");
    if (resource.write) {
      const action = {
        draft: "submit",
        submitted: "verify",
        approved: row.admission_fee_paid ? "enroll" : "paid",
      }[row.application_status];
      if (action) actions.push(action);
    }
  }
  if (k === "exams" && resource.write && row.status !== "published")
    actions.push(row.status === "approved" ? "publish" : "approve");
  if (
    k === "timetable_substitutions" &&
    user.role === "PRINCIPAL" &&
    row.status === "pending"
  )
    actions.push("approve");
  async function act(action) {
    if (
      !confirm(
        action === "paid"
          ? "Confirm admission fee payment was received?"
          : human(action) + " this record?",
      )
    )
      return;
    wait(true);
    const url =
      k === "admissions"
        ? "admissions/" + row.id + "/advance"
        : k === "exams"
          ? "exams/" + row.id + "/" + action
          : "substitutions/" + row.id + "/approve";
    try {
      await api.post("/academic/" + url + suffix, {
        action,
        section_id: section || null,
        admission_number: number || null,
      });
      done("Workflow updated");
    } catch (e) {
      set(message(e));
    } finally {
      wait(false);
    }
  }
  const tabs = { Overview: [row], ...data };
  const labels = Object.keys(tabs).filter((t) => t !== "Available sections");
  return (
    <Modal title={resource.name + " · Details"} close={close}>
      {profile && !data && <State error={loadError} />}
      {labels.length > 1 && (
        <div className="flex gap-2 mb-5 flex-wrap">
          {labels.map((t) => (
            <Action
              className={t === tab ? "selected" : ""}
              key={t}
              onClick={() => choose(t)}
            >
              {t}
            </Action>
          ))}
        </div>
      )}
      {tab === "Documents" ? (
        <FileList {...{ row, resource, suffix, rows: tabs[tab], done }} />
      ) : tabs[tab]?.length ? (
        tabs[tab].map((r, i) => (
          <dl className="grid sm:grid-cols-2 gap-3 border-t line py-4" key={i}>
            {Object.entries(r)
              .filter(
                ([f]) => !["id", "user_id", "converted_student_id"].includes(f),
              )
              .map(([f, v]) => (
                <div key={f}>
                  <dt className="sub">{human(f)}</dt>
                  <dd className="mt-1 font-medium break-words">
                    {display(f, v)}
                  </dd>
                </div>
              ))}
          </dl>
        ))
      ) : (
        <State empty />
      )}
      {actions.includes("enroll") && (
        <div className="flex gap-2 flex-wrap">
          <select
            className="field"
            aria-label="Enrollment section"
            onChange={(e) => select(e.target.value)}
          >
            <option value="">Choose section</option>
            {data?.["Available sections"]?.map((s) => (
              <option key={s.id} value={s.id}>
                {s.label}
              </option>
            ))}
          </select>
          <input
            className="field"
            placeholder="Admission number"
            value={number}
            onChange={(e) => change(e.target.value)}
          />
        </div>
      )}
      {error && (
        <p className="bad my-3" role="alert">
          {error}
        </p>
      )}
      <div className="flex gap-2 mt-4">
        {actions.map((a) => (
          <Action primary key={a} disabled={busy} onClick={() => act(a)}>
            {{
              paid: "Confirm fee received",
              verify: "Verify documents",
              submit: "Submit application",
            }[a] || human(a)}
          </Action>
        ))}
      </div>
    </Modal>
  );
}

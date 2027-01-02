import { useState } from "react";
import {
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";
import { useSchool } from "./Shell";
import {
  Action,
  State,
  api,
  useData,
  Modal,
  human,
  message,
  Badge,
} from "./shared";

export default function Operations({ resource, suffix, version }: any) {
  const { notify, refresh } = useSchool();
  const [matrix, showCode] = useState<boolean[][]>([]);
  const [scan, setScan] = useState("");
  async function gate(id?: string) {
    if (busy) return;
    setBusy(true);
    try {
      const {data} = await api.post("/gatepass/" + (id ? "token/" + id : "scan/verify") + suffix, id ? {} : {token: scan});
      if (id) showCode(data.matrix);
      else {setScan(""); showCode([]); notify(data.accepted ? "Exit recorded" : "Pass invalid, expired or already used"); refresh();}
    } catch (err) {fail(message(err));}
    finally {setBusy(false);}
  }
  const [editing, edit] = useState<any>(null);
  const [offset, page] = useState(0),
    [modal, open] = useState(false),
    [busy, setBusy] = useState(false),
    [error, fail] = useState(""),
    [filters, set] = useState<Record<string, string>>({});
  const path = "/" + resource.area + "/" + resource.route;
  const query =
    suffix +
    "&" +
    new URLSearchParams(Object.entries(filters).filter(([, v]) => v));
  const result = useData(path + query + "&offset=" + offset, version);
  const { rows, total, metrics, fields, charts, actions } = result.data || {};
  function filter(k: string, v: string) {
    page(0);
    set({ ...filters, [k]: v });
  }
  async function save(body: any, url = path) {
    if (busy || !window.confirm("Confirm this transaction?")) return;
    setBusy(true);
    fail("");
    try {
      if (editing && modal)
        await api.put(path + "/" + editing.id + suffix, body);
      else await api.post(url + suffix, body);
      open(false);
      refresh();
      notify("Saved successfully");
    } catch (e) {
      fail(message(e));
    } finally {
      setBusy(false);
    }
  }
  async function checkout(id: string) {
    setBusy(true);
    try {
      if (!(window as any).Razorpay)
        await new Promise((resolve, reject) => {
          const script = document.createElement("script");
          script.src = "https://checkout.razorpay.com/v1/checkout.js";
          script.onload = resolve;
          script.onerror = reject;
          document.head.appendChild(script);
        });
      const { data } = await api.post(
        "/finance/razorpay/orders/" + id + suffix,
        {},
      );
      new (window as any).Razorpay({
        ...data,
        name: "Vbrion · Test payment",
        handler: () => {
          notify("Awaiting verified payment. Reload after confirmation.");
          refresh();
        },
      }).open();
    } catch (e) {
      notify(message(e));
    } finally {
      setBusy(false);
    }
  }
  async function download(ext: string, id = "") {
    try {
      const r = await api.get(
        ext === "download"
          ? path + "/" + id + "/download" + suffix
          : path + "/export/" + ext + query + (id ? "&record=" + id : ""),
        { responseType: "blob" },
      );
      const a = document.createElement("a");
      a.href = URL.createObjectURL(r.data);
      a.download = resource.key + "." + (ext === "download" ? "pdf" : ext);
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 30000);
    } catch {
      notify("Could not export these records.");
    }
  }
  const columns = Object.keys(rows?.[0] || {}).filter(
    (k) => k !== "id" && !k.endsWith("_id"),
  );
  return (
    <div className="space-y-4">
      <header className="flex flex-wrap items-center gap-2">
        <h1 className="title mr-auto">{resource.name}</h1>
        {fields?.length > 0 && (
          <Action
            primary
            onClick={() => {
              fail("");
              edit(null);
              open(true);
            }}
          >
            + Add record
          </Action>
        )}
        {rows?.length > 0 &&
          ["csv", "xlsx", "pdf"].map((ext) => (
            <Action key={ext} onClick={() => download(ext)}>
              {ext.toUpperCase()}
            </Action>
          ))}
      </header>
      {actions?.includes("approved:qr") && <section className="panel p-4">
        <form className="flex gap-2" onSubmit={e => { e.preventDefault(); gate(); }}>
          <input type="password" className="field" required maxLength={128} aria-label="Scan pass" placeholder="Scan pass with QR reader" value={scan} onChange={e=>setScan(e.target.value)} />
          <button disabled={busy} className="btn">Verify exit</button>
        </form>
        {matrix.length>0 && <div><svg width="240" viewBox={[-4,-4,matrix.length+8,matrix.length+8].join(" ")} role="img" aria-label="Single-use gate pass" style={{background:"white"}} shapeRendering="crispEdges">{matrix.map((row,y)=>row.map((bit,x)=>bit && <rect key={x} x={x} y={y} width="1" height="1" fill="black"/>))}</svg><button className="btn" onClick={()=>showCode([])}>Hide pass</button></div>}
      </section>}
      <div className="operations-filters">
        <label>
          Search
          <input
            className="field"
            type="search"
            value={filters.q || ""}
            onChange={(e) => filter("q", e.target.value)}
          />
        </label>
        {Object.keys(result.data?.filters || {}).length > 0 && (
          <>
            {["cls", "sec", "status"].map((k, i) => (
              <label key={k}>
                {["Class", "Section", "Status"][i]}
                <select
                  className="field"
                  value={filters[k] || ""}
                  onChange={(e) => filter(k, e.target.value)}
                >
                  <option value="">All</option>
                  {(
                    result.data.filters[k] ||
                    ["issued", "partially_paid", "paid", "overdue", "void"].map(
                      (id) => ({ id, label: human(id) }),
                    )
                  ).map((o) => (
                    <option key={o.id} value={o.id}>
                      {o.label}
                    </option>
                  ))}
                </select>
              </label>
            ))}
            {["start", "end"].map((k) => (
              <label key={k}>
                {human(k)}
                <input
                  type="date"
                  className="field"
                  value={filters[k] || ""}
                  onChange={(e) => filter(k, e.target.value)}
                />
              </label>
            ))}
          </>
        )}
      </div>
      {error && !modal && <State error={error} />}
      {!rows ? (
        <><State error={result.error} />{result.error && <button className="btn" onClick={() => refresh()}>Retry</button>}</>
      ) : (
        <>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {Object.entries(metrics).map(([k, v]) => (
              <div key={k} className="panel p-4">
                <div className="sub">{human(k)}</div>
                <strong className="text-xl break-words">
                  {Number(v).toLocaleString("en-IN", {
                    maximumFractionDigits: 2,
                  })}
                </strong>
              </div>
            ))}
          </div>
          <div className="grid lg:grid-cols-2 gap-3">
            {Object.keys(charts)
              .filter((k) => charts[k].length)
              .map((k) => (
                <div className="panel p-4 min-w-0" key={k}>
                  <h2>{human(k)}</h2>
                  <ResponsiveContainer width="100%" height={200}>
                    <BarChart
                      data={charts[k].map((r) =>
                        Object.fromEntries(
                          Object.entries(r).map(([key, value]) => [
                            key,
                            key === "label" ? value : Number(value),
                          ]),
                        ),
                      )}
                    >
                      <XAxis dataKey="label" />
                      <YAxis />
                      <Tooltip contentStyle={{ color: "#0f172a" }} />
                      {Object.keys(charts[k][0])
                        .filter((x) => x !== "label")
                        .map((x, i) => (
                          <Bar
                            key={x}
                            dataKey={x}
                            fill={["#4f46e5", "#d97706"][i]}
                          />
                        ))}
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ))}
          </div>
          {Object.keys(result.data?.activity || {}).length > 0 && (
            <div className="grid lg:grid-cols-2 gap-3">
              {Object.entries(result.data.activity).map(
                ([label, list]: any) => (
                  <article key={label} className="panel p-4">
                    <h2 className="font-semibold mb-3">{human(label)}</h2>
                    {!list.length ? (
                      <span className="sub">No matching records</span>
                    ) : (
                      list.map((item: any) => (
                        <div
                          className="flex justify-between gap-2 border-t line py-2"
                          key={item.reference}
                        >
                          <div>
                            {item.reference}
                            <div className="sub">{item.day}</div>
                          </div>
                          <strong>
                            ₹{Number(item.amount).toLocaleString("en-IN")}
                          </strong>
                        </div>
                      ))
                    )}
                  </article>
                ),
              )}
            </div>
          )}
          <div className="panel overflow-x-auto">
            {rows.length ? (
              <table className="gridtable">
                <thead>
                  <tr>
                    {columns.map((k) => (
                      <th key={k}>{human(k)}</th>
                    ))}
                    {actions.length > 0 && <th>Actions</th>}
                  </tr>
                </thead>
                <tbody>
                  {rows.map((row, i) => (
                    <tr key={row.id || i}>
                      {columns.map((k) => (
                        <td key={k}>
                          {k.endsWith("status") ? (
                            <Badge value={row[k]} />
                          ) : (
                            String(row[k] ?? "—")
                          )}
                        </td>
                      ))}
                      {actions.length > 0 && (
                        <td>
                          {actions
                            .filter(
                              (a) =>
                                (a === "checkout" &&
                                  Number(row.balance_amount) > 0 &&
                                  !["void", "draft"].includes(row.status)) ||
                                (["edit", "pdf", "download"].includes(a) &&
                                  (a !== "pdf" ||
                                    resource.route !== "recruitment" ||
                                    ["offer", "onboarded"].includes(
                                      row.status,
                                    ))) ||
                                a.startsWith(row.status + ":"),
                            )
                            .map((a) => (
                              <Action
                                key={a}
                                disabled={busy}
                                onClick={() =>
                                  a.endsWith(":qr") ? gate(row.id) : a === "edit"
                                    ? (edit(row), fail(""), open(true))
                                    : a === "checkout"
                                      ? checkout(row.id)
                                      : ["pdf", "download"].includes(a)
                                        ? download(a, row.id)
                                        : save(
                                            {},
                                            path +
                                              "/" +
                                              row.id +
                                              "/" +
                                              a.split(":")[1],
                                          )
                                }
                              >
                                {human(a.split(":").pop())}
                              </Action>
                            ))}
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <State empty />
            )}
          </div>
          <div className="flex justify-end items-center gap-3">
            <Action disabled={!offset} onClick={() => page(offset - 25)}>
              Previous
            </Action>
            {offset + rows.length} / {total}
            <Action
              disabled={offset + 25 >= total}
              onClick={() => page(offset + 25)}
            >
              Next
            </Action>
          </div>
          {modal && (
            <Modal title={resource.name} close={() => open(false)}>
              <form
                className="space-y-3"
                onSubmit={(e) => {
                  e.preventDefault();
                  const data = new FormData(e.currentTarget);
                  if (resource.route === "documents")
                    save(data, path + "/upload");
                  else save(Object.fromEntries(data));
                }}
              >
                {fields.map((f) => (
                  <label className="block" key={f.key}>
                    {human(f.key)}
                    {f.options ? (
                      <select
                        defaultValue={
                          editing
                            ? f.key === "designation"
                              ? f.options.find(
                                  (o) => o.label === editing[f.key],
                                )?.id
                              : f.key === "is_paid"
                                ? editing[f.key]
                                  ? "yes"
                                  : "no"
                                : editing[f.key]
                            : ""
                        }
                        required
                        name={f.key}
                        className="field"
                      >
                        <option value="">Choose…</option>
                        {f.options.map((o) => (
                          <option key={o.id} value={o.id}>
                            {o.label}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input
                        className="field"
                        name={f.key}
                        required
                        defaultValue={editing?.[f.key] ?? ""}
                        type={f.type === "money" ? "number" : f.type}
                        step={
                          f.type === "money"
                            ? "0.01"
                            : f.type === "time"
                              ? "1"
                              : undefined
                        }
                      />
                    )}
                  </label>
                ))}
                {error && <State error={error} />}
                <Action primary type="submit" disabled={busy}>
                  Save
                </Action>
              </form>
            </Modal>
          )}
        </>
      )}
    </div>
  );
}

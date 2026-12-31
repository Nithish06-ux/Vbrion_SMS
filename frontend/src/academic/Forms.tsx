import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { Action, api, human, message, Modal, State, useData } from "./shared";
import { useSchool } from "./Shell";
import { Save } from "lucide-react";

export function RecordForm({ resource, fields, row, close, url }: any) {
  const { notify, refresh } = useSchool();
  const [error, set] = useState("");
  const schema = z.object(
    Object.fromEntries(
      fields.map((f) => [
        f.key,
        f.type === "checkbox"
          ? z.boolean()
          : f.required
            ? z.union([z.string().trim().min(1, "Required"), z.number()])
            : z.any(),
      ]),
    ),
  );
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: Object.fromEntries(
      fields.map((f) => [
        f.key,
        row[f.key] ??
          (f.type === "checkbox"
            ? [
                "is_active",
                "is_mandatory",
                "is_class_advisor_eligible",
                "is_pass",
              ].includes(f.key)
            : ""),
      ]),
    ),
  });
  async function submit(values: any) {
    if (row.id && !confirm("Save these changes?")) return;
    try {
      const body = Object.fromEntries(
        Object.entries(values).filter(([k, v]) => v !== "" && v != null),
      );
      if (row.id) await api.put(url(resource.key + "/" + row.id), body);
      else await api.post(url(resource.key), body);
      close();
      refresh();
      notify("Record saved");
    } catch (e) {
      set(message(e));
    }
  }
  return (
    <Modal
      title={(row.id ? "Edit · " : "Add · ") + resource.name}
      close={close}
    >
      <form onSubmit={handleSubmit(submit)}>
        <div className="grid sm:grid-cols-2 gap-4">
          {fields
            .filter((f) => !f.readonly)
            .map((f) => (
              <label key={f.key} className="grid gap-1.5 text-sm content-start">
                <span>
                  {human(f.key)}
                  {f.required ? " *" : ""}
                </span>
                {f.options ? (
                  <select className="field" {...register(f.key)}>
                    <option value="">Choose...</option>
                    {f.options.map((o) => (
                      <option key={o.id} value={o.id}>
                        {String(o.label).replaceAll("_", " ")}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    className={
                      f.type === "checkbox"
                        ? "w-5 h-5 accent-indigo-600"
                        : "field"
                    }
                    {...register(f.key)}
                    type={f.type}
                    step={f.type === "number" ? "any" : undefined}
                    maxLength={500}
                  />
                )}
                {errors[f.key] && (
                  <span className="bad text-xs">
                    {String(errors[f.key].message)}
                  </span>
                )}
              </label>
            ))}
        </div>
        {error && (
          <p className="bad my-3" role="alert">
            {error}
          </p>
        )}
        <div className="flex justify-end gap-2 mt-6">
          <Action onClick={close}>Cancel</Action>
          <Action primary type="submit" disabled={isSubmitting}>
            <Save size={16} />
            {isSubmitting ? "Saving..." : "Save record"}
          </Action>
        </div>
      </form>
    </Modal>
  );
}

export function Settings({ suffix, resource }: any) {
  const { version, refresh, notify } = useSchool();
  const { data, error } = useData("settings" + suffix, version);
  const [tab, choose] = useState("Profile"),
    [err, set] = useState(""),
    [busy, pending] = useState(false);
  if (!data) return <State error={error} />;
  async function submit(e) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const body: any = {
      ...Object.fromEntries(f),
      days: f.getAll("days").map(Number),
      disabled: f.getAll("disabled"),
      auto_substitute: f.has("auto_substitute"),
      logo_url: f.get("logo_url") || null,
    };
    if (!body.days.length || body.opens >= body.closes) {
      set("Choose working days and valid opening hours.");
      return;
    }
    if (!confirm("Save school-wide settings?")) return;
    pending(true);
    try {
      await api.put("/academic/settings" + suffix, body);
      set("");
      refresh();
      notify(
        "Settings saved. Refresh your session to reload module navigation.",
      );
    } catch (e) {
      set(message(e));
    } finally {
      pending(false);
    }
  }
  const tabs = {
    Profile: ["display_name", "contact_email", "contact_phone", "address"],
    Branding: ["logo_url"],
    Board: ["education_board"],
    "Working days": [],
    Timings: ["opens", "closes"],
    Modules: [],
  };
  return (
    <section className="panel p-5">
      <div className="flex flex-wrap gap-2 mb-6">
        {Object.keys(tabs).map((t) => (
          <Action
            key={t}
            className={tab === t ? "selected" : ""}
            onClick={() => choose(t)}
          >
            {t}
          </Action>
        ))}
      </div>
      <form onSubmit={submit} className="max-w-3xl">
        <fieldset disabled={!resource.write}>
          {Object.entries(tabs).map(([k, fields]) => (
            <div
              key={k}
              className={tab === k ? "grid sm:grid-cols-2 gap-4" : "hidden"}
            >
              {fields.map((f) => (
                <label key={f} className="grid gap-2">
                  {human(f)}
                  {f === "education_board" ? (
                    <select name={f} className="field" defaultValue={data[f]}>
                      {[
                        "CBSE",
                        "ICSE",
                        "IB",
                        "STATE",
                        "OTHER",
                        "CAMBRIDGE",
                      ].map((x) => (
                        <option key={x}>{x}</option>
                      ))}
                    </select>
                  ) : (
                    <input
                      className="field"
                      name={f}
                      required={f === "display_name" || k === "Timings"}
                      type={
                        f === "logo_url"
                          ? "url"
                          : k === "Timings"
                            ? "time"
                            : f === "contact_email"
                              ? "email"
                              : "text"
                      }
                      defaultValue={
                        data[f] ??
                        ({ opens: "08:00", closes: "16:00" }[f] || "")
                      }
                    />
                  )}
                </label>
              ))}
              {k === "Working days" &&
                [
                  "Monday",
                  "Tuesday",
                  "Wednesday",
                  "Thursday",
                  "Friday",
                  "Saturday",
                  "Sunday",
                ].map((day, i) => (
                  <label key={day}>
                    <input
                      type="checkbox"
                      name="days"
                      value={i + 1}
                      defaultChecked={(data.days || [1, 2, 3, 4, 5]).includes(
                        i + 1,
                      )}
                    />{" "}
                    {day}
                  </label>
                ))}
              {k === "Timings" && (
                <label>
                  <input
                    name="auto_substitute"
                    type="checkbox"
                    defaultChecked={data.auto_substitute}
                  />{" "}
                  Automatically approve eligible substitutes
                </label>
              )}
              {k === "Modules" &&
                data.modules.map((m) => (
                  <label key={m.module_code}>
                    <input
                      type="checkbox"
                      name="disabled"
                      value={m.module_code}
                      defaultChecked={m.disabled}
                    />{" "}
                    Disable {m.module_name} · Tier {m.tier}
                  </label>
                ))}
            </div>
          ))}
        </fieldset>
        {err && <p className="bad mt-4">{err}</p>}
        {resource.write && (
          <Action className="mt-6" primary disabled={busy} type="submit">
            <Save size={16} />
            Save settings
          </Action>
        )}
      </form>
    </section>
  );
}

import React, { useEffect, useRef, useState } from "react";
import { X, Inbox, AlertCircle } from "lucide-react";
import api from "../api/axiosClient";
import { Button } from "../components/ui/button";
export { api };
export const human = (s: any) =>
  String(s ?? "—")
    .replace(/_id$/, "")
    .replaceAll("_", " ")
    .replace(/^./, (x) => x.toUpperCase());
export const today = () =>
  new Date(Date.now() - new Date().getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 10);
export const message = (e: any) =>
  typeof e.response?.data?.detail === "string"
    ? e.response.data.detail
    : e.message || "Request failed";
export function useData<T = any>(path: string, version = 0) {
  const [res, set] = useState<any>({});
  const key = path + "#" + version;
  useEffect(() => {
    let active = true;
    if (path)
      api
        .get(path.startsWith("/") ? path : "/academic/" + path)
        .then((r) => active && set({ key, data: r.data }))
        .catch((e) => active && set({ key, error: message(e) }));
    return () => {
      active = false;
    };
  }, [key]);
  return {
    data: (res.key === key ? res.data : null) as T,
    error: res.key === key ? res.error : null,
  };
}
export function State({
  error,
  empty = false,
}: {
  error?: string;
  empty?: boolean;
}) {
  return error ? (
    <div role="alert" className="panel p-5 flex gap-2 bad">
      <AlertCircle size={18} />
      {error}
    </div>
  ) : empty ? (
    <div className="p-10 sub text-center">
      <Inbox className="mx-auto mb-3" />
      No matching records
    </div>
  ) : (
    <div
      role="status"
      aria-label="Loading"
      className="panel animate-pulse h-36"
    />
  );
}
export function Action({ primary = false, className = "", ...props }: any) {
  return (
    <Button
      type="button"
      className={"btn " + (primary ? "primary " : "") + className}
      {...props}
    />
  );
}
export function Modal({ title, close, children }: any) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    d.showModal();
    return () => d.close();
  }, []);
  return (
    <dialog
      ref={ref}
      className={title === "Navigation" ? "drawer" : ""}
      aria-label={title}
      onCancel={close}
    >
      {title !== "Navigation" && (
        <div className="flex justify-between items-center mb-5">
          <h2 className="title">{title}</h2>
          <Action aria-label="Close" onClick={close}>
            <X size={16} />
          </Action>
        </div>
      )}
      {children}
    </dialog>
  );
}
export function Badge({ value }: any) {
  return (
    <span
      className={
        "badge " +
        ([
          "active",
          "approved",
          "present",
          "verified",
          "published",
          "enrolled",
          true,
        ].includes(value)
          ? "good"
          : ["pending", "draft", "late", "submitted"].includes(value)
            ? "warn"
            : "")
      }
    >
      {human(value)}
    </span>
  );
}
export function Header({ title, subtitle, children }: any) {
  return (
    <header className="flex items-center justify-between gap-3 flex-wrap mb-5">
      <div>
        <h1 className="heading">{title}</h1>
        <p className="sub mt-1">{subtitle}</p>
      </div>
      <div className="flex flex-wrap gap-2">{children}</div>
    </header>
  );
}

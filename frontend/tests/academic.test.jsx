// @vitest-environment jsdom
import React from "react";
import { beforeEach, afterEach, describe, it, expect, vi } from "vitest";
import { render, screen, cleanup, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import "fake-indexeddb/auto";
import Page from "../src/academic/Directory";
import Shell from "../src/academic/Shell";
import api from "../src/api/axiosClient";

const user = {
  id: "user",
  tenantId: "t",
  tenantName: "Test School",
  role: "ADMIN",
  name: "Test Admin",
  activeModules: [],
  backendRoles: ["admin"],
  backendPermissions: ["users.read"],
  dashboardPath: "/admin/dashboard",
  branches: [{ id: "b", branch_name: "Main" }],
};
vi.mock("../src/context/AuthContext", () => ({ useAuth: () => ({ user }) }));
vi.mock("../src/api/axiosClient", () => ({
  default: { get: vi.fn(), post: vi.fn(), put: vi.fn() },
}));
const context = {
  name: "Test School",
  notifications: [],
  years: [{ id: "y", year_name: "Year" }],
  pages: [
    { key: "classes", name: "Classes", group: "Academic master", write: true },
    { key: "attendance", name: "Attendance", group: "Attendance", write: true },
  ],
};
const record = { id: "1", class_name: "Grade 8", grade_level: 8 };
const mockRoster = [
  {
    id: "student",
    name: "Student 1",
    section_id: "section",
    section: "8 A",
    status: null,
  },
];
function mount(page) {
  return render(
    <MemoryRouter>
      <Shell>
        <Page page={page} />
      </Shell>
    </MemoryRouter>,
  );
}
beforeEach(() => {
  HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function () {
    this.open = false;
  };
  vi.spyOn(window, "confirm").mockReturnValue(true);
  api.get.mockImplementation(async (path) => ({
    data: path.includes("/search")
      ? []
      : path.includes("/context")
        ? context
        : path.includes("/attendance")
          ? mockRoster
          : {
              fields: [
                { key: "class_name", type: "text", required: true },
                { key: "grade_level", type: "number", required: false },
              ],
              rows: [record],
            },
  }));
});
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.clearAllMocks();
});

describe("Academic workspace", () => {
  it("edits a class without losing a numeric grade", async () => {
    const u = userEvent.setup();
    mount("classes");
    await u.click(await screen.findByLabelText("Edit"));
    const name = await screen.findByLabelText(/Class name/);
    await u.clear(name);
    await u.type(name, "Updated class");
    await u.click(screen.getByText("Save record"));
    await waitFor(() =>
      expect(api.put).toHaveBeenCalledWith(
        "/academic/records/classes/1?branch=b&year=y",
        { class_name: "Updated class", grade_level: 8 },
      ),
    );
  });
  it("filters, opens a form, validates and submits from the keyboard", async () => {
    const u = userEvent.setup();
    mount("classes");
    await screen.findByText("Grade 8");
    const search = screen.getByRole("searchbox");
    await u.type(search, "no match");
    expect(screen.queryByText("Grade 8")).toBeNull();
    await u.clear(search);
    const add = screen.getByText("Add record");
    add.focus();
    await u.keyboard("{Enter}");
    const input = await screen.findByLabelText(/Class name/);
    await u.click(screen.getByText("Save record"));
    await screen.findByText("Required");
    await u.type(input, "Grade 9");
    await u.keyboard("{Enter}");
    await waitFor(() =>
      expect(api.post).toHaveBeenCalledWith(
        "/academic/records/classes?branch=b&year=y",
        { class_name: "Grade 9" },
      ),
    );
  });
  it("retains the same submission ID for offline retry", async () => {
    const u = userEvent.setup();
    api.post
      .mockRejectedValueOnce(new Error("Offline"))
      .mockResolvedValueOnce({ data: {} });
    mount("attendance");
    await screen.findByText(/Student 1/);
    await u.selectOptions(
      screen.getByLabelText("Class and section"),
      "section",
    );
    await u.selectOptions(screen.getByLabelText("Bulk attendance"), "present");
    await u.click(screen.getByText("Submit register"));
    await screen.findByText(/Unable to sync/);
    await u.click(screen.getByText("Retry sync"));
    await screen.findByText("Attendance synchronized");
    expect(api.post.mock.calls[0][1].request_id).toEqual(
      api.post.mock.calls[1][1].request_id,
    );
    expect(api.post.mock.calls[1][1].marks).toEqual({ student: "present" });
  });
  it("switches themes and searches only authorized navigation", async () => {
    const u = userEvent.setup();
    const { container } = mount("classes");
    await screen.findByText("Grade 8");
    await u.click(screen.getByLabelText("Change theme"));
    expect(container.querySelector(".erp.dark")).toBeTruthy();
    await u.click(screen.getByLabelText("Search"));
    await u.type(
      screen.getByPlaceholderText("Find a page or module"),
      "classes",
    );
    expect(screen.getByRole("dialog").textContent).toContain("Classes");
    expect(screen.getByRole("dialog").textContent).not.toContain(
      "Examinations",
    );
  });
});

describe("Operations", () => {
  it.each([375, 768, 1440])(
    "provides scrollable tables and scoped forms at %i",
    async (width) => {
      window.innerWidth = width;
      const u = userEvent.setup();
      api.get.mockImplementation(async (path) => ({
        data: path.includes("/context")
          ? {
              ...context,
              operations: [
                {
                  key: "finance_categories",
                  area: "finance",
                  route: "categories",
                  name: "Fee categories",
                  group: "Finance",
                  write: true,
                },
              ],
            }
          : {
              fields: [{ key: "category_name", type: "text" }],
              rows: [{ id: "a", category_name: "Tuition" }],
              actions: [],
              filters: {},
              metrics: {},
              charts: {},
              total: 1,
            },
      }));
      api.post.mockResolvedValue({ data: { id: "new" } });
      mount("finance_categories");
      expect(
        (await screen.findByText("Tuition")).closest("table").parentElement
          .className,
      ).toContain("overflow-x-auto");
      await u.click(screen.getByText("+ Add record"));
      await u.type(screen.getByLabelText("Category name"), "School fees");
      await u.click(screen.getByText("Save"));
      await waitFor(() =>
        expect(api.post).toHaveBeenCalledWith(
          "/finance/categories?branch=b&year=y",
          { category_name: "School fees" },
        ),
      );
    },
  );
});

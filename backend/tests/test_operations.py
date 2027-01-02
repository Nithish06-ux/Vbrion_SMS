from decimal import Decimal

from test_academic import login, uuid4


def create(c, path, **values):
    r = c.post("/api/v1/" + path, json={k: str(v) for k, v in values.items()})
    assert r.status_code == 200, r.text
    return r.json()["id"]


def read(c, path, **params):
    r = c.get("/api/v1/" + path, params=params)
    assert r.status_code == 200, r.text
    return r.json()


def setup(c):
    code = uuid4().hex[:9]
    category = create(c, "finance/categories", category_code=code, category_name=code)
    cls = read(c, "finance/overview")["filters"]["cls"][0]["id"]
    return create(
        c,
        "finance/structures",
        structure_name=code,
        class_id=cls,
        fee_category_id=category,
        amount=1200,
        frequency="annual",
        due_day=10,
    )


def test_catalog():
    c, ctx = login("admin")
    assert ctx["operations"]
    for p in ctx["operations"]:
        read(c, p["area"] + "/" + p["route"])
    setup(c)
    assert (
        c.get("/api/v1/finance/categories", params={"branch": str(uuid4())}).status_code
        == 403
    )
    assert login("student")[0].get("/api/v1/finance/overview").status_code == 403


def act(c, path, id, action, code=200):
    r = c.post("/api/v1/" + path + "/" + id + "/" + action, json={})
    assert r.status_code == code, r.text


def test_finance():
    c, _ = login("admin")
    f = setup(c)
    student = read(c, "finance/assignments")["fields"][0]["options"][0]["id"]
    create(
        c,
        "finance/assignments",
        student_id=student,
        fee_structure_id=f,
        discount_amount=100,
        concession_reason="Scholarship",
    )
    inv = read(c, "finance/invoices")["rows"][0]
    assert str(inv["total_amount"]).startswith("1100")
    data = {
        "invoice_id": inv["id"],
        "amount": "150",
        "payment_method": "upi",
        "transaction_reference": uuid4().hex,
    }
    pid = create(c, "finance/collection", **data)
    assert c.post("/api/v1/finance/collection", json=data).status_code == 409
    rid = create(c, "finance/refunds", payment_id=pid, amount=100, reason="Correction")
    act(c, "finance/refunds", rid, "approve", 403)
    act(login("principal")[0], "finance/refunds", rid, "approve")
    assert float(read(c, "finance/invoices")["rows"][0]["paid_amount"]) == 50
    report = read(c, "finance/reports")
    rows = report["rows"]
    while len(rows) < report["total"]:
        batch = read(c, "finance/reports", offset=len(rows))["rows"]
        assert batch
        rows.extend(batch)
    assert rows
    assert sum(Decimal(str(r["credit"])) - Decimal(str(r["debit"])) for r in rows) == 0


def test_exports():
    c, _ = login("admin")
    for ext, magic in [("pdf", b"%PDF"), ("csv", b"\xef\xbb"), ("xlsx", b"PK")]:
        r = c.get("/api/v1/finance/categories/export/" + ext)
        assert r.status_code == 200 and r.content.startswith(magic)


def employee(c):
    code = uuid4().hex[:9]
    d = create(c, "hr/departments", dept_code=code, dept_name=code)
    j = create(c, "hr/designations", name=code)
    return create(
        c,
        "hr/employees",
        employee_code=code,
        first_name="Demo",
        last_name="Employee",
        email=code + "@example.test",
        phone="9999999999",
        joining_date="2026-04-01",
        department_id=d,
        designation=j,
        qualifications="BSc",
    )


def test_hr():
    c, _ = login("hr")
    employee(c)
    r = create(
        c,
        "hr/recruitment",
        position="Tutor",
        candidate="Candidate",
        email=uuid4().hex + "@example.test",
        interview_at="2026-12-31T09:00",
    )
    for stage in ["application", "screening", "interview", "selection", "offer"]:
        act(c, "hr/recruitment", r, stage)
    assert login("teacher")[0].get("/api/v1/hr/profiles").status_code == 403


def test_leave():
    c, _ = login("hr")
    e = employee(c)
    t = create(
        c,
        "hr/settings",
        leave_code=uuid4().hex[:9],
        leave_name="Vacation",
        annual_quota=5,
        is_paid="yes",
    )
    l = create(
        c,
        "hr/leave",
        employee_id=e,
        leave_type_id=t,
        start_date="2026-11-11",
        end_date="2026-11-12",
        reason="Personal",
    )
    act(login("principal")[0], "hr/leave", l, "approve")
    assert read(c, "hr/attendance", q="on_leave")["total"] >= 2
    assert len(read(login("teacher")[0], "hr/leave")["fields"][0]["options"]) <= 1


def test_payroll():
    c, _ = login("admin")
    eid = employee(c)
    n = read(c, "payroll/processing")["total"]
    month = f"{2031 + n // 12}-{1 + n % 12:02}-01"
    sid = create(
        c,
        "payroll/structures",
        employee_id=eid,
        effective_from=month,
        basic_salary=30000,
    )
    code = uuid4().hex[:9]
    comp = create(
        c,
        "payroll/components",
        component_code=code,
        component_name=code,
        component_type="deduction",
        calculation_type="percent_of_basic",
    )
    create(
        c,
        "payroll/salaries",
        salary_structure_id=sid,
        salary_component_id=comp,
        amount_or_percent=5,
    )
    rid = create(c, "payroll/processing", payroll_month=month)
    assert (
        c.post("/api/v1/payroll/processing", json={"payroll_month": month}).status_code
        == 409
    )
    act(c, "payroll/processing", rid, "submit")
    act(c, "payroll/approvals", rid, "approve", 403)
    act(login("principal")[0], "payroll/approvals", rid, "approve")
    create(c, "payroll/disbursement", run_id=rid, payment_reference=code)
    slip = read(c, "payroll/payslips", q=code)["rows"][0]
    assert float(slip["net_salary"]) == 28500
    url = "/api/v1/payroll/payslips/export/pdf"
    assert c.get(url, params={"record": slip["id"]}).content.startswith(b"%PDF")
    assert (
        login("teacher")[0].get(url, params={"record": slip["id"]}).status_code == 404
    )


def test_hook(monkeypatch):
    import hmac
    import json

    from app.core.config import get_settings

    cfg = get_settings()
    for f, v in [
        ("key_id", "rzp_test_fixture"),
        ("key_secret", "fixture"),
        ("webhook_secret", "fixture"),
    ]:
        monkeypatch.setattr(cfg, "razorpay_" + f, v)
    c, _ = login("admin")
    url = "/api/v1/finance/razorpay/hook/" + str(uuid4())
    payload = json.dumps({"event": "other"}).encode()
    assert c.post(url, content=payload).status_code == 403
    assert (
        c.post(
            url,
            content=payload,
            headers={
                "x-razorpay-signature": hmac.new(
                    b"fixture", payload, "sha256"
                ).hexdigest()
            },
        ).status_code
        == 200
    )


def test_real_capture_and_replay(monkeypatch):
    import hmac
    import json

    import httpx
    from sqlalchemy import text

    from app.api.v1.deps import owner_engine
    from app.core.config import get_settings

    cfg = get_settings()
    for f, v in [
        ("key_id", "rzp_test_fixture"),
        ("key_secret", "fixture"),
        ("webhook_secret", "fixture"),
    ]:
        monkeypatch.setattr(cfg, "razorpay_" + f, v)
    admin, _ = login("admin")
    parent, _ = login("parent")
    with owner_engine.connect() as conn:
        tenant, sid, cls = conn.execute(
            text(
                """select s.tenant_id,s.id,sec.class_id from sms.students s join sms.sections sec on sec.id=s.current_section_id join sms.student_guardians g on g.student_id=s.id join sms.parents p on p.id=g.parent_id join sms.users u on u.id=p.user_id where u.email='parent@school.test' and s.branch_id=:b"""
            ),
            {"b": admin.params["branch"]},
        ).first()
    code = uuid4().hex[:9]
    cat = create(admin, "finance/categories", category_code=code, category_name=code)
    f = create(
        admin,
        "finance/structures",
        structure_name=code,
        class_id=cls,
        fee_category_id=cat,
        amount=1200,
        frequency="quarterly",
        due_day=10,
    )
    create(
        admin,
        "finance/assignments",
        student_id=sid,
        fee_structure_id=f,
        discount_amount="0.01",
        concession_reason="Rounding",
    )
    inv = read(parent, "finance/invoices")["rows"][0]
    mock_code = "order_" + uuid4().hex
    monkeypatch.setattr(
        httpx,
        "post",
        lambda *a, **kw: httpx.Response(
            200,
            json={"id": mock_code},
            request=httpx.Request("POST", "https://example.test"),
        ),
    )
    r = parent.post("/api/v1/finance/razorpay/orders/" + inv["id"], json={})
    assert r.status_code == 200, r.text
    url = "/api/v1/finance/razorpay/hook/" + str(tenant)
    payload = json.dumps(
        {
            "event": "payment.captured",
            "payload": {
                "payment": {
                    "entity": {
                        "id": "pay_" + code,
                        "order_id": mock_code,
                        "currency": "INR",
                        "status": "captured",
                        "amount": r.json()["amount"],
                    }
                }
            },
        }
    ).encode()
    for expected in ["recorded", "duplicate"]:
        result = parent.post(
            url,
            content=payload,
            headers={
                "x-razorpay-signature": hmac.new(
                    b"fixture", payload, "sha256"
                ).hexdigest()
            },
        )
        assert result.status_code == 200 and result.json()[expected], result.text
    assert read(parent, "finance/receipts", q=code)["total"] == 1


def test_private_file():
    c, _ = login("hr")
    e = employee(c)
    url = "/api/v1/hr/documents/"
    data = {"employee_id": e, "title": "Certificate"}
    assert (
        c.post(
            url + "upload",
            data=data,
            files={"content": ("bad.pdf", b"fake", "application/pdf")},
        ).status_code
        == 422
    )
    pdf = c.get("/api/v1/hr/employees/export/pdf").content
    r = c.post(
        url + "upload",
        data=data,
        files={"content": ("test.pdf", pdf, "application/pdf")},
    )
    assert r.status_code == 200, r.text
    path = url + r.json()["id"] + "/download"
    assert c.get(path).content == pdf
    assert login("teacher")[0].get(path).status_code == 403


def test_onboard_teacher():
    c, _ = login("admin")
    e = employee(c)
    manager = employee(c)
    email = read(c, "hr/profiles", q=e)["rows"][0]["email"]
    r = create(
        c,
        "hr/recruitment",
        position="Tutor",
        candidate="Test",
        email=email,
        interview_at="2026-12-01T09:00",
    )
    for stage in ["application", "screening", "interview", "selection", "offer"]:
        act(c, "hr/recruitment", r, stage)
    profile = c.post(
        "/api/v1/academic/records/teachers",
        json={
            "employee_id": e,
            "specialization": "Science",
            "experience_years": 2,
            "max_weekly_periods": 24,
            "is_class_advisor_eligible": False,
        },
    )
    assert profile.status_code == 201, profile.text
    contract = create(
        c,
        "hr/onboarding",
        employee_id=e,
        manager_id=manager,
        recruitment_id=r,
        expires="2035-01-01",
        bank_last_four="9012",
    )
    act(login("hr")[0], "hr/onboarding", contract, "create_teacher_login", 403)
    act(c, "hr/onboarding", contract, "create_teacher_login")
    act(c, "hr/onboarding", contract, "create_teacher_login", 404)


def test_edit():
    c, _ = login("admin")
    code = uuid4().hex[:9]
    id = create(c, "finance/categories", category_code=code, category_name=code)
    url = "/api/v1/finance/categories/" + id
    body = {"category_code": code, "category_name": "Changed"}
    assert login("parent")[0].put(url, json=body).status_code == 403
    assert c.put(url, json=body).status_code == 200
    assert (
        read(c, "finance/categories", q=code)["rows"][0]["category_name"] == "Changed"
    )


def test_shift_and_correction():
    c, _ = login("hr")
    eid = employee(c)
    shift = create(
        c,
        "hr/shifts",
        shift_code=uuid4().hex[:9],
        shift_name="Early",
        start_time="08:00",
        end_time="16:00",
        grace_minutes="5",
    )
    aid = create(
        c,
        "hr/attendance",
        employee_id=eid,
        shift_id=shift,
        attendance_date="2026-11-01",
        status="present",
        check_in_at="08:15",
        check_out_at="17:15",
    )
    row = read(c, "hr/attendance", q=aid)["rows"][0]
    assert row["status"] == "late" and float(row["overtime"]) == 1
    req = create(
        c,
        "hr/corrections",
        employee_id=eid,
        attendance_date="2026-11-01",
        requested_status="present",
        reason="Approved start",
    )
    act(login("principal")[0], "hr/corrections", req, "approve")
    assert read(c, "hr/attendance", q=aid)["rows"][0]["status"] == "present"


def test_other_roles_and_exports():
    for role in ["principal", "teacher", "hr", "office", "parent", "student"]:
        c, ctx = login(role)
        for page in ctx["operations"]:
            read(c, page["area"] + "/" + page["route"])
        if role in ["student", "parent", "teacher", "office"]:
            assert c.get("/api/v1/payroll/preview/export/csv").status_code == 403
        if role in ["student", "parent"]:
            assert c.get("/api/v1/hr/attendance/export/pdf").status_code == 403


def test_approved_expense():
    c, _ = login("office")
    ref = uuid4().hex[:9]
    vendor = create(c, "finance/vendors", name=ref, contact="contact@example.test")
    expense = create(
        c,
        "finance/expenses",
        vendor_id=vendor,
        expense_date="2026-12-31",
        category=ref,
        amount="950",
        reference=ref,
    )
    act(c, "finance/expenses", expense, "approve", 403)
    principal, _ = login("principal")
    act(principal, "finance/expenses", expense, "approve")
    act(principal, "finance/expenses", expense, "approve", 409)
    assert read(c, "finance/ledger", q=ref)["total"] == 2

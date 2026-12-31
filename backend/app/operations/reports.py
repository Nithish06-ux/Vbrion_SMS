import csv
from io import BytesIO, StringIO

from fastapi import Response
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from app.academic.repository import check


def render(db, title, rows, ext):
    check(rows, "No matching records", 404)
    check(len(rows) <= 5000, "Narrow the report below 5,001 rows", 422)
    fields = [k for k in rows[0] if k != "id" and not k.endswith("_id")]

    def safe(value):
        v = str(value if value is not None else "")
        return "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v

    output = BytesIO()
    if ext == "pdf":
        mime = "application/pdf"
        c = Canvas(output, pagesize=A4)
        from app.academic.configuration import identity

        school = identity(db)["display_name"]

        def start():
            c.setFillColorRGB(0.12, 0.10, 0.29)
            c.rect(0, 747, 596, 95, fill=1, stroke=0)
            c.setFillColorRGB(1, 1, 1)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(40, 800, str(school)[:52])
            c.setFont("Helvetica", 12)
            c.drawString(40, 770, title)
            c.setFillColorRGB(0.15, 0.18, 0.3)
            c.drawString(
                40, 32, "Vbrion   /   Confidential   /   " + str(c.getPageNumber())
            )
            return 710

        y = start()
        for row in rows:
            for key in fields:
                for i, line in enumerate(
                    simpleSplit(
                        str(row[key] if row[key] != None else "-"), "Helvetica", 10, 315
                    )
                ):
                    if y < 90:
                        c.showPage()
                        y = start()
                    c.setFont("Helvetica-Bold", 10)
                    if i == 0:
                        c.drawString(40, y, key.replace("_", " ").title())
                    c.setFont("Helvetica", 10)
                    c.drawString(225, y, line)
                    y -= 18
            c.line(40, y, 555, y)
            y -= 25
        if len(rows) == 1 and y > 120:
            c.drawString(380, 75, "Authorized signature")
        c.save()
    elif ext == "xlsx":
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        book = Workbook()
        sheet = book.active
        sheet.append(fields)
        for r in rows:
            sheet.append([safe(r[k]) for k in fields])
        book.save(output)
    else:
        mime = "text/csv"
        stream = StringIO()
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows([[safe(r[k]) for k in fields] for r in rows])
        output.write(stream.getvalue().encode("utf-8-sig"))
    return Response(
        output.getvalue(),
        media_type=mime,
        headers={
            "Cache-Control": "private, no-store",
            "Content-Disposition": 'attachment; filename="report.' + ext + '"',
        },
    )


def detail(db, key, record, row):
    import json

    labels = {
        "invoices": "Fee invoice",
        "receipts": "Payment receipt",
        "payslips": "Salary statement",
        "onboarding": "Appointment letter",
        "recruitment": "Offer letter",
    }
    if key == "invoices":
        for n, line in enumerate(
            db.rows(
                "select description,amount,discount_amount,line_total from sms.fee_invoice_items where invoice_id=:id order by id",
                id=record,
            ),
            1,
        ):
            row[f"Item {n}"] = line["description"]
            row[f"Base {n}"] = line["amount"]
            row[f"Concession {n}"] = line["discount_amount"]
            row[f"Net {n}"] = line["line_total"]
    if key == "payslips":
        details = json.loads(row.pop("details"))
        if isinstance(details, dict):
            row.update({"Component " + k: v for k, v in details.items()})
    if key == "recruitment":
        check(row["status"] in ("offer", "onboarded"), "Complete selection first", 409)
        row = {
            "Dear": row["candidate"],
            "Offer": "We are pleased to offer you the position of "
            + row["position"]
            + ". Please contact Human Resources to confirm your acceptance and agree the terms of appointment.",
        }
    if key == "onboarding":
        e = db.one(
            "select e.first_name,e.last_name,e.designation,e.joining_date from sms.employees e join sms.contracts c on c.employee_id=e.id where c.id=:id and e.branch_id=:b",
            id=record,
        )
        row = {
            "Dear": str(e["first_name"]) + " " + (e["last_name"] or ""),
            "Appointment": "We confirm your appointment as "
            + e["designation"]
            + ". Please report to your manager on the joining date below.",
            "Joining date": e["joining_date"],
            "Contract ends": row["expires"],
            "Manager": row["manager"],
        }
    db.log("export", key, record, format="pdf")
    return render(
        db,
        labels[key] + "   /   INR"
        if key in ("payslips", "invoices", "receipts")
        else labels[key],
        [row],
        "pdf",
    )

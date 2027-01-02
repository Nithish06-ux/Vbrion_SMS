from .core import insert, options, page, check
from datetime import date, timedelta

options.update(
    book="select id,title label from sms.library_books where branch_id=:b and is_active and deleted_at is null",
    copy="select c.id,concat(c.accession_number,' / ',b.title) label from sms.library_book_copies c join sms.library_books b on b.id=c.book_id where b.branch_id=:b and b.is_active and b.deleted_at is null and c.status='available'",
    reader="select id,concat(admission_number,' / ',first_name) label from sms.students where branch_id=:b and user_id is not null and current_academic_year_id=:y and deleted_at is null",
    member="select m.id,m.membership_number label from sms.library_members m join sms.students s on s.id=m.student_id where m.branch_id=:b and s.branch_id=:b and s.current_academic_year_id=:y and s.deleted_at is null and m.active",
)
page(
    "library",
    "books",
    "Book catalog",
    "select id,isbn,title,author,publisher,category,shelf_location from sms.library_books where branch_id=:b and deleted_at is null order by title",
    "isbn title author publisher category shelf_location",
)
page(
    "library",
    "copies",
    "Book copies",
    "select c.id,b.title,c.accession_number,c.barcode,c.status from sms.library_book_copies c join sms.library_books b on b.id=c.book_id where b.branch_id=:b order by c.accession_number",
    "book_id:book accession_number barcode purchase_price:money acquired_date:date",
)
page(
    "library",
    "members",
    "Library membership",
    "select m.id,m.membership_number,s.admission_number,m.issue_limit,m.loan_days,m.daily_fine from sms.library_members m join sms.students s on s.id=m.student_id where m.branch_id=:b and s.branch_id=:b order by m.membership_number",
    "student_id:reader membership_number issue_limit:number loan_days:number daily_fine:money",
)
page(
    "library",
    "loans",
    "Issue and return",
    "select l.id,c.accession_number,b.title,s.admission_number,l.issued_at,l.due_date,l.returned_at,l.fine_amount,l.status from sms.library_loans l join sms.library_book_copies c on c.id=l.copy_id join sms.library_books b on b.id=c.book_id join sms.students s on s.id=l.student_id where b.branch_id=:b and s.branch_id=:b order by l.issued_at desc",
    "member_id:member copy_id:copy",
)


def create(db, key, v):
    if key == "books":
        return insert(db, "library_books", branch_id=db.branch, **v)
    if key == "copies":
        return insert(db, "library_book_copies", **v)
    if key == "members":
        return insert(
            db, "library_members", branch_id=db.branch, created_by=db.user.user_id, **v
        )
    m = db.one(
        "select m.*,s.user_id from sms.library_members m join sms.students s on s.id=m.student_id where m.id=:id and m.branch_id=:b and s.branch_id=:b and m.active for update of m",
        id=v["member_id"],
    )
    check(
        db.scalar(
            "select count(*) from sms.library_loans where student_id=:sid and returned_at is null and status in ('issued','overdue')",
            sid=m["student_id"],
        )
        < m["issue_limit"],
        "Borrowing limit reached",
        409,
    )
    check(
        db.scalar(
            "update sms.library_book_copies set status='issued' where id=:id and status='available' returning id",
            id=v["copy_id"],
        ),
        "Unavailable copy",
        409,
    )
    return insert(
        db,
        "library_loans",
        student_id=m["student_id"],
        borrower_user_id=m["user_id"],
        issued_by_user_id=db.user.user_id,
        copy_id=v["copy_id"],
        due_date=date.today() + timedelta(days=m["loan_days"]),
    )


def actions(db, key, w):
    return (
        ["issued:return", "issued:renew", "overdue:return"]
        if w and key == "loans"
        else []
    )


def transition(db, key, id, action):
    l = db.one(
        """select l.copy_id,l.due_date,m.loan_days,m.daily_fine from sms.library_loans l join sms.library_members m on m.student_id=l.student_id join sms.library_book_copies c on c.id=l.copy_id join sms.library_books b on b.id=c.book_id where l.id=:id and m.branch_id=:b and b.branch_id=:b and l.status in ('issued','overdue') and l.returned_at is null for update of l""",
        id=id,
    )
    if action == "renew":
        check(l["due_date"] >= date.today(), "Overdue loan", 409)
        db.query(
            "update sms.library_loans set due_date=due_date+:days where id=:id",
            days=l["loan_days"],
            id=id,
        )
    else:
        fine = max(0, (date.today() - l["due_date"]).days) * l["daily_fine"]
        db.query(
            "update sms.library_loans set returned_at=now(),received_by_user_id=:uid,status='returned',fine_amount=:fine where id=:id",
            id=id,
            fine=fine,
        )
        db.query(
            "update sms.library_book_copies set status='available' where id=:id",
            id=l["copy_id"],
        )

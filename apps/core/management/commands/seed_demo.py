from datetime import timedelta

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.accounts.models import User
from apps.applications import services as app_services
from apps.applications.models import Application, Interview
from apps.core.exceptions import CapacityExceeded
from apps.employers import services as company_services
from apps.employers.models import Company
from apps.postings import services as posting_services
from apps.postings.models import Posting
from apps.students import services as student_services
from apps.students.models import StudentProfile

S = Application.Status
DOMAIN = "demo.interntrack.test"
OFFICER_EMAIL = f"officer@{DOMAIN}"
MINIMAL_PDF = (
    b"%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"
)

COMPANIES = [
    ("acme", "Acme Software", "Software", "Karachi", "approved"),
    ("beta", "Beta Analytics", "Data and Analytics", "Lahore", "approved"),
    ("gamma", "Gamma Labs", "Research", "Islamabad", "pending"),
    ("delta", "Delta Works", "Manufacturing", "Karachi", "rejected"),
]

# (company, title, work_mode, weeks, stipend, positions, deadline_days, skills, final_state)
POSTINGS = [
    (
        "acme",
        "Backend Developer Intern",
        "HYBRID",
        12,
        40000,
        2,
        21,
        ["python", "django", "sql"],
        "approved",
    ),
    (
        "acme",
        "Frontend Developer Intern",
        "REMOTE",
        10,
        35000,
        1,
        14,
        ["javascript", "react", "css"],
        "approved",
    ),
    (
        "acme",
        "QA Automation Intern",
        "ONSITE",
        8,
        25000,
        1,
        10,
        ["python", "selenium"],
        "approved",
    ),
    (
        "acme",
        "DevOps Intern",
        "HYBRID",
        12,
        None,
        1,
        28,
        ["docker", "linux"],
        "pending",
    ),
    (
        "acme",
        "Mobile App Intern",
        "REMOTE",
        8,
        30000,
        1,
        7,
        ["flutter", "dart"],
        "draft",
    ),
    (
        "beta",
        "Data Analyst Intern",
        "ONSITE",
        10,
        38000,
        2,
        18,
        ["python", "sql", "pandas"],
        "approved",
    ),
    (
        "beta",
        "Machine Learning Intern",
        "HYBRID",
        12,
        45000,
        1,
        25,
        ["python", "pytorch", "statistics"],
        "approved",
    ),
    (
        "beta",
        "BI Reporting Intern",
        "REMOTE",
        6,
        None,
        1,
        12,
        ["sql", "excel"],
        "closed",
    ),
]

# (full name, program, semester, cgpa, skills, profile state)
STUDENTS = [
    (
        "Ayesha Khan",
        "BS Software Engineering",
        6,
        "3.60",
        ["python", "django", "sql", "pandas"],
        "complete",
    ),
    (
        "Bilal Ahmed",
        "BS Computer Science",
        7,
        "3.20",
        ["python", "sql", "pandas"],
        "complete",
    ),
    (
        "Hira Malik",
        "BS Data Science",
        5,
        "3.75",
        ["python", "pandas", "statistics"],
        "complete",
    ),
    (
        "Usman Tariq",
        "BS Computer Science",
        8,
        "3.40",
        ["python", "pytorch", "statistics"],
        "complete",
    ),
    (
        "Sana Iqbal",
        "BS Artificial Intelligence",
        6,
        "3.55",
        ["python", "pytorch"],
        "complete",
    ),
    (
        "Danish Raza",
        "BS Software Engineering",
        6,
        "3.10",
        ["python", "django"],
        "complete",
    ),
    (
        "Mariam Siddiqui",
        "BS Software Engineering",
        5,
        "3.30",
        ["javascript", "react"],
        "complete",
    ),
    (
        "Faizan Ali",
        "BS Computer Science",
        7,
        "3.00",
        ["javascript", "react", "css"],
        "complete",
    ),
    (
        "Noor Fatima",
        "BS Software Engineering",
        6,
        "3.85",
        ["javascript", "css"],
        "complete",
    ),
    (
        "Zain Abbas",
        "BS Computer Science",
        8,
        "3.25",
        ["python", "selenium"],
        "complete",
    ),
    ("Eman Shah", "BS Software Engineering", 4, "3.45", ["sql"], "no_cv"),
    ("Kamran Butt", "BS Computer Science", 3, None, [], "bare"),
]


class Command(BaseCommand):
    help = "Create demo users, postings and applications through the real services."

    def add_arguments(self, parser):
        parser.add_argument("--password", default="InternTrack#Demo2026")
        parser.add_argument(
            "--force",
            action="store_true",
            help="Required when DEBUG is off. Demo data uses a published password.",
        )

    def handle(self, *args, **options):
        if not settings.DEBUG and not options["force"]:
            raise CommandError(
                "Demo data uses a known password. Re-run with --force if this is a demo environment."
            )
        if User.objects.filter(email=OFFICER_EMAIL).exists():
            self.stdout.write("Demo data already present; nothing to do.")
            return
        self.password = options["password"]
        officer = self._officer()
        owners = self._companies(officer)
        postings = self._postings(owners)
        students = self._students()
        self._applications(owners, postings, students)
        self._summary(owners, students)

    # ---------- helpers ----------
    def _user(self, email, name, role):
        return User.objects.create_user(
            email=email, password=self.password, full_name=name, role=role
        )

    def _officer(self):
        return self._user(OFFICER_EMAIL, "Placement Officer", User.Role.OFFICER)

    def _companies(self, officer):
        owners = {}
        for key, name, industry, location, state in COMPANIES:
            owner = self._user(f"hr@{key}.{DOMAIN}", f"{name} HR", User.Role.EMPLOYER)
            company = Company.objects.create(
                owner=owner,
                name=name,
                industry=industry,
                website=f"https://{key}.example",
                description=f"{name} is a {industry.lower()} company hiring interns.",
                location=location,
                contact_person=owner.full_name,
                contact_phone="0300-1234567",
            )
            if state == "approved":
                company_services.approve_company(company.pk, officer)
            elif state == "rejected":
                company_services.reject_company(
                    company.pk,
                    officer,
                    "Company profile lacks verifiable contact details.",
                )
            owners[key] = owner
        return owners

    def _postings(self, owners):
        officer = User.objects.get(email=OFFICER_EMAIL)
        postings = {}
        for (
            key,
            title,
            mode,
            weeks,
            stipend,
            positions,
            days,
            skills,
            state,
        ) in POSTINGS:
            owner = owners[key]
            owner.company.refresh_from_db()  # approval status changed after create
            data = {
                "title": title,
                "description": f"Join {owner.company.name} for a {weeks}-week internship. You will work on real projects with a mentor.",
                "location": owner.company.location,
                "work_mode": mode,
                "duration_weeks": weeks,
                "stipend": stipend,
                "positions": positions,
                "deadline": timezone.now() + timedelta(days=days),
            }
            posting = posting_services.create_posting(owner.company, data, skills)
            if state != "draft":
                posting_services.submit_posting(posting.pk, owner)
            if state in ("approved", "closed"):
                posting_services.approve_posting(posting.pk, officer)
            if state == "closed":
                posting_services.close_posting(posting.pk, owner)
            postings[title] = Posting.objects.get(pk=posting.pk)
        return postings

    def _students(self):
        students = []
        for index, (name, program, semester, cgpa, skills, state) in enumerate(
            STUDENTS, 1
        ):
            user = self._user(f"student{index:02d}@{DOMAIN}", name, User.Role.STUDENT)
            profile = StudentProfile.objects.create(
                user=user, student_id=f"23-{index:06d}-001"
            )
            if state != "bare":
                student_services.update_profile(
                    profile,
                    {
                        "phone": "0300-7654321",
                        "degree_program": program,
                        "semester": semester,
                        "cgpa": cgpa,
                        "bio": f"{name} is a {program} student looking for hands-on experience.",
                    },
                    skills,
                )
            if state == "complete":
                student_services.upload_cv(
                    profile,
                    SimpleUploadedFile(
                        f"{name.replace(' ', '_')}_CV.pdf",
                        MINIMAL_PDF,
                        content_type="application/pdf",
                    ),
                )
            students.append(profile)
        return students

    def _applications(self, owners, postings, students):
        def apply(student_no, title):
            student = students[student_no - 1]
            return app_services.apply(
                student.user, postings[title].pk, "I would love to join your team."
            )

        def move(app, status, owner_key):
            app_services.change_status(app.pk, status, owners[owner_key])

        def shortlist(app, owner_key):
            move(app, S.UNDER_REVIEW, owner_key)
            move(app, S.SHORTLISTED, owner_key)

        analyst, ml = "Data Analyst Intern", "Machine Learning Intern"
        a1, a2, a3 = apply(1, analyst), apply(2, analyst), apply(3, analyst)
        shortlist(a1, "beta")
        move(a1, S.SELECTED, "beta")
        shortlist(a2, "beta")
        app_services.schedule_interview(
            a2.pk,
            owners["beta"],
            {
                "scheduled_at": timezone.now() + timedelta(days=3),
                "mode": Interview.Mode.ONLINE,
                "location_or_link": "https://meet.example/demo-interview",
                "notes": "Bring your portfolio.",
            },
        )
        move(a3, S.UNDER_REVIEW, "beta")
        move(a3, S.REJECTED, "beta")

        m4, m5 = apply(4, ml), apply(5, ml)
        shortlist(m4, "beta")
        shortlist(m5, "beta")
        move(m4, S.SELECTED, "beta")  # fills the only position and closes the posting
        try:
            move(m5, S.SELECTED, "beta")
        except CapacityExceeded as exc:
            self.stdout.write(f"Capacity rule demonstrated: {exc}")

        backend = "Backend Developer Intern"
        apply(1, backend)
        move(apply(6, backend), S.UNDER_REVIEW, "acme")
        app_services.withdraw(apply(7, backend).pk, students[6].user)

        frontend = "Frontend Developer Intern"
        apply(8, frontend)
        move(apply(9, frontend), S.UNDER_REVIEW, "acme")
        apply(10, "QA Automation Intern")

    def _summary(self, owners, students):
        self.stdout.write(
            self.style.SUCCESS("Demo data created. Password for every account:")
        )
        self.stdout.write(f"  {self.password}")
        self.stdout.write(f"  officer   {OFFICER_EMAIL}")
        for key, name, _i, _l, state in COMPANIES:
            self.stdout.write(f"  employer  {owners[key].email}  ({name}, {state})")
        self.stdout.write(
            "  students  student01@... to student12@... (11 has no CV, 12 has an empty profile)"
        )

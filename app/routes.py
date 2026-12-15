import re
from datetime import date, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .bill import create_bill, get_bill_view
from .db import get_db

bp = Blueprint("main", __name__)

SEX_OPTIONS = [("m", "M"), ("f", "F")]
CHAS_OPTIONS = [("blue", "Blue"), ("orange", "Orange"), ("green", "Green"), ("none", "None")]
YES_NO_OPTIONS = [("yes", "Yes"), ("no", "No")]
SERVICE_TYPE_OPTIONS = [
    ("vaccination", "Vaccination"),
    ("consultation_acute", "Consultation, acute"),
    ("consultation_chronic", "Consultation, chronic"),
    (
        "consultation_complication_from_chronic_condition",
        "Consultation, complication from chronic condition",
    ),
]
SDL_MAF_OPTIONS = [("sdl", "SDL"), ("maf", "MAF"), ("neither", "Neither")]


def _labels(options):
    return dict(options)


@bp.app_template_filter("label")
def label_filter(value, options_name):
    options = {
        "sex": SEX_OPTIONS,
        "chas": CHAS_OPTIONS,
        "service_type": SERVICE_TYPE_OPTIONS,
        "sdl_maf": SDL_MAF_OPTIONS,
    }[options_name]
    return _labels(options).get(value, value)


@bp.route("/")
def home():
    visits = get_db().execute(
        "SELECT id, patient_name, visit_datetime FROM fct_visit ORDER BY visit_datetime DESC, id DESC"
    ).fetchall()
    return render_template("home.html", visits=visits)


def _form_context(form_values=None, services=None, medications=None, errors=None):
    return dict(
        sex_options=SEX_OPTIONS,
        chas_options=CHAS_OPTIONS,
        yes_no_options=YES_NO_OPTIONS,
        service_type_options=SERVICE_TYPE_OPTIONS,
        sdl_maf_options=SDL_MAF_OPTIONS,
        values=form_values or {},
        services=services if services is not None else [{}],
        medications=medications or [],
        errors=errors or [],
    )


@bp.route("/visits/new", methods=["GET"])
def new_visit():
    return render_template("new_visit.html", **_form_context())


def _indices(prefix):
    pattern = re.compile(rf"^{prefix}-(\d+)-")
    return sorted({int(m.group(1)) for k in request.form if (m := pattern.match(k))})


def _num(raw, label, errors, required=True):
    raw = (raw or "").strip()
    if not raw:
        if required:
            errors.append(f"{label} is required.")
        return None
    try:
        return float(raw)
    except ValueError:
        errors.append(f"{label} must be a number.")
        return None


def _date(raw, label, errors):
    try:
        return date.fromisoformat((raw or "").strip()).isoformat()
    except ValueError:
        errors.append(f"{label} must be a valid date (YYYY-MM-DD).")
        return None


def _datetime(raw, label, errors):
    try:
        return datetime.fromisoformat((raw or "").strip()).isoformat(sep=" ")
    except ValueError:
        errors.append(f"{label} must be a valid date and time.")
        return None


def _choice(raw, options, label, errors):
    if raw not in dict(options):
        errors.append(f"{label} is invalid.")
        return None
    return raw


@bp.route("/visits", methods=["POST"])
def create_visit():
    f = request.form
    errors = []

    name = f.get("patient_name", "").strip()
    if not name:
        errors.append("Patient name is required.")
    visit = {
        "patient_name": name,
        "patient_dob": _date(f.get("patient_dob"), "Patient date of birth", errors),
        "patient_sex": _choice(f.get("patient_sex"), SEX_OPTIONS, "Patient sex", errors),
        "patient_chas_tier": _choice(f.get("patient_chas_tier"), CHAS_OPTIONS, "CHAS tier", errors),
        "patient_hsg_enroled": _choice(
            f.get("patient_hsg_enroled"), YES_NO_OPTIONS, "HSG enrolment", errors
        ),
        "visit_datetime": _datetime(f.get("visit_datetime"), "Visit date and time", errors),
    }
    for field, label in [
        ("patient_remaining_medisave_non_complex_this_year", "Remaining Medisave non-complex"),
        ("patient_remaining_medisave_complex_this_year", "Remaining Medisave complex"),
        ("patient_remaining_flexi_medisave_this_year", "Remaining Flexi-Medisave"),
        ("patient_remaining_chas_subsidy_this_year", "Remaining CHAS subsidy"),
        (
            "patient_remaining_hsg_subsidy_svc_other_meds_this_year",
            "Remaining HSG Subsidy for services and other medications",
        ),
        ("gst_rate_as_of_visit", "GST rate"),
    ]:
        visit[field] = _num(f.get(field), label, errors)

    services = []
    for i in _indices("services"):
        stype = _choice(f.get(f"services-{i}-type"), SERVICE_TYPE_OPTIONS, f"Service {len(services)+1} type", errors)
        price = _num(f.get(f"services-{i}-price"), f"Service {len(services)+1} price", errors)
        services.append({"service_type": stype, "service_price": price})
    if not services:
        errors.append("At least one service is required.")

    medications = []
    for i in _indices("medications"):
        n = len(medications) + 1
        med_name = f.get(f"medications-{i}-name", "").strip()
        if not med_name:
            errors.append(f"Medication {n} name is required.")
        in_list = f.get(f"medications-{i}-in_hsg_list") == "on"
        sdl_maf = _choice(f.get(f"medications-{i}-sdl_maf"), SDL_MAF_OPTIONS, f"Medication {n} SDL / MAF", errors)
        if in_list and sdl_maf == "neither":
            errors.append(
                f"Medication {n}: a Healthier SG Medication List item must be SDL or MAF, not Neither."
            )
        price = _num(f.get(f"medications-{i}-price"), f"Medication {n} price", errors)
        medications.append(
            {
                "medication_name": med_name,
                "medication_is_in_healthier_sg_medication_list": in_list,
                "medication_sdl_maf": sdl_maf,
                "medication_price": price,
            }
        )

    if errors:
        return (
            render_template(
                "new_visit.html",
                **_form_context(
                    form_values=f.to_dict(),
                    services=[
                        {"type": f.get(f"services-{i}-type"), "price": f.get(f"services-{i}-price")}
                        for i in _indices("services")
                    ] or [{}],
                    medications=[
                        {
                            "name": f.get(f"medications-{i}-name"),
                            "in_hsg_list": f.get(f"medications-{i}-in_hsg_list") == "on",
                            "sdl_maf": f.get(f"medications-{i}-sdl_maf"),
                            "price": f.get(f"medications-{i}-price"),
                        }
                        for i in _indices("medications")
                    ],
                    errors=errors,
                ),
            ),
            400,
        )

    visit["patient_hsg_enroled"] = visit["patient_hsg_enroled"] == "yes"
    db = get_db()
    with db:
        cols = ", ".join(visit)
        marks = ", ".join(f":{k}" for k in visit)
        visit_id = db.execute(f"INSERT INTO fct_visit ({cols}) VALUES ({marks})", visit).lastrowid
        db.executemany(
            "INSERT INTO fct_visit_service (visit_id, service_type, service_price) "
            "VALUES (?, ?, ?)",
            [(visit_id, s["service_type"], s["service_price"]) for s in services],
        )
        db.executemany(
            "INSERT INTO fct_visit_medication (visit_id, medication_name, "
            "medication_is_in_healthier_sg_medication_list, medication_sdl_maf, medication_price) "
            "VALUES (?, ?, ?, ?, ?)",
            [
                (
                    visit_id,
                    m["medication_name"],
                    m["medication_is_in_healthier_sg_medication_list"],
                    m["medication_sdl_maf"],
                    m["medication_price"],
                )
                for m in medications
            ],
        )
        create_bill(db, visit_id)
    flash("Visit saved successfully.", "success")
    return redirect(url_for("main.home"))


@bp.route("/visits/<int:visit_id>")
def visit_detail(visit_id):
    db = get_db()
    visit = db.execute("SELECT * FROM fct_visit WHERE id = ?", (visit_id,)).fetchone()
    if visit is None:
        abort(404)
    services = db.execute(
        "SELECT * FROM fct_visit_service WHERE visit_id = ? ORDER BY id", (visit_id,)
    ).fetchall()
    medications = db.execute(
        "SELECT * FROM fct_visit_medication WHERE visit_id = ? ORDER BY id", (visit_id,)
    ).fetchall()
    bill = get_bill_view(db, visit, services, medications)
    return render_template(
        "visit_detail.html", visit=visit, services=services, medications=medications, bill=bill
    )

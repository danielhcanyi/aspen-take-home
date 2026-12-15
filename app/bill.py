from datetime import date

CHRONIC = "consultation_chronic"
COMPLICATION = "consultation_complication_from_chronic_condition"
DAILY_LIMIT = 125

# Per-visit cap by visit kind, keyed by generation card or (lowercase) CHAS tier
MAX_SUBSIDY = {
    "chronic_complex": {"PG": 135, "MG": 130, "blue": 125, "orange": 80, "green": 40},
    "chronic": {"PG": 90, "MG": 85, "blue": 80, "orange": 50, "green": 28},
    "other": {"PG": 28.5, "MG": 23.5, "blue": 18.5, "orange": 10, "green": 0},
}


def generation_card(dob):
    dob = date.fromisoformat(dob)
    if dob <= date(1949, 12, 31):
        return "PG"
    if date(1950, 1, 1) <= dob <= date(1959, 12, 31):
        return "MG"
    return None


def _max_subsidy(chronic, complex_chronic, card, chas_tier):
    key = "chronic_complex" if complex_chronic else "chronic" if chronic else "other"
    table = MAX_SUBSIDY[key]
    return table.get(card) if card else table.get(chas_tier, 0)


def _medication_rates(card, chas_tier):
    """Return (sdl_rate, maf_rate) for Healthier SG medication subsidy."""
    blue_or_orange = chas_tier in ("blue", "orange")
    if card == "PG":
        return 0.875, 0.875 if blue_or_orange else 0
    if card == "MG":
        return 0.8125, 0.8125 if blue_or_orange else 0
    if blue_or_orange:
        return 0.75, 0.75
    return 0.5, 0


def _used_today(db, table_column, bill):
    row = db.execute(
        f"SELECT COALESCE(SUM({table_column}), 0) FROM fct_bill "
        "WHERE patient_name = ? AND date(visit_datetime) = date(?) AND visit_id != ?",
        (bill["patient_name"], bill["visit_datetime"], bill["visit_id"]),
    ).fetchone()
    return row[0]


def create_bill(db, visit_id):
    """Compute the bill for a visit and save it into fct_bill."""
    visit = db.execute("SELECT * FROM fct_visit WHERE id = ?", (visit_id,)).fetchone()
    services = db.execute(
        "SELECT * FROM fct_visit_service WHERE visit_id = ?", (visit_id,)
    ).fetchall()
    meds = db.execute(
        "SELECT * FROM fct_visit_medication WHERE visit_id = ?", (visit_id,)
    ).fetchall()

    gst = 1 + visit["gst_rate_as_of_visit"] / 100
    types = [s["service_type"] for s in services]
    chronic_count = types.count(CHRONIC)
    has_chronic = chronic_count >= 1
    complex_chronic = chronic_count >= 2 or (COMPLICATION in types and has_chronic)
    hsg_enrolled = bool(visit["patient_hsg_enroled"])

    services_total = sum(s["service_price"] for s in services)
    total_before_gst = services_total + sum(m["medication_price"] for m in meds)
    total_after_gst = total_before_gst * gst

    bill = {
        "visit_id": visit_id,
        "visit_datetime": visit["visit_datetime"],
        "patient_name": visit["patient_name"],
        "generation_card": generation_card(visit["patient_dob"]),
        "chas_tier": visit["patient_chas_tier"],
        "hsg_enrolled": hsg_enrolled,
        "visit_has_chronic": has_chronic,
        "visit_is_complex_chronic": complex_chronic,
        "total_bill_before_gst": total_before_gst,
        "total_bill_after_gst": total_after_gst,
    }
    bill["remaining_daily_chas_subsidy_before_this_bill"] = DAILY_LIMIT - _used_today(
        db, "chas_subsidy_used_in_bill", bill
    )
    bill["remaining_daily_hsg_non_medication_subsidy_before_this_bill"] = (
        DAILY_LIMIT - _used_today(db, "hsg_non_medication_subsidy_used_in_bill", bill)
    )
    bill["remaining_hsg_subsidy_svc_other_meds_this_year"] = visit[
        "patient_remaining_hsg_subsidy_svc_other_meds_this_year"
    ]
    bill["remaining_chas_subsidy_this_year"] = visit["patient_remaining_chas_subsidy_this_year"]
    bill["remaining_medisave_non_complex_this_year"] = visit[
        "patient_remaining_medisave_non_complex_this_year"
    ]
    bill["remaining_medisave_complex_this_year"] = visit[
        "patient_remaining_medisave_complex_this_year"
    ]
    max_subsidy = _max_subsidy(
        has_chronic, complex_chronic, bill["generation_card"], bill["chas_tier"]
    )
    bill["max_chas_or_hsg_non_medication_subsidy"] = max_subsidy

    services_after_gst = services_total * gst
    hsg_chronic = hsg_enrolled and has_chronic

    bill["chas_subsidy_used_in_bill"] = 0 if hsg_chronic else min(
        max_subsidy,
        bill["remaining_daily_chas_subsidy_before_this_bill"],
        bill["remaining_chas_subsidy_this_year"],
        services_after_gst,
    )
    sdl_rate, maf_rate = _medication_rates(bill["generation_card"], bill["chas_tier"])
    bill["hsg_medication_subsidy_rate_sdl"] = sdl_rate
    bill["hsg_medication_subsidy_rate_maf"] = maf_rate

    def hsg_list_total(sdl_maf=None):
        return sum(
            m["medication_price"]
            for m in meds
            if m["medication_is_in_healthier_sg_medication_list"]
            and (sdl_maf is None or m["medication_sdl_maf"] == sdl_maf)
        )

    bill["hsg_medication_subsidy"] = (
        hsg_list_total("sdl") * sdl_rate + hsg_list_total("maf") * maf_rate
        if hsg_chronic
        else 0
    )
    bill["hsg_medication_gst_absorbtion"] = (
        hsg_list_total() * (visit["gst_rate_as_of_visit"] / 100) if hsg_chronic else 0
    )
    bill["hsg_non_medication_subsidy_used_in_bill"] = (
        min(
            max_subsidy,
            bill["remaining_daily_hsg_non_medication_subsidy_before_this_bill"],
            bill["remaining_hsg_subsidy_svc_other_meds_this_year"],
            services_after_gst,
        )
        if hsg_chronic
        else 0
    )
    bill["vaccination_subsidy"] = (
        sum(s["service_price"] for s in services if s["service_type"] == "vaccination") * gst
        if bill["chas_subsidy_used_in_bill"] == 0
        and bill["hsg_non_medication_subsidy_used_in_bill"] == 0
        else 0
    )
    net = (
        total_after_gst
        - bill["chas_subsidy_used_in_bill"]
        - bill["hsg_medication_subsidy"]
        - bill["hsg_medication_gst_absorbtion"]
        - bill["hsg_non_medication_subsidy_used_in_bill"]
        - bill["vaccination_subsidy"]
    )
    bill["net_payable_before_medisave"] = net
    medisave_cap = (
        bill["remaining_medisave_complex_this_year"]
        if complex_chronic
        else bill["remaining_medisave_non_complex_this_year"]
    )
    bill["claimable_medisave"] = min(0.85 * net, medisave_cap)
    bill["out_of_pocket_after_medisave"] = net - bill["claimable_medisave"]

    cols = ", ".join(bill)
    marks = ", ".join(f":{k}" for k in bill)
    db.execute(f"INSERT INTO fct_bill ({cols}) VALUES ({marks})", bill)


SUBSIDY_LABELS = [
    ("chas_subsidy_used_in_bill", "CHAS Subsidy"),
    ("hsg_medication_subsidy", "Subsidies on medication in Healthier SG Medication List"),
    (
        "hsg_medication_gst_absorbtion",
        "GST absorbed (for medications in Healthier SG Medication List)",
    ),
    (
        "hsg_non_medication_subsidy_used_in_bill",
        "Subsidies on all other services, other medications (incl GST), up to visit limit",
    ),
    ("vaccination_subsidy", "Vaccination Subsidy"),
]


def get_bill_view(db, visit, services, medications):
    """Load the saved bill for a visit and shape it for the detail template."""
    bill = db.execute("SELECT * FROM fct_bill WHERE visit_id = ?", (visit["id"],)).fetchone()

    def service_sum(*types):
        return sum(s["service_price"] for s in services if s["service_type"] in types)

    def med_rows(in_list):
        return [
            {"name": m["medication_name"], "price": m["medication_price"]}
            for m in medications
            if bool(m["medication_is_in_healthier_sg_medication_list"]) == in_list
        ]

    return {
        "vaccination_fee": service_sum("vaccination"),
        "cdmp_fee": service_sum(CHRONIC, COMPLICATION),
        "non_cdmp_fee": service_sum("consultation_acute"),
        "healthier_sg_medications": med_rows(True),
        "other_medications": med_rows(False),
        "total_bill_after_gst": bill["total_bill_after_gst"],
        "subsidies": [
            {"name": label, "amount": bill[column]}
            for column, label in SUBSIDY_LABELS
            if bill[column] > 0
        ],
        "net_payable_before_medisave": bill["net_payable_before_medisave"],
        "medisave_payable_amount": bill["claimable_medisave"],
        "net_payable_using_medisave": bill["out_of_pocket_after_medisave"],
        "net_payable_not_using_medisave": bill["net_payable_before_medisave"],
    }

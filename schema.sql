CREATE TABLE IF NOT EXISTS fct_visit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_name TEXT NOT NULL,
    patient_dob DATE NOT NULL,
    patient_sex CHAR(1) NOT NULL,
    patient_chas_tier TEXT NOT NULL,
    patient_hsg_enroled BOOLEAN NOT NULL,
    patient_remaining_medisave_non_complex_this_year NUMERIC,
    patient_remaining_medisave_complex_this_year NUMERIC,
    patient_remaining_flexi_medisave_this_year NUMERIC,
    patient_remaining_chas_subsidy_this_year NUMERIC,
    patient_remaining_hsg_subsidy_svc_other_meds_this_year NUMERIC,
    visit_datetime TIMESTAMP NOT NULL,
    gst_rate_as_of_visit NUMERIC
);

CREATE TABLE IF NOT EXISTS fct_visit_service (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visit_id INTEGER NOT NULL REFERENCES fct_visit (id),
    service_type TEXT NOT NULL,
    service_price NUMERIC
);

CREATE TABLE IF NOT EXISTS fct_visit_medication (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visit_id INTEGER NOT NULL REFERENCES fct_visit (id),
    medication_name TEXT NOT NULL,
    medication_is_in_healthier_sg_medication_list BOOLEAN NOT NULL,
    medication_sdl_maf TEXT,
    medication_price NUMERIC
);

CREATE TABLE IF NOT EXISTS fct_bill (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visit_id INTEGER NOT NULL REFERENCES fct_visit (id),
    visit_datetime TIMESTAMP NOT NULL,
    patient_name TEXT NOT NULL,
    generation_card TEXT,
    chas_tier TEXT,
    hsg_enrolled BOOLEAN NOT NULL,
    visit_has_chronic BOOLEAN NOT NULL,
    visit_is_complex_chronic BOOLEAN NOT NULL,
    total_bill_before_gst NUMERIC,
    total_bill_after_gst NUMERIC,
    remaining_daily_chas_subsidy_before_this_bill NUMERIC,
    remaining_daily_hsg_non_medication_subsidy_before_this_bill NUMERIC,
    remaining_hsg_subsidy_svc_other_meds_this_year NUMERIC,
    remaining_chas_subsidy_this_year NUMERIC,
    remaining_medisave_non_complex_this_year NUMERIC,
    remaining_medisave_complex_this_year NUMERIC,
    max_chas_or_hsg_non_medication_subsidy NUMERIC,
    chas_subsidy_used_in_bill NUMERIC,
    hsg_medication_subsidy_rate_sdl NUMERIC,
    hsg_medication_subsidy_rate_maf NUMERIC,
    hsg_medication_subsidy NUMERIC,
    hsg_medication_gst_absorbtion NUMERIC,
    hsg_non_medication_subsidy_used_in_bill NUMERIC,
    vaccination_subsidy NUMERIC,
    net_payable_before_medisave NUMERIC,
    claimable_medisave NUMERIC,
    out_of_pocket_after_medisave NUMERIC
);

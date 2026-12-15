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
    visit_date DATE NOT NULL,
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

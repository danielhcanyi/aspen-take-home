import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "test.db"))
    app.config["TESTING"] = True
    return app.test_client()


def form(**overrides):
    data = {
        "patient_name": "Tan Ah Kow",
        "patient_dob": "1950-01-31",
        "patient_sex": "m",
        "patient_chas_tier": "blue",
        "patient_hsg_enroled": "yes",
        "patient_remaining_medisave_non_complex_this_year": "500",
        "patient_remaining_medisave_complex_this_year": "700",
        "patient_remaining_flexi_medisave_this_year": "400",
        "patient_remaining_chas_subsidy_this_year": "300",
        "patient_remaining_hsg_subsidy_svc_other_meds_this_year": "200",
        "visit_datetime": "2026-01-15T10:30",
        "gst_rate_as_of_visit": "9",
        "services-0-type": "consultation_chronic",
        "services-0-price": "22",
        "medications-0-name": "Metformin",
        "medications-0-in_hsg_list": "on",
        "medications-0-sdl_maf": "sdl",
        "medications-0-price": "10",
    }
    data.update(overrides)
    return data


def test_post_saves_rows_and_redirects_with_toast(client):
    resp = client.post("/visits", data=form(), follow_redirects=True)
    assert resp.status_code == 200
    assert b"Visit saved successfully" in resp.data
    assert b"Tan Ah Kow" in resp.data

    from app.db import get_db

    with client.application.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM fct_visit").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM fct_visit_service").fetchone()[0] == 1
        med = db.execute("SELECT * FROM fct_visit_medication").fetchone()
        assert med["medication_sdl_maf"] == "sdl" and med["medication_price"] == 10


def test_hsg_list_medication_with_neither_is_rejected(client):
    resp = client.post("/visits", data=form(**{"medications-0-sdl_maf": "neither"}))
    assert resp.status_code == 400
    assert b"must be SDL or MAF" in resp.data
    assert b"Tan Ah Kow" in resp.data  # form is re-rendered with input kept
    assert b"Tan Ah Kow" not in client.get("/").data  # nothing saved


def test_detail_page_renders_dummy_bill(client):
    client.post("/visits", data=form())
    resp = client.get("/visits/1")
    assert resp.status_code == 200
    assert b"Total Bill (after GST)" in resp.data
    assert b"Metformin" in resp.data
    assert client.get("/visits/999").status_code == 404


def test_bill_is_computed_and_saved_on_submit(client):
    client.post(
        "/visits",
        data=form(
            patient_dob="1955-06-01",
            patient_hsg_enroled="no",
            patient_chas_tier="blue",
            **{"medications-0-in_hsg_list": "off"},
        ),
    )
    from app.db import get_db

    with client.application.app_context():
        bill = get_db().execute("SELECT * FROM fct_bill").fetchone()
    assert bill["generation_card"] == "MG"
    assert bill["visit_has_chronic"] and not bill["visit_is_complex_chronic"]
    assert bill["total_bill_after_gst"] == pytest.approx(32 * 1.09)
    assert bill["chas_subsidy_used_in_bill"] == pytest.approx(22 * 1.09)
    net = 32 * 1.09 - 22 * 1.09
    assert bill["claimable_medisave"] == pytest.approx(0.85 * net)

    page = client.get("/visits/1").data
    assert b"CHAS Subsidy" in page and b"(23.98)" in page


def test_hsg_medication_subsidy_uses_sdl_and_maf_rates(client):
    client.post(
        "/visits",
        data=form(
            patient_dob="1940-01-01",
            patient_chas_tier="none",
            **{
                "medications-1-name": "B",
                "medications-1-in_hsg_list": "on",
                "medications-1-sdl_maf": "maf",
                "medications-1-price": "20",
            },
        ),
    )
    from app.db import get_db

    with client.application.app_context():
        bill = get_db().execute("SELECT * FROM fct_bill").fetchone()
    # PG with no CHAS tier: SDL 0.875, MAF 0
    assert bill["hsg_medication_subsidy_rate_sdl"] == 0.875
    assert bill["hsg_medication_subsidy_rate_maf"] == 0
    assert bill["hsg_medication_subsidy"] == pytest.approx(10 * 0.875)
    assert bill["hsg_medication_gst_absorbtion"] == pytest.approx(30 * 0.09)

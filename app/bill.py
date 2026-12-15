def compute_bill(visit, services, medications):
    """Return the bill for a visit.

    PLACEHOLDER: returns a hard-coded dummy bill. Replace the body with the real
    computation; keep the returned shape (the detail template renders it as-is).
    """
    return {
        "non_cdmp_fee_1": 0.00,
        "non_cdmp_fee_2": 0.00,
        "healthier_sg_medications": [
            {"name": m["medication_name"], "price": 0.00}
            for m in medications
            if m["medication_is_in_healthier_sg_medication_list"]
        ],
        "other_medications": [
            {"name": m["medication_name"], "price": 0.00}
            for m in medications
            if not m["medication_is_in_healthier_sg_medication_list"]
        ],
        "total_bill_after_gst": 0.00,
        "subsidies": [
            {"name": "Dummy subsidy", "amount": 0.00},
        ],
        "net_payable_before_medisave": 0.00,
        "medisave_payable_amount": 0.00,
        "net_payable_using_medisave": 0.00,
        "net_payable_not_using_medisave": 0.00,
    }

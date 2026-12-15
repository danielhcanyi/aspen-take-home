# Prompt

Change the Services Options to:
- Vaccination
- Consultation, acute
- Consultation, chronic
- Consultation, complication from chronic condition

## Response

Service options are now Vaccination, Consultation acute, Consultation chronic, and Consultation complication from chronic condition. The stored values are `vaccination`, `consultation_acute`, `consultation_chronic` and `consultation_complication_from_chronic_condition`. The 3 tests pass. The change is committed and pushed to `danielhcanyi-flask-visit-scaffold`; I did not update `flask-visit-scaffold-v2`.


Visits already saved with the old `consultation_chronic_non_cdmp` or `consultation_chronic_cdmp` values will show the raw value on the detail page, since the labels are looked up from the new list.

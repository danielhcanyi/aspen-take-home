for full details of algorithm, see the prompts in `ai_disclosure/claude_sonnet_5_5_agent/04_compute_and_save_bill_at_visit_submission.md` and `ai_disclosure/claude_sonnet_5_5_agent/05_fix_only_subsidize_hsg_meds_by_percentage.md` 

# 1. Sum the fees for services and medications

# 2. Apply the gst rate to get the total bill after gst

# 3. Calculate Subsidies from CHAS if not HSG enrolled
- Check which tier:
  - Common illness
  - Chronic illness simple visit
  - Chronic illness complex visit
- can only claim acute OR chronic subsidies, not both
- query for the remaining daily limit
- Min(visit limit, remaining annual limit, subsidy amount based on PG/MG/CHAS Blue/CHAS Orange/CHAS Green and Simiple/Complex visit)

# 4. Calculate Subsidies from HSG if HSG enrolled
- Subsidies comprise:
  - Subsidies on medication in Healthier SG Medication List
  - GST absorbed (for medications in Healthier SG Medication List)
  - Subsidies on all other chronic-related services, other medications (incl GST), up to visit limit and annual limit
    - Check if this is now a complex visit
    - query for the remaining daily limit
    - Min(remaining daily visit limit, remaining annual limit, subsidy amount based on PG/MG/CHAS Blue/CHAS Orange/CHAS Green and Simiple/Complex visit)
      - same logic as for CHAS subsidies

# 5. Apply HSG by default if enrolled, even if it has been maxed out that day
- Assumption is that the intent is that one person can only make 1 subsidy claim per day whether from CHAS or HSG, but is allowed to bundle the multiple visits in a day as one visit

# 6. Apply Vaccination subsidy if applicable
- Assume full subsidy of vaccination service if no other subsidy applied

# 7. Calculate Medisave amount that can be utilized

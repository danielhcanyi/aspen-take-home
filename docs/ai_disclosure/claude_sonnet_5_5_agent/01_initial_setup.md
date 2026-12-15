# Prompt

Do NOT do any research about medical schemes, work on any business logic or data modeling. i will do that myself. Please do handle the flask GET and POST wirings of the site and the database connection, but do not work on business logic. For dropmenus, their values are snake-case. For date selects, send YYYY-MM-DD.

Also do NOT refer to the current docs in the repo as context while building this project scaffold. however, simply respect that the repo structure has a top-level docs/ directory

build a flask + sqlite standalone docker-hosted project:
* the frontend pages are:
    * home page: listing the visits made, each with a hyperlink to visit the details, and also another button sitting outside the list to add a new visit
    * a form for a new visit, with a submit button, for this form, do wire the POSTing of this form to saving the data straight into the database. Redirect to the home page and show a success toast.
        * Patient details:
            * Patient Name (text)
            * Patient Date of Birth (date select)
            * Patient Sex: M | F (dropmenu)
            * Patient CHAS Tier:  Blue | Orange | Green | None (dropmenu)
            * Patient HSG enroled in clinic: Yes | No (dropmenu)
            * Patient Remaining Medisave non-complex this year (numeric, default 500)
            * Patient Remaining Medisave complex this year (numeric, default 700)
            * Patient Remaining Flexi-Medisave this year (numeric, default 400)
            * Patient Remaining CHAS subsidy this year (numeric)
            * Patient Remaining HSG subsidy this year (numeric)
        * Visit details:
            * Services: scalable list, 1 to many items:
                * Each service has:
                    * Type: Vaccination | Consultation, acute | Consultation, chronic Non-CDMP | Consultation, chronic CDMP
                    * Price (numeric, default 22)
            * Medications: scalable list where one can add remove single medication items, zero to many items
                * Each medication item has:
                    * Name (text)
                    * Is in Healthier SG Medication List (checkbox)
                    * Price (numeric, default 10)
            * Visit date (date select)
            * GST rate as of visit (numeric, default 9)
    * a detail view of any particular visit. Pull the visit data from the database and render / send it to the frontend. Also, start off with sending a dummy object for the bill. I will handle the bill computation logic.
        * contains all the un-editable details submitted through the form
        * also contains an N rows X 2 cols table for displaying the computation of medical fees
            * First row: 'Non-CDMP Consultation, investigation, other services' | fee from backend
            * Second row: 'Non-CDMP Consultation, investigation, other services' | fee from backend
            * Third row: 'Medications on Healthier SG Medication List' | empty column
            * one row per healthier-sg-medication item, name and price coming from the backend
            * Next row: 'Medications not on Healthier SG Medication List' | empty column
            * one row per non-healthier-sg-medication item, name and price coming from the backend
            * Next row: 'Total Bill (after GST)' | amount from backend
            * Next row: 'Subsidies' | empty column
            * one row per subsidy item, name and amount coming from the backend
            * Next row: 'Net payable before Medisave' | amount from backend
            * Next row: 'Amount that can be paid with Medisave' | amount from backend
            * Next row: 'Net Payable if using Medisave' | amount from backend
            * Next row: 'Net Payable if not using Medisave' | amount from backend
       
* the full stack lives in a single container 
* an sqlite file is mounted on the container and sits on the host somewhere in the repo's directory but is ignored
* include a startup script that builds the image and runs the container
    * The startup script also creates the sqlite tables if they do not exist:
        * `fct_visit`
            * `patient_name` (text)
            * `patient_dob` (date)
            * `patient_sex` (Char)
            * `patient_chas_tier` (text)
            * `patient_hsg_enroled` (boolean)
            * `patient_remaining_medisave_non_complex_this_year` (numeric)
            * `patient_remaining_medisave_complex_this_year` (numeric)
            * `patient_remaining_flexi_medisave_this_year` (numeric)
            * `patient_remaining_chas_subsidy_this_year` (numeric)
            * `patient_remaining_hsg_subsidy_this_year` (numeric)
            * `visit_date` (date)
            * `gst_rate_as_of_visit` (numeric)
        * `fct_visit_service`
            * `visit_id` (foreign key to fct_visit)
            * `service_type` (text)
            * `service_price` (numeric)
        * `fct_visit_medication`
            * `visit_id` (foreign key to fct_visit)
            * `medication_name` (text)
            * `medication_is_in_healthier_sg_medication_list` (boolean)
* include pytest infrastructure in the container, and the command to run all tests

Also please advise on how i may deploy an instance of this online for free, and provide instructions for development and testing

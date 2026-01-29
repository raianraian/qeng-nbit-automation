##############################
Automation project repository for QEng NBIT reporting changes. 

Pre-requisites:
- Bulk of the reporting is done manually, extracting reports from Zephyr into Excel
- This costs time and resources, automating via Python easier

Requirements:
- Automate and extract from Zephyr
- Defect Export and Test Export categories
- Access key in Zephyr to pull data from backend

Manual steps to extract Zephyr data:
1. Enter Project
2. Navigate to Zephyr scale
3. Click on reports, using standard reports within Zephyr - same repeatable fields (A, B, F, I, O, Q fields in Excel sheet)
4. List test execution results
5. Populate date range
6. Generates report in Excel

Expectations:
- Automated script for the above steps (essential)
- Code that can spit raw data files into a PDF appropriate for presenting (desirable)

CODE DEPENDENCIES/PRE-REQUISITES (IMPORTANT)
- Use pip install requests pandas python-dateutil openpyxl before running 
- If Field Names are re-named manually, code needs to be altered.



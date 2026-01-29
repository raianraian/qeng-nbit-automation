# nbit test export 
# exports to excel
# pre - requisites: pip install pandas and requests (if on windows)

import requests # for auth requests
import pandas as pd # for exporting to excel
from requests.auth import HTTPBasicAuth # imports helper from requests, may not be necessary with sso

# jira config - unsure if this needs to be hardcoded as different users access  
jira_site = '.atlassian.net'
email = 'enter email'
api_token = 'enter api'


auth = HTTPBasicAuth(email, api_token)
headers = {"Accept": "application/json"}

# project settings, raian populate as needed. version and cycle needed? 
project_ID = "xxxx"
version_ID = "xxxx"
cycle_ID = "xxxx"

# fetch executions 
def fetch_executions(project_ID, version_ID, cycle_ID):
    url = f"{jira_site}/rest/zapi/latest/execution"
    start_at = 0
    max_results = 200
    rows = []

    while True:
        params = {
            "projectID": project_ID,
            "versionID": version_ID, # needed?
            "cycleID": cycle_ID, # needed?
            "offset": start_at
        }

        r = requests.get(url, headers=headers, auth=auth, params=params)
        r.raise_for_status()
        data = r.json()

        executions = data.get("executions", [])
        if not executions:
            break 
        
        for ex in executions: 
            rows.append({
                "Executed By": ex.get("executedByDisplay"),
                "Execution Type": ex.get("issueTypeName"), 
                "Execution Date": ex.get("executedOn"),
                "Execution Result": (ex.get("status") or {}).get("name"),
                "Test Cycle Name": ex.get("cycleName")
            })

        start_at += len(executions)
        if len(executions) < max_results:
            break 

    return pd.DataFrame(rows)

#main 
if __name__ == "__main__":
    df = fetch_executions(project_ID, version_ID, cycle_ID)
    df.to_excel("NBIT_Test_Export.xlsx", index=False)
    print(f"\nReport generated: NBIT_Test_Export.xlsx ({len(df)} rows)")
# NBIT defect export 
# ignore hashed notes as for own reference and learning 
# THIS CODE IS RUBBISH! 


import requests # for auth requests
import pandas as pd # for exporting to excel
import numpy as np
from requests.auth import HTTPBasicAuth # imports helper from requests, may not be necessary with sso
from dateutil.parser import isoparse
from datetime import datetime # to calculate days open
from numpy import rows

#config - unsure if this needs to be hardcoded as different users will access  
jira_site = '.atlassian.net'
email = 'enter email'
api_token = 'enter api'

#example JQL, need to populate with required fields
JQL = 'project = xxx AND issuetype = Bug ORDER BY created DESC'

#unsure if necessary due to pol's sso
auth = HTTPBasicAuth(email, api_token)
headers = {"Accept": 'application/json'}

#find custom fields 
def get_field_mapping(): # defines new function for get field mapping
    url = f"{jira_site}/rest/api/3/field" # lists all fields in jira, for custom export
    r = requests.get(url, headers=headers, auth=auth) # get request auth and headers
    r.raise_for_status() # prevents failures and shows error msg
    fields = r.json() # converts json to python list
    return {f["name"]: f["id"] for f in fields} # creates dictionary mapping

#get issues
def fetch_issues(jql, field_ids):
    url =f"{jira_site}/rest/api/3/search"
    start_at = 0 
    max_results = 100 
    rows=[]

    while True:
        body = {
            "jql": jql, 
            "startAt": start_at,
            "maxResults": max_results,
            "fields": list(field_ids.values()) + [
                "issuetype", "summary", "project", "status", "priority", "created", "resolutiondate"
            ]
        }
        r = requests.post(url, headers=headers, auth=auth, json=body)
        r.raise_for_status()
        data = r.json()

        issues = data.get("issues", [])
        if not issues:
            break 

        for issue in issues:
            f = issue["fields"]
            created = f.get("created")
            resolved = f.get("resolutiondate")

            #days open calc
            if resolved:
                d_open = (datetime.fromisoformat(resolved[:-1]) - datetime.fromisoformat(created[:-1])).days
            else:
                d_open = (datetime.now() - datetime.fromisoformat(created[:-1])).days
            
            rows.append({
                "Type": f["issuetype"]["name"],
                "Key": issue["key"],
                "Project": f["project"]["name"],
                "Status": f["status"]["name"],
                "Resolver Team": f.get(field_ids.get("Resolver Team")),
                "Test Phase": f.get(field_ids.get("Test Phase")),
                "Severity": f.get(field_ids.get("Severity")),
                "Priority": f["priority"]["name"] if f.get("priority") else None,
                "Created": created,
                "Resolved": resolved,
                "RCA": f.get(field_ids.get("RCA")),
                "Summary": f["summary"],
                "Days Open": d_open
            })

        start_at += len(issues)
        if len(issues) < max_results:
            break 

    return pd.DataFrame(rows)
 
#main
if __name__ == "__main__":
    field_map = get_field_mapping()
    needed = {
        "Resolver Team": field_map.get("Resolver Team"),
        "Test Phase": field_map.get("Test Phase"),
        "Severity": field_map.get("Severity"),
        "RCA": field_map.get("RCA")
    }

    df = fetch_issues(JQL, needed)
    df.to_excel("NBIT_Defect_Export.xlsx", index=False)
    print("Exported NBIT_Defect_Export.xlsx")
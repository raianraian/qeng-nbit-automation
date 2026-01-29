#NBIT AUTOMATION 
#IGNORE HASHED COMMENTS FOR OWN LEARNING 

import os #reads environment vars so no hardcoding
import logging #automation logs
import requests #rest api calls to jira
import pandas as pd 
from datetime import datetime #datetime calcs
from requests.auth import HTTPBasicAuth
from dateutil.parser import isoparse #jira ISO to python datetime

# CONFIG - raian add in
JIRA_SITE = os.environ['JIRA_SITE']
JIRA_EMAIL = os.environ['JIRA_EMAIL'] # needs to be a service account 
JIRA_API_TOKEN = os.environ['JIRA_API_TOKEN']

#populate with req fields - raian
JQL = 'project=xxx AND issuetype = Bug ORDER BY created DESC'
OUTPUT_FILE = 'NBIT_Defect_Export.xlsx'

REQUIRED_FIELDS = [
    'Resolver Team',
    'Test Phase',
    'Severity',
    'RCA',
] #will fail if custom field doesn't exist

# LOGGING
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s'
) #necessary for automation

# AUTH 
auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN) #jira API credentials object
headers = {'Accept': 'application/json'} #jira return json
session = requests.Session() #connections and retry
session.auth = auth 
session.headers.update(headers) #no repeating credentials

# HELPERS
def calculate_days_open(created, resolved):
    created_dt = isoparse(created)
    if resolved: 
        return (isoparse(resolved) - created_dt).days
    return (datetime.now(tz=created_dt.tzinfo) - created_dt).days
#created and resolved strings to datetime objects
#timezone subtraction - necessary? isolated so resuable

def get_field_mapping():
    url = f'{JIRA_SITE}/rest/api/3/field' #/field endpoint for all fields
    r = session.get(url)
    r.raise_for_status() #error if request fails
    return {f['name']: f['id'] for f in r.json()} #dictionary mapping

def fetch_issues(jql, field_ids):
    url = f'{JIRA_SITE}/rest/api/3/search'
    start_at = 0
    max_results = 100 
    rows = [] #for conversion to DF

    while True: #loop continuation until fewer than maxresults returned
        body = {
            'jql': JQL,
            'startAt': start_at,
            'maxResults': max_results,
            'fields': list(field_ids.values()) + [
                'issuetype',
                'summary',
                'project',
                'status',
                'priority',
                'created',
                'resolutiondate',
            ],
        }

        r = session.post(url, json=body)
        r.raise_for_status()
        data = r.json()

        issues = data.get('issues', [])
        if not issues:
            break

        for issue in issues:
            f = issue['fields']
            created = f.get('created')
            resolved = f.get('resolved')

            rows.append({
                'Key': issue['key'],
                'Project': f['project']['name'],
                'Type': f['issuetype']['name'],
                'Status': f['status']['name'],
                'Priority': f['priority']['name'] if f.get('priority') else None,
                'Severity': f.get(field_ids['Severity']),
                'Resolver Team': f.get(field_ids['Resolver Team']),
                'Test Phase': f.get(field_ids['Test Phase']),
                'RCA': f.get(field_ids['RCA']),
                'Created': created,
                'Resolved': resolved,
                'Days Open': calculate_days_open(created, resolved),
                'Summary': f['summary'],
            })
        start_at += len(issues)
        logging.info('Fetched %d issues', start_at)

    return pd.DataFrame(rows)

#MAIN
#logs start of export, field mappping from JIRA, validates fields, field_ids dictionary, fetch issues for data, converts to excel using pandas, logs no. of rows exp
def main():
    logging.info('Starting Jira export')
    field_map = get_field_mapping()
    missing = [f for f in REQUIRED_FIELDS if f not in field_map]
    if missing: 
        raise RuntimeError(f'Missing Jira fields: {missing}')
    field_ids = {name: field_map[name] for name in REQUIRED_FIELDS}
    df = fetch_issues(JQL, field_ids)
    df.to_excel(OUTPUT_FILE, index=False)
    logging.info('Export complete: %s (%d rows)', OUTPUT_FILE, len(df))
    
#executable as standalone programme
if __name__ == '__main__':
    main()
# -*- coding: utf-8 -*-
"""
Created on Tue Apr  5 14:41:17 2022

@author: rfrancis
"""

import snowflake.connector as snow
#from precoa_sql import  sql
from tqdm import tqdm
import threading
import config
snow.warehouse = config.warehouse



def process_queries(queries):
    threads = []
    for query in tqdm(queries, desc = 'Processing Queries'): 
        thread = threading.Thread(target = snow.do_sql, args=(query, 'analyst'))
        thread.start()
        threads.append(thread)
        
        if len(threads) > 3:
            for t in threads: 
                t.join()
            threads = []
    for t in threads: 
        t.join()
    return True



def get_event_type(campaign_id): # OBTAINS EVENT TYPES FOR ALL CAMPAIGN IDS
    query = """
    select "id", "fk_campaign_location_type"
    from harbor.crm.campaigns
    
    """
    data = snow.read_sql(query, use_cache= True).set_index('id')
    location_type_id = data['fk_campaign_location_type'].get(campaign_id)

    if location_type_id == 1:
        return 'ACEP'
    if location_type_id == 2:
        return 'VCEP'
    else:
        return None


def get_campaigns(): # GETS ALL INTERACTIONS WITH A CAMPAIGN ID
    query= f"""
    select distinct( campaign_id)
    from {config.table_name}
    where campaign_id is not NULL
    """
    data = snow.read_sql(query, use_cache=True)
    data.columns = data.columns.map(lambda x: x.lower())
    data['campaign_id'] = data['campaign_id'].astype(int)
    return data['campaign_id'].values
    
def label_based_on_campaign(): # LABELS ALL BASED ON THE CAMPAIGN ID
    campaigns = get_campaigns()
    sub_leadsources = {'ACEP': [], 'VCEP':[]}
    
    
    
    for campaign_id in tqdm(campaigns):
        event_type = get_event_type(campaign_id)
        if event_type == 'ACEP':
            sub_leadsources['ACEP'].append(campaign_id)
        if event_type == 'VCEP':
            sub_leadsources['VCEP'].append(campaign_id)
    
    queries = []
    for key in sub_leadsources.keys():
        vals = [int(val) for val in sub_leadsources[key]]
        query = f"""
            UPDATE {config.table_name}
           SET sub_leadsource =  '{key}'
           where campaign_id in {tuple(vals)}
           and leadsource_code in (41, 50)
        """
        queries.append(query)
    process_queries(queries)
        

#---------------------------------------------------------------------


def get_vcep_event_attends(table_name):
    query = f"""
    
    
    select lead_id, min(date) first_event from {table_name}
    where interaction_id in (34, 32) -- 35 is VCEP RSVP and 37 is VCEP Event attendeds
    group
    by lead_id
    
    """
    data = snow.read_sql(query=query, use_cache=True)
    data.columns = data.columns.map(lambda x: x.lower())

    return data.set_index('lead_id')


def get_all_acep_events(table_name):
    query = f"""
    select * from {table_name}
    where leadsource_code = 50
    and lead_id is not NULL
    and sub_leadsource is NULL
    """

    data = snow.read_sql(query, use_cache=True)
    data.columns = data.columns.map(lambda x: x.lower())
    return data


def tag_data(ids, table_name=config.table_name):
    ids = [int(x) for x in ids]
    query = f"""
    
    UPDATE {table_name}
           SET sub_leadsource =  'VCEP'
           where id in {tuple(ids)}
           and leadsource_code in (41, 50)
           
    """
    snow.do_sql(query, role='analyst')
    return




def main():
    print("Labeling campaigns")
    label_based_on_campaign()
    table_name = config.table_name
    
    print("Getting VCEP Event Attends")
    vcep_attends = get_vcep_event_attends(table_name)

    print("Getting ACEP Event Attends")
    acep_events = get_all_acep_events(table_name)

    ids = []

    p = []
    print("Tagging based on attends")
    for lead in tqdm(vcep_attends.index, desc='TAGGING VCEP STUFF'):
        date = vcep_attends.loc[lead, 'first_event']

        mask = acep_events['lead_id'] == lead  # ONLY THIS LEADS EVENTS
        mask = mask & (acep_events['date'] >= date)  # ALL ACEP INTERACTIONS AFTER THE VCEP EVENT

        values = acep_events[mask]  # USE THE FILTERS ABOVE
        ids.extend(values['id'].values)  # ADD TO THE LIST OF IDS

        if len(ids) > 1000:
            thread = threading.Thread(target=tag_data, args=(
                ids[:],))  # THAT LIST[:] ensures that a copy of the list is passed rather than a reference.
            thread.start()
            p.append(thread)
            ids = []

        if len(p) > 15:
            for t in p:
                t.join()
            p = []
    if len(ids) > 0:
        tag_data(ids)

# -*- coding: utf-8 -*-
"""
Created on Mon May  9 14:49:59 2022

@author: rfrancis
"""

import snowflake.connector as snow
from tqdm import tqdm



def get_touchpoint_ids():
    query = """
    
    select touchpoint_id, description from DATABASE.SCHEMA.touchpoints
    
    group by touchpoint_id, description
    """
    data= snow.read_sql(query)
    data.columns = data.columns.map(lambda x: x.lower())
    data = data.set_index('touchpoint_id')
    return data



ids = get_touchpoint_ids()

def get_store_coverage(index):
    query = f"""
        select count(distinct store_id) counts  from DATABASE.SCHEMA.touchpoints
        where touchpoint_id = {index}
    """
    data =snow.read_sql(query, use_cache=True)
    return data.iloc[0]['COUNTS']
    
def get_touchpoint_count(index):
    query = f"""
        select count(id)  counts  from DATABASE.SCHEMA.touchpoints
        where touchpoint_id = {index}
        
    """
    data =snow.read_sql(query, use_cache=True)
    return data.iloc[0]['COUNTS']

def get_null_store_count(index):
    query = f"""
        select count(id)  counts  from DATABASE.SCHEMA.touchpoints
        where touchpoint_id = {index}
        and store_id is NULL
        
    """
    data =snow.read_sql(query, use_cache=True)
    return data.iloc[0]['COUNTS']



for index in tqdm(ids.index):
    ids.loc[index, 'distinct_stores'] = get_store_coverage(index)
    ids.loc[index, 'touchpoint_count'] = get_touchpoint_count(index)
    ids.loc[index, 'null_store_counts'] = get_null_store_count(index)
    
    
ids['pct_missing'] = ids['null_store_counts']/ ids['touchpoint_count']
ids['pct_missing']  = ids['pct_missing'] * 100


# -*- coding: utf-8 -*-
"""
Created on Mon Jan 30 15:01:52 2023

@author: sfriesen
"""

import snowflake.connector as snow
from tqdm import tqdm

import config


# get a list of the distinct campaign names with NULL campaign labels
def get_broken_campaigns():
    query = """
        SELECT DISTINCT AD_ID, CAMPAIGN_NAME, REGEXP_SUBSTR(AD_GROUP_NAME, '[0-9][0-9][0-9][0-9][0-9][0-9]') AS ID , REGEXP_SUBSTR(CAMPAIGN_NAME,'[0-9][0-9][0-9][0-9][0-9]') AS FHID
        FROM SUPERMETRICS.FACEBOOK.FBADS_AD
        WHERE FHID IS NULL
            AND ACCOUNT_NAME NOT LIKE 'Planning Daisies - Gated Content'
    """

    snow.read_sql(query, use_cache = True)
    data = snow.read_sql(query, use_cache = True)
    data.columns = data.columns.map(lambda x: x.lower())
    return data


# get fh info
def get_fhs():
    query = """
    SELECT DISTINCT "fk_funeral_home_id" , "id" 
    FROM HARBOR.CRM.CAMPAIGNS 
    """

    snow.read_sql(query, use_cache = True)
    fh_data = snow.read_sql(query, use_cache = True)
    fh_data.columns = fh_data.columns.map(lambda x: x.lower())
    fh_data = fh_data.astype({'id': 'string'})
    # data = data.set_index('id')['fk_funeral_home_id'].to_dict()
    fh_data
    
    return fh_data


def main():
    broken_campaign_names = get_broken_campaigns()
    fhs = get_fhs()
    broken_campaigns = broken_campaign_names.merge(fhs, 'inner', on = 'id')
    broken_campaigns = broken_campaigns.set_index('ad_id')['fk_funeral_home_id'].to_dict()
    
    for ad_id in tqdm(broken_campaigns.keys(), desc = 'Updating missing fh ids for facebook impressions'):
            funeral_home_id = broken_campaigns[ad_id]            
        
            query = f"""
            UPDATE {config.table_name}
            SET funeral_home_id = '{funeral_home_id}'
             where funeral_home_id is NULL
             and description = 'Facebook impression'
             and external_id = '{ad_id}'          
            """
            snow.do_sql(query, 'analyst')
            
if __name__ == '__main__':
    main()
            
   
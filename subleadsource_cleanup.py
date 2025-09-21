# -*- coding: utf-8 -*-
"""
Created on Tue Apr  5 14:41:17 2022

@author: rfrancis
"""

import snowflake.connector as snow
from tqdm import tqdm

import config
snow.warehouse = config.warehouse



def do_subleadsource_replacements():
    replacements = {'Funeral Home - ACEP Webinar': 'VCEP'
    , 'Funeral Home - In Person ACEP': 'ACEP'
    , 'VMP - Gated Content': 'Internet VMP'
    , 'Funeral Home - Gated Content':'Internet'
                }
    
    for original in tqdm(replacements.keys(),desc = 'Renaming Subleadsources'):
        new_val = replacements[original]
    
        query = f"""
        UPDATE {config.table_name}
           SET sub_leadsource = '{new_val}'
            where sub_leadsource = '{original}'
        """
        snow.do_sql(query, 'analyst')
        
        
        
def get_leadsources():
    query = """
    select 
    LEAD_SOURCE_CODE
    , LEAD_SOURCE_NAME
    from DATABASE.SCHEMA.leadsource

    """
    
    snow.read_sql(query, use_cache = True)
    data = snow.read_sql(query, use_cache = True)
    data.columns = data.columns.map(lambda x: x.lower())
    data = data.set_index('lead_source_name')['lead_source_code'].to_dict()
    data['VCEP'] = data['ACEP'] # SUBLEADSOURCE ACEP ITEMS WILL BE RE-TAGGED
    return data




def do_leadsource_replacements():
    
    # CHECK FOR ALL LEADSOURCES
    leadsources = get_leadsources() # OBTAINS A DICTIONARY OF ALL LEADSOURCES
    for leadsource_name in tqdm(leadsources.keys(), desc = 'Setting Leadsources correctly'):
        leadsource_code = leadsources[leadsource_name]
        query = f"""
        UPDATE {config.table_name}
           SET leadsource_code = '{leadsource_code}'
            where sub_leadsource = '{leadsource_name}'
            and leadsource_code = 999
        """
        snow.do_sql(query, 'analyst')
    
    
    
def fix_missing_subleadsources():
    
    leadsources = get_leadsources()
    for leadsource_name in tqdm(leadsources.keys(), desc = 'Updating missing subleadsources'):
        leadsource_code = leadsources[leadsource_name]
        
        query = f"""
        UPDATE {config.table_name}
        SET sub_leadsource = '{leadsource_name}'
         where sub_leadsource is NULL
         and leadsource_code = {leadsource_code}                
        """
        snow.do_sql(query, 'analyst')
    


def main():
    do_subleadsource_replacements()
    do_leadsource_replacements()
    fix_missing_subleadsources()
    
    return

    
    
    

    

if __name__ == '__main__':
    main()

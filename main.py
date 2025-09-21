# POTATO

import time

import pandas as pd
import snowflake.connector as snow
from tqdm import tqdm

import config as configuration
import subleadsource_cleanup
import tag_vcep
import error_emailer as ee

table_name = configuration.table_name
snow.warehouse = configuration.warehouse
testing = False


def get_config():  # WE WANT TO Re-write this to not use XLS and instead use a format better suited for git diffs.
    #data =pd.read_csv('config.txt', sep = '\t')
    data = pd.read_excel('config.xls')
    data = data.fillna('')

    # Cleans up values where the data starts with 
    for col in data.columns:
        for row in data.index:
            val = data.loc[row, col]
            if str(val).startswith("' "):  # data cleaning for Excel weirdness
                val = "'" + val[2:]
                data.loc[row, col] = val
    return data


def try_drop(kind, name):
    kind = kind.upper()
    assert kind in ['VIEW', 'TABLE']
    try:
        snow.do_sql(f'DROP {kind} {name}', 'analyst')
    except Exception:
        pass
    return


def get_query(config):
    # SELECT PART OF THE STATEMENT

    vals = []
    date_col = ''

    for key, item in config.items():
        item = str(item)
        if key not in ('where', 'from_query'):
            if "'" not in item:
                if '"' not in item:
                    try:
                        pd.to_numeric(item)
                    except ValueError:
                        if item != 'NULL':
                            item = f'"{item}"'
            if item != 'NULL':
                try:
                    pd.to_numeric(item)
                except ValueError:
                    if key not in ('date', 'leadsource_code', 'volume'):
                        item = 'to_char(' + item + ')'
                    if key == 'date':
                        item = 'to_date(' + item + ')'

            val = f"{item} {key}"
            vals.append(val)
        if key == 'date':
            date_col = item

    select = """
    select 

    """ + '\n,'.join(vals)

    # FROM 
    _from = f"""
    FROM 
    {config['from_query']}
    """

    # WHERE
    where = f"""
    WHERE
    {date_col} is NOT NULL
    {config['where']}
    """

    vals = []
    for key, item in config.items():
        item = str(item)
        if key not in ('where', 'from_query', 'volume'):
            if item[0] != "'":
                if 'case' not in item.lower():
                    try:
                        pd.to_numeric(item)
                    except ValueError:
                        if '"' not in item:
                            item = f'"{item}"'

                        if item != '"NULL"':
                            vals.append(item)
                if 'case' in item.lower():
                    vals.append(key)

    vals = set(vals)

    group_by = """
    group by 
    """ + "\n,".join(vals)
    query = select + _from + where + group_by
    return query


def main():
    # The query Config / The input used to create the query

    config = get_config()
    config = config.replace('"NULL"', "NULL")
    config = config.replace("'NULL'", "NULL")

    queries = []

    # Fills our list of queries
    for num in tqdm(range(0, len(config))):
        query = get_query(config.iloc[num])
        kind = config.iloc[num]['description']

        print(num, kind)
        check = query + '\n LIMIT 1'  # Creates a check variable
        try:
            if testing == True: #quick testing mode
                query = query + '\n LIMIT 1000'
            results = len(snow.read_sql(check, use_cache=True))
            # Comment out below to bybass results check
            ##assert results == 1  # Checks the resutls of each query and will pause the process for anything coming up short
            if results !=1:
                raise Exception('Source table returns empty query')
            else:
                queries.append(query)
        except Exception as e:
            print(e)
            error = str(num)+kind+'\n\n'+str(e)
            ee.send_mail(error)

    # Creates a single query out of our list of queries
    query = '\n UNION ALL\n'.join(queries)

    query = f""" CREATE VIEW {table_name}_VIEW
    AS
    """ + query

    try_drop('view', table_name + '_VIEW')
    snow.do_sql(query, "analyst")  # CREATE VIEW using new query

    try_drop('table', table_name + '_STAGING')
    snow.do_sql(f"""create table {table_name}_STAGING AS select 
                ROW_NUMBER() over (order by date asc) id, * from {table_name}_VIEW""",
                'analyst')  # CREATE STAGING TABLE FROM VIEW

    try_drop('table', table_name)
    snow.do_sql(f"ALTER TABLE {table_name}_STAGING RENAME TO {table_name}", 'analyst')  # REPLACE TABLES OUT


if __name__ == '__main__':
    main()
    time.sleep(10)  # GIVE SNOWFLAKE 10 seconds to finish processing everything we just did to it.
    tag_vcep.main() # Tag VCEP Events Correctly
    subleadsource_cleanup.main() # Cleans Up subleadsource

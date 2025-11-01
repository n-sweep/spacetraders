# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: hydrogen
#       format_version: '1.3'
#       jupytext_version: 1.16.6
#   kernelspec:
#     display_name: Python3
#     language: python
#     name: Python3
# ---

# %%
from spacetraders.src.agent import Agent
from spacetraders.src.utils import managed_connection
from spacetraders.src.database import waypoints_to_database, systems_to_database

# %% [markdown]
# # Template Notebook


# %%
def make_query(query: str):
    with managed_connection(db) as con:
        res = con.cursor().execute(query)
        columns = [d[0] for d in res.description]
        output = [dict(zip(columns, item)) for item in res.fetchall()] 
    return output


# %%
db = '.data/st.db'
agent = Agent(db, 'DR_MOBUTU')

# %%
agent.data

# %%
result = make_query('select * from agents')
result

# %%
systems = agent.get({'endpoint': 'systems'})['data']
systems_to_database(db, systems)

# %%
waypoints = {}
for sys in [s['symbol'] for s in systems]:
    endpoint = f"systems/{sys}/waypoints"
    waypoints = agent.get({'endpoint': endpoint})['data']
    waypoints_to_database(db, waypoints)

# %%
endpoint = f"systems/{'-'.join(agent.hq.split('-')[:2])}/waypoints"
agent.get({'endpoint': endpoint})['data']

# %%
for wp in waypoints['data']:
    print(wp['symbol'])

# %%
waypoints['data'][0]

# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%
# %%

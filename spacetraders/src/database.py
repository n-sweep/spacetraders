from __future__ import annotations

from spacetraders.src.utils import managed_connection

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from spacetraders.src.agent import Agent


def systems_to_database(db: str, systems: list[dict]|dict) -> None:

    keys = ['symbol', 'sectorSymbol', 'type', 'x', 'y', 'constellation', 'name']
    queries = {}

    if isinstance(systems, dict):
        systems = [systems]

    for sys in systems:
        # systems query
        ks = ','.join(keys)
        qs = ','.join('?' * len(keys))
        query = f"INSERT OR IGNORE INTO systems ({ks}) VALUES ({qs})"
        queries[query] = queries.get(query, []) + [tuple(sys[k] for k in keys)]

    with managed_connection(db) as con:
        for query, data in queries.items():
            con.executemany(query, data)


def waypoints_to_database(db: str, waypoints: list[dict]|dict) -> None:

    keys = ['symbol', 'systemSymbol', 'type', 'x', 'y', 'faction', 'isUnderConstruction']
    queries = {}

    if isinstance(waypoints, dict):
        waypoints = [waypoints]

    for wp in waypoints:

        wp = wp.copy()
        wp['faction'] = wp.get('faction', {}).get('symbol')

        # waypoint query
        ks = ','.join(keys)
        qs = ','.join('?' * len(keys))
        query = f"INSERT OR IGNORE INTO waypoints ({ks}) VALUES ({qs})"
        queries[query] = queries.get(query, []) + [tuple(wp[k] for k in keys)]

        # chart query
        if chart:=wp.get('chart'):
            keys = ['symbol'] + list(chart.keys())
            ks = ','.join(keys)
            qs = ','.join('?' * len(keys))
            query = f"INSERT OR REPLACE INTO charts ({ks}) VALUES ({qs})"
            queries[query] = queries.get(query, []) + [tuple([wp['symbol']] + list(chart.values()))]

        # trait query
        for trait in wp['traits']:
            ks = ', '.join(k:=trait.keys())
            qs = ', '.join('?' * len(k))
            query = f"INSERT OR IGNORE INTO traits ({ks}) VALUES ({qs})"
            data = tuple(trait.values())
            queries[query] = queries.get(query, []) + [data]

            # waypoint <> trait relationship query
            query = "INSERT OR IGNORE INTO entity_traits (symbol, trait, type) VALUES (?, ?, ?)"
            data = (wp['symbol'], trait['symbol'], 'waypoint')
            queries[query] = queries.get(query, []) + [data]

    with managed_connection(db) as con:
        for query, data in queries.items():
            con.executemany(query, data)


def factions_to_database(db: str, factions: list) -> None:

    keys = ['symbol', 'name', 'description', 'headquarters', 'isRecruiting']
    all_traits = {}

    with managed_connection(db) as con:

        for faction in factions:
            data = [faction[k] for k in keys]
            query = f"INSERT OR IGNORE INTO factions ({','.join(keys)}) VALUES ({','.join('?' * len(keys))})"
            con.execute(query, data)

            for trait in faction['traits']:
                all_traits[trait['symbol']] = trait
                con.execute(
                    "INSERT OR IGNORE INTO entity_traits (symbol, trait, type) VALUES (?, ?, ?)",
                    (faction['symbol'], trait['symbol'], 'faction')
                )
        traits = list(all_traits.values())
        keys = ', '.join(k:=traits[0].keys())
        qs = ', '.join('?' * len(k))
        con.executemany(
            f"INSERT OR IGNORE INTO traits ({keys}) VALUES ({qs})",
            (tuple(t.values()) for t in traits)
        )


def query_factions(agent: Agent) -> list:
    with managed_connection(agent.db) as con:
        query = "SELECT * FROM factions"
        return con.cursor().execute(query).fetchall()


def get_faction_names(agent: Agent) -> list:
    factions = query_factions(agent)

    if not factions:
        payload = {'endpoint': 'factions', 'params': {'limit': 20}}
        factions = agent.get(payload)['data']
        factions_to_database(agent.db, factions)

    return [f[0] for f in query_factions(agent)]

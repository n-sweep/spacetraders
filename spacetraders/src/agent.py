import os
import json
import logging

from spacetraders.src.utils import RequestHandler, managed_connection, enumerate_choice
from spacetraders.src.database import get_faction_names
from spacetraders.src.entities import BaseEntity


logging.basicConfig(
    filename='./test.log',
    format="%(levelname)s:%(message)s",
    encoding='utf-8',
    level=logging.INFO
)

with open(os.path.expanduser('~/.config/spacetraders/account')) as f:
    ACCOUNT_TOKEN = f.read().strip()


class Agent(BaseEntity):

    def __init__(self, db: str, symbol: str = '') -> None:
        self.db = db
        self.rh = RequestHandler()
        self.symbol, self.faction = self.get_symbol(symbol)
        self.token = self.get_token()

        self.data = self.request_data()
        self.hq = self.data['headquarters']

    def request(self, payload: dict) -> dict:
        """Send a payload to the RequestHandler for processing.
        Requests requiring authorization will have it added to the headers here.

        Parameters
        ----------
        payload
            a dictionary containing the endpoint and keyword args for a request

        Returns
        -------
        JSON result of the request
        """
        payload = payload.copy()
        authed_req = 'my/' in payload['endpoint']

        if authed_req:
            payload.update({'headers': {'Authorization': f'Bearer {self.token}'}})

        result = self.rh.process(payload)

        with managed_connection(self.db) as con:
            query = 'INSERT INTO requests (agent_symbol, request, response) VALUES (?, ?, ?)'
            data = (self.symbol, json.dumps(payload), json.dumps(result))
            con.execute(query, data)

        if 'data' not in result:
            logging.error(f"SpaceTraders Error: {result['error']}")

        return result

    def get(self, payload: dict) -> dict:
        """Send a GET request

        Returns
        -------
        dict: the result of the request
        """

        payload['method'] = 'GET'
        return self.request(payload)

    def post(self, payload: dict) -> dict:
        """Send a POST request

        Returns
        -------
        dict: the result of the request
        """

        payload['method'] = 'POST'
        return self.request(payload)

    def request_data(self) -> dict:
        """Request agent data, re-register if a server reset has occurred

        Returns
        -------
        dict: the result of the `my/agent` request
        """

        res = self.get({'endpoint': 'my/agent'})

        if 'error' in res:

            # a 4113 error means there has been a server reset and we simply need to re-register
            if res['error']['code'] == 4113:
                logging.info('server reset, re-registering...')
                res = self.register(self.symbol, self.faction)

            else:
                raise ValueError(res['error']['message'])

        return res['data']

    def register(self, symbol: str, faction: str) -> dict:
        """Register a new agent

        Returns
        -------
        dict: the result of the registration call
        """

        logging.info(f"registering new agent: {symbol}")

        result = self.post({
            'endpoint': 'register',
            'headers': {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {ACCOUNT_TOKEN}'
            },
            'data': json.dumps({'symbol': symbol, 'faction': faction})
        })

        if 'data' in result:
            logging.info('registration successful')
        else:
            raise

        data = result['data']
        agent = data['agent']
        symbol = agent['symbol']

        with managed_connection(self.db) as con:
            query = 'INSERT OR REPLACE INTO agents (symbol, account_id, token) VALUES (?, ?, ?)'
            data = (symbol, agent['accountId'], data['token'])
            con.execute(query, data)

        return result

    def get_token(self) -> str:
        """Get the agent's token from the database

        Returns
        -------
        str: agent's security token
        """

        with managed_connection(self.db) as con:
            cur = con.cursor()
            query = f'SELECT token FROM agents WHERE symbol == "{self.symbol}"'
            res = cur.execute(query).fetchone()[0]

        return res

    def get_symbol(self, symbol: str = '') -> tuple:
        """Get the symbol for the agent; if it doesn't exist, register a new agent

        Returns
        -------
        tuple: agent's symbol and faction
        """

        # If a symbol is provided at instantiation, we must check if that agent
        # already exists in the datbase. If it does, we must retrieve its
        # faction as well if it does not, we must prompt the user for a faction
        # as well register a new agent.
        # If a symbol is not provided at instantiation, we must prompt the user
        # to choose one from the database or create a new agent.

        with managed_connection(self.db) as con:
            cur = con.cursor()
            agents = {a[0]: a[1] for a in cur.execute('SELECT symbol, faction FROM agents').fetchall()}

        if symbol:
            logging.info(f"symbol provided: {symbol}")
            if symbol in agents:
                faction = agents[symbol]
            else:
                logging.info("symbol not found in database")
                faction = enumerate_choice(get_faction_names(self), 'Choose a Faction:')
                self.register(symbol, faction)

        else:
            choices = list(agents.keys()) + [new_agent:='Create a new Agent']
            symbol = enumerate_choice(choices, 'Choose an Agent:')
            if symbol == new_agent:
                symbol = input('Choose a Symbol for your new Agent:\n')
                faction = enumerate_choice(get_faction_names(self), 'Choose a Faction:')
                self.register(symbol, faction)
            else:
                faction = agents[symbol]

        return symbol, faction

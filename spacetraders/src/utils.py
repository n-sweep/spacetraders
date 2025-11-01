import logging
import os
import requests
import sqlite3
import time

from contextlib import contextmanager
from typing import Iterator


def enumerate_choice(iterable: list, message: str = '') -> str:
    if message:
        print(message)
    for i, item in enumerate(iterable, 1):
        print(f'{i}) {item}')

    return iterable[int(input('> ')) - 1]


@contextmanager
def managed_connection(database: str) -> Iterator:
    """A context manager for sqlite3 database

    Parameters
    ----------
    database
        the path to the database to be connected

    Returns
    -------
    yields a connection inside a context manager
    """

    con = sqlite3.connect(database)
    try:
        yield con
        con.commit()
    except Exception as e:
        con.rollback()
        raise e
    finally:
        con.close()


class RequestHandler:

    base_url: str = 'https://api.spacetraders.io/v2/'

    def __init__(self, rate: float = 0.5) -> None:
        self.rate = rate
        self.last_processed_time = 0

    def process(self, payload: dict) -> dict:

        endpoint = payload.pop('endpoint')
        payload['url'] = os.path.join(self.base_url, endpoint)

        logging.info(f"Requesting {payload['url']}")

        if (elapsed:=time.time() - self.last_processed_time) < self.rate:
            s = self.rate - elapsed
            logging.info(f'Rate limiting: {s}s')
            time.sleep(s)

        return requests.request(**payload).json()

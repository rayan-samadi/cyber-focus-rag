from git import Repo
from src.cyber_focus_rag.ingestion.data import repos

import wget


"add 2 ways of updating and check updates"


def is_exist(dir: str):
    ...

def derjoin(dir:str, raw:str):
    ...


def fetch_repos(data: repos, raw:str):
    for i in data:
        url = "".join(i.values())
        if url.endswith(".git"):
            repo = Repo(url,raw + "".join(i))
        else:
            wget.download(url, raw + "".join(i))
            


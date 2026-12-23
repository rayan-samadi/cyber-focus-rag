from git import Repo
from src.cyber_focus_rag.ingestion.data import repos

import wget
import os
import sys
import logging



"add 2 ways of updating and check updates"


def dirjoin(dir:str, raw:str) -> str:
    return os.path.join(raw, dir)


def fetch_repos(data: repos = repos.repo, raw:str = "data") -> None:
    
    try:
        if os.path.exists(raw):
            if not os.path.isdir(raw):
                sys.exit("data repository is not valid !")
        os.mkdir(raw)
    except BaseException:
         logging.critical(f"error accured when testing repo availability {raw}")
         sys.exit(1)

    for i in data:
        try:
            url = "".join(i.values())
            if url.endswith(".git"):
                Repo(url, dirjoin(raw , "".join(i)))
            else:
                wget.download(url, dirjoin(raw + "".join(i)))
        except BaseException :
            logging.warning(f"error accured when fething {i} the process well continue without it")
            


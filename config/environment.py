from pathlib import Path
from decouple import Config, RepositoryEnv, config

BASE_DIR = Path(__file__).resolve().parent.parent

ENV_FILE = BASE_DIR / '.env'

if ENV_FILE.exists():
    env = Config(RepositoryEnv(str(ENV_FILE)))
else:
    env = config


def env_list(name, default=''):
    value = env(name, default=default)

    return [
        item.strip()
        for item in value.split(',')
        if item.strip()
    ]
import os
import sys
import json


def get_config():
    # Only if you want to use variables that are in the config.json file.
    if not os.path.isfile("config.json"):
        sys.exit("'config.json' not found! Please add it and try again.")
    else:
        with open("config.json") as file:
            return json.load(file)

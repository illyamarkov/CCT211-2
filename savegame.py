import json as json
import os as os
from config import SAVE_FOLDER
from game import game_from_dict

# validates name of the save
def check_name(name):
    name = name.strip()
    if name == "":
        return None, "Save name cannot be empty."
    # is there a better way of doing this?
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
    for char in name:
        if char not in allowed:
            return None, "Use only letters, numbers, _ and -."
    return name, ""

# helper for folder organization
def make_folder():
    if not os.path.exists(SAVE_FOLDER):
        os.makedirs(SAVE_FOLDER)

# just writes contents of the game json into the save
def save_game(game, name):
    name, error = check_name(name)
    if name == None:
        return False, error

    make_folder()
    path = os.path.join(SAVE_FOLDER, name + ".json")
    file = open(path, "w", encoding="utf-8")
    json.dump(game.to_dict(), file, indent=2)
    file.close()
    return True, "Saved as " + name + "."

# reads contents from previous game dumps
def load_game(name):
    name, error = check_name(name)
    if name == None:
        return None

    path = os.path.join(SAVE_FOLDER, name + ".json")
    if not os.path.exists(path):
        return None
    # this could technically be more robust
    # could possibly try recovering portions of data in the event of corruption
    try:
        file = open(path, "r", encoding="utf-8")
        data = json.load(file)
        file.close()
        return game_from_dict(data)
    except Exception:
        return None

# reads all discovered saves in folder
def list_saves():
    make_folder()
    saves = []
    for filename in os.listdir(SAVE_FOLDER):
        if filename.endswith(".json"):
            name = filename[:-5]
            saves.append(name)
    saves.sort()
    return saves

# probes save
def save_exists(name):
    name, error = check_name(name)
    if name == None:
        return False
    path = os.path.join(SAVE_FOLDER, name + ".json")
    return os.path.exists(path)

# deletes save
# this was a bit buggy
# it might be unsafe
def delete_save(name):
    name, error = check_name(name)
    if name == None:
        return False

    path = os.path.join(SAVE_FOLDER, name + ".json")
    if os.path.exists(path):
        os.remove(path) # this is the "might be unsafe" part
        return True
    return False

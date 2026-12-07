import os as os

# this may not work outside of windows
# followed an implementation guide for winsound to add sounds

try:
    import winsound
except:
    winsound = None

from config import AUDIO_FOLDER

current_music = None


def play(name="talk"):
    if winsound == None:
        return

    path = os.path.join(AUDIO_FOLDER, name + ".wav")
    if not os.path.exists(path):
        return

    # NOSTOP keeps a click from cutting off the background music
    try:
        winsound.PlaySound(
            path,
            winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NOSTOP
        )
    except:
        pass


def play_music(name):
    global current_music
    if winsound == None:
        return
    if current_music == name:
        return

    path = os.path.join(AUDIO_FOLDER, "music_" + name + ".wav")
    if not os.path.exists(path):
        return

    try:
        winsound.PlaySound(
            path,
            winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP
        )
    except:
        pass
    current_music = name


def stop_music():
    global current_music
    if winsound != None:
        try:
            winsound.PlaySound(None, 0)
        except:
            pass
    current_music = None

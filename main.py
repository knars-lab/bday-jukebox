'''
Author: Wouter
Description: Script for...
Usage: python3 somescript.py # tells how to run the script
'''
from readchar import key
import readchar
from jukebox import Jukebox
from jukebox import get_folder_contents
from rich.live import Live
from rich.layout import Layout
from pathlib import Path
from sys import argv



# Constants
CONTROLS = {
    "q": "quit",
    key.UP: "up",
    key.DOWN: "down",
    key.LEFT: "to_queue",
    "5": "play",
    key.RIGHT: "to_collection",
    "-": "minus",
    "+": "add_to_queue",
    "0": "deselect",
    "\n": "select",
    "9": "to_collection",
    "3": "to_collection"
}


def get_action(key_press):
    """gets action form (keyboard)key input

    :param key_press: key pressed saved as string
    :return: action (str)
    """
    return CONTROLS.get(key_press)



def layout_outline():
    """creates layout of 3 panels, 2 stacked on the left and 1 on the rigth

    :return: layout object
    """
    layout = Layout()

    layout.split_row(
        Layout(name="left"),
        Layout(name="collection")
    )

    layout["left"].split_column(
        Layout(name="animation"),
        Layout(name="queue"),
        Layout(name="now_playing", size=4)
    )
    return layout





def main():
    # Initialize jukebox
    music_collection = Path(argv[1])
    jb = Jukebox(music_collection)

    # Create layout
    layout = layout_outline()

    # Draw the initial interface
    jb.panel_fill(layout)

    with Live(layout, refresh_per_second=30) as live:
        while True:
            # Wait for user character input
            pressed_key = readchar.readkey()
            # Converts keypress into corresponding action string
            action = get_action(pressed_key)
            if action == "quit":
                break
            # Navigate up or down
            elif action == "up":
                if jb.selected_panel == "collection":
                    jb.selected_index_collection = max(
                        0, jb.selected_index_collection - 1)
                else:
                    jb.selected_index_queue = max(
                        0, jb.selected_index_queue - 1)
            elif action == "down":
                if jb.selected_panel == "collection":
                    contents = get_folder_contents(jb.current_folder)
                    if contents:
                        jb.selected_index_collection = min(
                        len(contents) - 1,
                        jb.selected_index_collection + 1)
                else:
                    if jb.queue:
                        jb.selected_index_queue = min(
                            len(jb.queue) - 1,
                            jb.selected_index_queue + 1
                        )
            # Switch panel
            elif action == "to_queue":
                jb.selected_panel = "queue"
            elif action == "to_collection":
                jb.selected_panel = "collection"
            # Select
            elif action == "select":
                if jb.selected_panel == "collection":
                    contents = get_folder_contents(jb.current_folder)
                    selected = contents[jb.selected_index_collection]
                    if selected.is_dir():
                        jb.current_folder = selected
                        jb.selected_index_collection = 0
                elif jb.selected_panel == "queue":
                    if jb.queue:
                        jb.current_song_index = jb.selected_index_queue
                        jb.play_song()
            elif action == "minus" and jb.selected_panel == "collection" and jb.current_folder != music_collection:
                jb.current_folder = jb.current_folder.parent
                jb.selected_index_collection = 0
            # remove songs from the queue
            elif (
                    action == "minus"
                    and jb.selected_panel == "queue"
                    and jb.queue
                    #and jb.current_song_index != jb.selected_index_queue
            ):
                removed_index = jb.selected_index_queue
                jb.queue.pop(removed_index)
                # if removed_index < jb.current_song_index:
                #     jb.current_song_index -= 1
                if jb.queue:
                    jb.selected_index_queue = min(
                        jb.selected_index_queue,
                        len(jb.queue) - 1
                    )
                else:
                    jb.selected_index_queue = 0
            # Add a song from the collection panel to the queue
            elif action == "add_to_queue" and jb.selected_panel == "collection":
                contents = get_folder_contents(jb.current_folder)
                selected = contents[jb.selected_index_collection]
                if selected.is_file(): # prevents addition of folders to the queue
                    jb.queue.append(selected)
                    if len(jb.queue) == 1: # start playback if queue was empty
                        jb.current_song_index = 0
                        jb.play_song()
                        with open("debug.log", "a") as f:
                            f.write(
                                f"AUTO START FIRST SONG index={jb.current_song_index}\n"
                            )
            elif action == "play" and jb.selected_panel == "queue" : # maybe change to other key
                jb.current_song_index = jb.selected_index_queue
                jb.play_song()
                with open("debug.log", "a") as f:
                    f.write(
                        f"MANUAL PLAY index={jb.current_song_index}\n"
                    )

            jb.panel_fill(layout)

            live.update(layout)

if __name__ == "__main__":
    main()
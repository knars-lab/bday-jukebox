from rich.panel import Panel
import vlc
from rich.columns import Columns
from rich.console import Group
from rich.align import Align
import threading


BDAY_JUKEBOX = r"""
___  ___  ____ _   _     _ _  _ _  _ ____ ___  ____ _  _ 
|__] |  \ |__|  \_/      | |  | |_/  |___ |__] |  |  \/  
|__] |__/ |  |   |      _| |__| | \_ |___ |__] |__| _/\_ 
                                                                                                                              
"""

class Jukebox:
    def __init__(self, music_collection):
        self.queue = []
        self.current_song_index = 0
        self.selected_index_collection = 0
        self.selected_index_queue = 0
        self.selected_panel = "collection"
        self.player = vlc.MediaPlayer()
        self.event_manager = self.player.event_manager()
        self.event_manager.event_attach(
            vlc.EventType.MediaPlayerEndReached,
            self.song_finished
        )
        self.current_folder = music_collection
        self.text_color = "green"
        self.selected_text_color = "yellow"

    def panel_fill(self, layout):
        collection_panel_style = (
            self.selected_text_color
            if self.selected_panel == "collection"
            else self.text_color
        )

        queue_panel_style = (
            self.selected_text_color
            if self.selected_panel == "queue"
            else self.text_color
        )

        layout["now_playing"].update(
            self.make_now_playing_panel()
        )

        layout["animation"].update(
            self.make_animation_panel()
        )

        layout["queue"].update(
            self.make_queue_panel(queue_panel_style)
        )

        layout["collection"].update(
            self.make_collection_panel(collection_panel_style)
        )

    def make_collection_panel(self, collection_panel_style):
        contents = get_folder_contents(self.current_folder)

        lines = []

        for i, item in enumerate(contents):
            name = item.name

            if i == self.selected_index_collection:
                lines.append(
                    f"[{self.selected_text_color}] {name} [/]"
                )
            else:
                lines.append(
                    f"[{self.text_color}]{name}[/]"
                )

        return Panel(
            "\n".join(lines),
            title="Music collection",
            border_style=collection_panel_style,
            style=self.text_color
        )

    def make_now_playing_panel(self):
        if self.queue:
            song_name = self.queue[self.current_song_index].stem
        else:
            song_name = "Nothing playing"

        return Panel(
            song_name,
            title="Now Playing",
            style = self.text_color
        )

    def make_queue_panel(self, border_style):
        queue_display = []

        for i, item in enumerate(self.queue):
            if i == self.selected_index_queue:
                queue_display.append(
                    f"[{self.selected_text_color}]{item.name}[/]"
                )
            else:
                queue_display.append(
                    f"[{self.text_color}]{item.name}[/]"
                )

        return Panel(
            "\n".join(queue_display),
            title="Queue",
            border_style=border_style,
            style=self.text_color
        )

    def make_animation_panel(self):
        '''creates panel with acii art and controlls

        :return: panel
        '''
        controls = Columns([
            Align.center(
                "[yellow]↑[/]      UP\n"
                "[yellow]↓[/]      DOWN\n"
                "[yellow]←[/]      QUEUE\n"
                "[yellow]→[/]      COLLECTION"
            ),
            Align.center(
                "[yellow]ENTER[/]  OPEN\n"
                "[yellow]+[/]      ADD\n"
                "[yellow]5[/]      PLAY\n"
                "[yellow]-[/]      BACK/REMOVE\n"
                "[yellow]q[/]      QUIT"
            )
        ], expand=True)

        return Panel(
            Group(
                "[bright_yellow]" + BDAY_JUKEBOX + "[/]",
                "[green]Browse the music collection, add tracks to the queue and enjoy the party :) ",
                "",
                controls
            ),
            style=self.text_color
        )

    def play_song(self):
        if not self.queue:
            return

        with open("debug.log", "a") as f:
            f.write(
                f"loading {self.queue[self.current_song_index]}\n"
            )

        media = vlc.Media(str(self.queue[self.current_song_index]))
        self.player.set_media(media)
        self.player.play()

    def song_finished(self, _event):
        with open("debug.log", "a") as f:
            f.write("callback fired\n")

        threading.Thread(
            target=self._play_next_song,
            daemon=True
        ).start()

    def _play_next_song(self):
        if not self.queue:
            return

        self.current_song_index += 1

        if self.current_song_index >= len(self.queue):
            self.current_song_index = 0

        with open("debug.log", "a") as f:
            f.write(
                f"playing index={self.current_song_index}\n"
            )

        self.play_song()


def get_folder_contents(folder):
    """sorted list of all files and subfolders inside a folder

    :param folder:
    :return:List of pathlib.pad objects with all files and subfolders
    """
    return sorted(folder.iterdir())



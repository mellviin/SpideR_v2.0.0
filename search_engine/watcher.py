import json
import time
# import subprocess
import os

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from incremental_indexer import (
    update_file,
    remove_file
)

IGNORED_FILES = {
    "index.json",
    "filename_index.json"
}

class SpiderWatcher(FileSystemEventHandler):
    def __init__(self):

        super().__init__()

        self.last_update = {}

    def trigger_reindex(
        self,
        file_path
    ):

        try:

            update_file(
                file_path
            )

        except Exception as e:

            print(
                "Indexing error:",
                e
            )
    def on_created(self, event):

        if event.is_directory:
            return

        filename = os.path.basename(
            event.src_path
        )

        if filename in IGNORED_FILES:
            return

        print(
            "Created:",
            event.src_path
        )

        self.trigger_reindex(
            event.src_path
        )

    def on_modified(
        self,
        event
    ):

        if event.is_directory:
            return

        filename = os.path.basename(
            event.src_path
        )

        if filename in IGNORED_FILES:
            return

        current_time = time.time()

        last = self.last_update.get(
            event.src_path,
            0
        )

        if current_time - last < 3:
            return

        self.last_update[
            event.src_path
        ] = current_time

        print(
            "Modified:",
            event.src_path
        )

        self.trigger_reindex(
            event.src_path
        )

    def on_deleted(self, event):

        if event.is_directory:
            return

        filename = os.path.basename(
            event.src_path
        )

        if filename in IGNORED_FILES:
            return

        print(
            "Deleted:",
            event.src_path
        )

        remove_file(
            event.src_path
        )

        print(
            "Removed:",
            event.src_path
        )
        
    



with open("folders.json", "r") as f:

    folders = json.load(f)["folders"]

observer = Observer()

handler = SpiderWatcher()

for folder in folders:

    observer.schedule(
        handler,
        folder,
        recursive=True
    )

    print("Watching:", folder)

observer.start()

print("SpideR Watcher Running...")

try:

    while True:

        time.sleep(1)

except KeyboardInterrupt:

    observer.stop()

observer.join()
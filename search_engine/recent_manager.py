import json
import os

RECENT_FILE = "recent.json"

def load_recent():

    if not os.path.exists(
        RECENT_FILE
    ):

        return {
            "recent_searches": [],
            "recent_files": []
        }

    with open(
        RECENT_FILE,
        "r"
    ) as f:

        return json.load(f)
    
def save_recent(data):

    with open(
        RECENT_FILE,
        "w"
    ) as f:

        json.dump(
            data,
            f,
            indent=4
        )

def add_search(query):

    data = load_recent()

    if query in data[
        "recent_searches"
    ]:

        data[
            "recent_searches"
        ].remove(query)

    data[
        "recent_searches"
    ].insert(
        0,
        query
    )

    data[
        "recent_searches"
    ] = data[
        "recent_searches"
    ][:10]

    save_recent(data)

def add_file(
    file_name,
    file_path
):

    data = load_recent()

    file_info = {
        "file": file_name,
        "path": file_path
    }

    data[
        "recent_files"
    ] = [

        item

        for item in data[
            "recent_files"
        ]

        if item["path"]
        != file_path
    ]

    data[
        "recent_files"
    ].insert(
        0,
        file_info
    )

    data[
        "recent_files"
    ] = data[
        "recent_files"
    ][:10]

    save_recent(data)
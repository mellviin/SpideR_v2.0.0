import json
import re
import os
# import exceptions

from indexer import (
    extract_text,
    STOP_WORDS
)

INDEX_FILE = "index.json"
FILENAME_FILE = "filename_index.json"

def load_indexes():

    with open(
        INDEX_FILE,
        "r"
    ) as f:

        index = json.load(f)

    with open(
        FILENAME_FILE,
        "r"
    ) as f:

        filename_index = json.load(f)

    return (
        index,
        filename_index
    )
def save_indexes(
    index,
    filename_index
):

    with open(
        INDEX_FILE,
        "w"
    ) as f:

        json.dump(
            index,
            f,
            indent=4
        )

    with open(
        FILENAME_FILE,
        "w"
    ) as f:

        json.dump(
            filename_index,
            f,
            indent=4
        )

def remove_file(
    file_path
):

    (
        index,
        filename_index
    ) = load_indexes()

    for word in list(index.keys()):

        index[word] = [

            item

            for item in index[word]

            if item["path"] != file_path
        ]

        if not index[word]:

            del index[word]

    for word in list(
        filename_index.keys()
    ):

        filename_index[word] = [

            item

            for item in filename_index[word]

            if item["path"] != file_path
        ]

        if not filename_index[word]:

            del filename_index[word]

    save_indexes(
        index,
        filename_index
    )

    return (
        index,
        filename_index
    )

def update_file(
    file_path
):

    if not os.path.exists(
        file_path
    ):
        return

    (
        index,
        filename_index
    ) = remove_file(
        file_path
    )

    filename = os.path.basename(
        file_path
    )

    filename_words = re.findall(
        r"\w+",
        filename.lower()
    )

    for word in filename_words:

        if word not in filename_index:

            filename_index[word] = []

        document_info = {
            "file": filename,
            "path": file_path
        }

        if document_info not in filename_index[word]:

            filename_index[word].append(
                document_info
            )

    content = extract_text(
        file_path
    )

    if content:

        words = re.findall(
            r"\w+",
            content
        )

        for word in words:

            if word in STOP_WORDS:
                continue

            if word not in index:

                index[word] = []

            document_info = {
                "file": filename,
                "path": file_path,
                "size": os.path.getsize(file_path),
                "preview": content[:1000]
            }

            if document_info not in index[word]:

                index[word].append(
                    document_info
                )

    save_indexes(
        index,
        filename_index
    )

    print(
        f"Updated: {filename}"
    )

import os
import json
import re
from pypdf import PdfReader
from docx import Document

def extract_text(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    try:

        # PDF
        if extension == ".pdf":

            reader = PdfReader(file_path)

            text = ""

            for page in reader.pages:
                text += page.extract_text() or ""

            return text.lower()

        # DOCX
        elif extension == ".docx":

            doc = Document(file_path)

            text = "\n".join(
                paragraph.text
                for paragraph in doc.paragraphs
            )

            return text.lower()

        # Plain text/code/html/css/js/md/java/py
        elif extension in (
            ".txt",
            ".md"
        ):

            with open(
                file_path,
                "r",
                encoding="utf-8",
                errors="ignore"
            ) as file:

                return file.read().lower()

        else:
            return ""

    except Exception as e:

        print(f"Error reading {file_path}: {e}")

        return ""

with open(
    "folders.json",
    "r"
) as f:

    folders = json.load(
        f
    )["folders"]

STOP_WORDS = {
    "i", "me", "my", "myself",
    "we", "our", "ours", "ourselves",
    "you", "your", "yours", "yourself", "yourselves",
    "he", "him", "his", "himself",
    "she", "her", "hers", "herself",
    "it", "its", "itself",
    "they", "them", "their", "theirs", "themselves",
    "what", "which", "who", "whom",
    "this", "that", "these", "those",
    "am", "is", "are", "was", "were",
    "be", "been", "being",
    "have", "has", "had", "having",
    "do", "does", "did", "doing",
    "a", "an", "the",
    "and", "but", "if", "or", "because", "as",
    "until", "while",
    "of", "at", "by", "for", "with",
    "about", "against", "between", "into",
    "through", "during", "before", "after",
    "above", "below",
    "to", "from", "up", "down",
    "in", "out", "on", "off", "over", "under",
    "again", "further", "then", "once",
    "here", "there", "when", "where", "why", "how",
    "all", "any", "both", "each", "few",
    "more", "most", "other", "some", "such",
    "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very",
    "s", "t", "can", "will", "just",
    "don", "should", "now"
}

EXCLUDED_FOLDERS = {
    "node_modules",
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".idea",
    ".vscode"
}

EXCLUDED_EXTENSIONS = {
    ".json",
    ".lock",
    ".log",
    ".tmp",
    ".cache",
    ".db",
    ".sqlite",
    ".exe",
    ".dll",
    ".sys",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".mp4",
    ".mkv",
    ".zip",
    ".rar",
    ".7z",
    ".mp3",
    ".wav",
    ".aac",
    ".ogg",
    ".m4a",
    ".wma",
    ".flac"
}

CODE_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".java",
    ".cpp",
    ".c",
    ".cs",
    ".php",
    ".go",
    ".rs",
    ".swift",
    ".kt",
    ".html",
    ".css",
    ".flac"
}

def index_file(file_path):

    filename = os.path.basename(
        file_path
    )

    

    extension = os.path.splitext(
        filename
    )[1].lower()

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

    if extension in EXCLUDED_EXTENSIONS:
        return

    if extension in CODE_EXTENSIONS:
        return

    print("Processing:", filename)

    try:

        if os.path.getsize(file_path) > 50 * 1024 * 1024:

            print(
                f"Skipped large file: {filename}"
            )

            return

    except:

        return

    content = extract_text(
        file_path
    )

    if not content.strip():
        return

    words = re.findall(
        r"\w+",
        content
    )

    print(
        f"Indexed {len(words)} words from {filename}"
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

def save_indexes():

    with open(
        "index.json",
        "w"
    ) as file:

        json.dump(
            index,
            file,
            indent=4
        )

    with open(
        "filename_index.json",
        "w"
    ) as file:

        json.dump(
            filename_index,
            file,
            indent=4
        )
def build_full_index():

    global index
    global filename_index

    index = {}
    filename_index = {}

    for folder in folders:

        for root, dirs, files in os.walk(folder):

            dirs[:] = [
                d
                for d in dirs
                if d not in EXCLUDED_FOLDERS
            ]

            for filename in files:

                file_path = os.path.join(
                    root,
                    filename
                )

                index_file(file_path)

    save_indexes()

index ={}
filename_index = {}

if __name__ == "__main__":

    build_full_index()

    print(
        "Index created successfully"
    )
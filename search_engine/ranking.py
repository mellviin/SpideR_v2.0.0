def calculate_score(
    query,
    document
):

    score = 0

    filename = document.get(
        "file",
        ""
    ).lower()

    snippet = document.get(
        "snippet",
        ""
    ).lower()

    query = query.lower()

    if query in filename:
        score += 50

    if query in snippet:
        score += 20

    if snippet.startswith(
        query
    ):
        score += 15

    score += min(
        snippet.count(query),
        10
    )

    return score
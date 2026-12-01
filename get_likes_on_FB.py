from __future__ import print_function

import json
import sys
import urllib.request


def fetch_posts(url: str):
    """Default network fetcher using urllib.request.urlopen."""
    return urllib.request.urlopen(url)


def get_likes_on_fb(
    user_id: str,
    access_token: str = "TOKENVALUE",
    limit: int = 100,
    fetcher=None,
) -> list[dict]:
    """Fetch and summarize Facebook post likes and shares for `user_id`.

    Dependencies:
    - `fetcher`: callable(url) -> file-like JSON response (defaults to `fetch_posts`).
    """
    if fetcher is None:
        fetcher = fetch_posts
    url = (
        "https://graph.facebook.com/"
        + user_id
        + "/posts?access_token="
        + access_token
        + "&limit="
        + str(limit)
    )
    with fetcher(url) as resp:
        data = json.load(resp)

    results = []
    for idx, item in enumerate(data.get("data", []), start=1):
        created = item["created_time"]
        num_share = item["shares"]["count"] if "shares" in item else 0
        num_like = item["likes"]["count"] if "likes" in item else 0
        results.append(
            {
                "id": idx,
                "time": created[11:19],
                "date": created[5:10],
                "year": created[0:4],
                "shares": num_share,
                "likes": num_like,
            }
        )
    return results


if __name__ == "__main__":
    userId = sys.argv[1]  # USERID
    rows = get_likes_on_fb(userId)
    print("0")
    for row in rows:
        print(
            f"{row['id']}\t{row['time']}\t{row['date']}\t{row['year']}\t{row['shares']}\t{row['likes']}"
        )

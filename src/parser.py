import json
import os
import unicodedata


def _normalize_username(raw):
    """
    Instagram usernames are case-insensitive on the platform, but the raw
    export occasionally differs in casing/whitespace/unicode form between
    the followers and following files. Without normalizing, the SAME real
    account can end up as two different strings, which silently breaks the
    set difference (an account that actually follows you back can wrongly
    show up as "not following back"). Normalizing fixes that.
    """
    return unicodedata.normalize("NFC", raw).strip().lower()


def extract_usernames(data):

    usernames = set()

    if isinstance(data, list):
        for entry in data:
            if not isinstance(entry, dict):
                continue
            if "string_list_data" in entry:
                for item in entry.get("string_list_data", []):
                    username = _normalize_username(item.get("value", ""))
                    if username:
                        usernames.add(username)
            elif "value" in entry:
                username = _normalize_username(entry.get("value", ""))
                if username:
                    usernames.add(username)

    elif isinstance(data, dict):
        for key, value in data.items():
            if not isinstance(value, list):
                continue
            for entry in value:
                if not isinstance(entry, dict):
                    continue
                if "title" in entry:
                    username = _normalize_username(entry.get("title", ""))
                    if username:
                        usernames.add(username)
                elif "string_list_data" in entry:
                    for item in entry.get("string_list_data", []):
                        username = _normalize_username(item.get("value", ""))
                        if username:
                            usernames.add(username)
                elif "value" in entry:
                    username = _normalize_username(entry.get("value", ""))
                    if username:
                        usernames.add(username)

    return usernames


def load_json_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        print(f"ERROR: Invalid JSON -> {filepath}")
        return None
    except FileNotFoundError:
        print(f"ERROR: File not found -> {filepath}")
        return None


def load_followers(filepath):
    data = load_json_file(filepath)
    if data is None:
        return set()
    return extract_usernames(data)


def load_following(filepath):
    data = load_json_file(filepath)
    if data is None:
        return set()
    return extract_usernames(data)
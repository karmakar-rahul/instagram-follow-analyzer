def calculate_results(followers, following, status_map=None):
    """
    status_map: optional dict {username: status} from status_checker.
                If not provided, every entry gets status "unchecked".
    """
    status_map = status_map or {}

    mutuals = followers & following
    not_following_back = following - followers
    you_dont_follow_back = followers - following

    def attach(usernames):
        return [
            {"username": u, "status": status_map.get(u, "unchecked")}
            for u in sorted(usernames)
        ]

    following_statuses = [status_map.get(u, "unchecked") for u in following]

    stats = {
        "followers_count": len(followers),
        "following_count": len(following),
        "mutuals_count": len(mutuals),
        "not_following_back_count": len(not_following_back),
        "you_dont_follow_back_count": len(you_dont_follow_back),
        "follow_back_ratio": round(
            (len(mutuals) / len(following)) * 100, 2
        ) if following else 0,
        "active_count": following_statuses.count("active"),
        "dead_count": following_statuses.count("dead"),
        "unknown_or_unchecked_count": (
            following_statuses.count("unknown") + following_statuses.count("unchecked")
        ),
    }

    return {
        "mutuals": attach(mutuals),
        "not_following_back": attach(not_following_back),
        "you_dont_follow_back": attach(you_dont_follow_back),
        "stats": stats,
    }
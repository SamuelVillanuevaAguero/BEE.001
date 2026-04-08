def is_match_found_in_logs(logs: dict, keyword: str) -> bool:
    """
    ******************************************************************************
    is_match_found_in_logs searches for a keyword in the "Message" field of log entries.

    Args:
        logs (dict): A dictionary containing log entries. Expected structure:
            {
                "value": [
                    {"Message": "Log message text", ...},
                    ...
                ]
            }
        keyword (str): The text string to search for within the "Message" field.

    Returns:
        bool: True if a match is found in any log entry, False otherwise.
    ******************************************************************************
    """

    if not logs or "value" not in logs:
        print("No logs data available to search.")
        return False

    for log_entry in logs["value"]:
        message = log_entry.get("Message", "")
        if keyword in message:
            print(f"Match found in log entry: {message}")
            return True

    print("No match found in the logs.")
    return False
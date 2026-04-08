from dotenv import load_dotenv
import os
import slack

def send_slack_message(channel_name: str, message: str) -> None:
    """
    ******************************************************************************
    send_slack_message sends a text message to a specified Slack channel using
    the Slack Web API.

    The function loads environment variables to retrieve the Slack Bot Token,
    initializes a Slack WebClient, and posts the given message to the target channel.

    Environment Variables required:
        SLACK_BOT_TOKEN: The OAuth token for the Slack bot, stored in .env file.

    Args:
        channel_name (str): The Slack name channel where the message will be sent.
        message (str): The text message to send.

    Returns:
        None:

    Raises:
        slack.errors.SlackApiError: If the Slack API call fails (e.g., invalid token,
        channel not found, insufficient permissions).
        Exception: For other unexpected errors.

    Example:
        >>> send_slack_message("general", "Deployment completed successfully ✅")
        # Posts the message to the #general channel in Slack.
    ******************************************************************************
    """

    load_dotenv()
    client = slack.WebClient(token=os.getenv("SLACK_BOT_TOKEN"))
    client.chat_postMessage(channel=channel_name, text=message)
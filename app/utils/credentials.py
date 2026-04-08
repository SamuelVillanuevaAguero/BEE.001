from dotenv import load_dotenv
import os
import json

def get_uipath_credentials(credentials_name: str, bot_name: str) -> dict:
    """
    Retrieve and combine UiPath credentials from environment variables.

    This function loads environment variables, extracts a JSON-formatted 
    credentials object, and returns a dictionary containing both the 
    top-level credentials and the specific credentials associated with 
    a given bot.

    Args:
        credentials_name (str): The name of the environment variable 
            that stores the UiPath credentials in JSON format.
        bot_name (str): The key within the credentials JSON that 
            corresponds to the specific bot whose credentials should 
            be included.

    Returns:
        dict: A dictionary containing the merged credentials. 

    Raises:
        ValueError: If the specified environment variable is not found 
        or does not contain valid JSON credentials.

    Example:
        Suppose the environment variable `UIPATH_CREDS` contains:
        {
            "tenant": "myTenant",
            "clientId": "abc123",
            "secret": "xyz789",
            "BotA": {
                "robotKey": "robotKey123",
                "machineName": "MachineA"
            }
        }

        Calling:
            get_uipath_credentials("UIPATH_CREDS", "BotA")

        Returns:
            {
                "tenant": "myTenant",
                "clientId": "abc123",
                "secret": "xyz789",
                "robotKey": "robotKey123",
                "machineName": "MachineA"
            }
    """

    load_dotenv()
    uipath_credentials = os.getenv(credentials_name)
    uipath_credentials = json.loads(uipath_credentials) if uipath_credentials else None
    if uipath_credentials is None:
        raise ValueError(f"Credentials '{credentials_name}' not found in environment variables")

    # Extract top-level credentials
    base_credentials = {
        k: v for k, v in uipath_credentials.items() if not isinstance(v, dict)
    }

    # Extract specific data from the bot
    bot_data = uipath_credentials.get(bot_name, {})
    # Return a plain combined dictionary
    return {**base_credentials, **bot_data}
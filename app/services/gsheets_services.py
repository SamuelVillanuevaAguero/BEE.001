import json
import os
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
import gspread

def get_config_bots():
    """
    ******************************************************************************
    get_config_bots retrieves configuration data for UiPath bots from a Google Sheet.

    The function uses a Google Service Account (credentials provided via environment
    variables) to authenticate with the Google Sheets API. It then opens the specified
    spreadsheet and worksheet, returning all rows as a list of dictionaries.

    Environment Variables required:
        GOOGLE_SERVICE_ACCOUNT_JSON: JSON string with service account credentials.
        GOOGLE_SHEETS_CONFIG_BEE_ID: Spreadsheet ID containing bot configurations.
        GOOGLE_SHEETS_UIPATH_CONFIG_SPREADSHEET: Worksheet name inside the spreadsheet.

    Returns:
        list[dict]: A list of dictionaries, each representing a row in the worksheet.
                    Keys correspond to column headers.

    Raises:
        Exception: If authentication fails or the sheet cannot be accessed.

    Example:
        >>> bots = get_config_bots()
        >>> print(bots[0]["Bot Uipath"])
        "MyWorkflowName"
    ******************************************************************************
    """

    load_dotenv()
    SCOPES = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    KEY = json.loads(os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON"))
    SPREADSHEET_ID = os.getenv("GOOGLE_SHEETS_CONFIG_BEE_ID")
    SPREAD_NAME = os.getenv("GOOGLE_SHEETS_UIPATH_CONFIG_SPREADSHEET")

    creds = Credentials.from_service_account_info(
        KEY,
        scopes=SCOPES
    )

    gc = gspread.authorize(creds)
    sheet = gc.open_by_key(SPREADSHEET_ID)
    worksheet = sheet.worksheet(SPREAD_NAME)
    rows = worksheet.get_all_records()
    return rows

def get_config_bot(workflow_name: str) -> bool:
    config_bots_list = get_config_bots()
    config_bot = next((row for row in config_bots_list if row.get("Nombre robot") == workflow_name), None)
    
    return config_bot
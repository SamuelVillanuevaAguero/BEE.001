from sys import exception
from app.services.gsheets_services import get_config_bot


def get_data_bot(payload: dict) -> dict:
    """
    ******************************************************************************
    get_data_bot extracts relevant information about a bot execution
    from the event payload and enriches it with configuration data.

    Args:
        payload (dict): The event payload dictionary containing UiPath job details.
                        Expected structure:
                        {
                            "event": {
                                "Job": {
                                    "Release": {"ProcessKey": str},
                                    "Info": str,
                                    "StartTime": str,
                                    "EndTime": str,
                                    "Key": str
                                },
                                "Type": str
                            }
                        }

    Returns:
        dict: A dictionary with enriched bot execution data

        None: If the bot is not found in configuration.

    Raises:
        Exception: If the payload is empty.
    ******************************************************************************
    """

    if not payload:
        raise exception("Payload is empty")

    job_data = payload.get("Job", {})
    if payload.get("Jobs") and isinstance(payload.get("Jobs"), list):
        job_data = payload.get("Jobs")[0]

    bot_name_uipath = job_data.get("Release", {}).get("ProcessKey")
    exception_uipath_error = payload.get("Job", {}).get("Info")
    execution_status = payload.get("Type", "")

    config_bot = get_config_bot(bot_name_uipath)

    if not config_bot:
        print(f"Bot '{bot_name_uipath}' not found in configuration.")
        return None

    return {
        "bot_name_uipath": bot_name_uipath,
        "exception_uipath_error": exception_uipath_error,
        "flag_send_start_message": config_bot.get("Status inicio").upper() == "TRUE",
        "flag_send_end_message": config_bot.get("Status final").upper() == "TRUE",
        "bot_id": config_bot.get("Bot ID"),
        "bot_name": config_bot.get("Nombre bot"),
        "channel_slack": config_bot.get("Canal slack"),
        "transactional_entity": config_bot.get("Unidad transaccional").lower() or "transacciones",
        "credential_name": config_bot.get("Credenciales"),
        "framework": config_bot.get("Framework"),
        "execution_status": execution_status,
        "date_start": payload.get("Job", {}).get("StartTime"),
        "date_end": payload.get("Job", {}).get("EndTime"),
        "job_key": payload.get("Job", {}).get("Key"),
    }

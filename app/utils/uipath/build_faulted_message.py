import os

from dotenv import load_dotenv

from app.api.strategies.uipath_platform import UiPathPlatform
from app.utils.credentials import get_uipath_credentials
from app.utils.uipath.find_in_logs import is_match_found_in_logs

async def get_faulted_message(bot_id: str, job_key: str, bot_data) -> str|None:
    full_mesage = (
        f"Hola equipo!\nEl bot "
        f"{f'*`{bot_id}`* ⮕ ' if bot_id else ''}"
        f" *{bot_data.get('bot_name')}*")
    faulted_info = f"ha fallado en una ejecución :x:\n```{bot_data.get('exception_uipath_error')}```"
    if(bot_id == "AIN.003"):
        #Case for AIN.003 because the bot fails when there is no information to process, but the status to be shared is that it finished successfully.
        uipath_credentials = get_uipath_credentials(bot_data.get("credential_name"), bot_data.get("bot_name_uipath"))
        uipath_platform = UiPathPlatform(uipath_credentials)
        job_logs = await uipath_platform.fetch_job_logs(
            job_key,
            level=4
        )

        load_dotenv()
        skip_exception = os.getenv("AIN_SKIP_EXCEPTION")
        is_match_in_logs = is_match_found_in_logs(job_logs, skip_exception)
        print(f"Is match found in logs: {is_match_in_logs}")

        if is_match_in_logs:
            faulted_info = "finalizo correctamente :white_check_mark:\n   ➤ No se encontro información que procesar"
    full_mesage += f" {faulted_info}"
    return full_mesage
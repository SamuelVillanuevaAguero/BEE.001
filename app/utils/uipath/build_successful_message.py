from typing import Counter
from app.api.context.platform_client import PlatformClient
from app.api.strategies.uipath_platform import UiPathPlatform
from app.utils.credentials import get_uipath_credentials
from app.utils.parse_date import parse_string_to_date

async def get_message_uipath_transactional(bot_data: dict) -> str:
    bot_id = bot_data.get("bot_id")
    framework = bot_data.get("framework")
    uipath_credentials = get_uipath_credentials(bot_data.get("credential_name"), bot_data.get("bot_name_uipath"))
    full_message = (
        f"Hola equipo! \nLa ejecución del bot "
        f"{f'*`{bot_id}`* ⮕ ' if bot_id else ''}"
        f"*{bot_data.get('bot_name')}* ha finalizado "
    )

    if framework == "uipath-queues":
        start_execution_date = parse_string_to_date(bot_data.get("date_start"))
        end_execution_date = parse_string_to_date(bot_data.get("date_end"))
        transactional_entity = bot_data.get("transactional_entity")

        uipath_platform = UiPathPlatform(uipath_credentials)
        uipath_client = PlatformClient(uipath_platform)
        queue_items = await uipath_client.get_transactions_by_execution(
            start_execution_date = start_execution_date,
            end_execution_date = end_execution_date,
            status_filter = ["New", "InProgress","Successful", "Failed"]
        )

        if not queue_items:
            return f"{full_message}\n  ➤ No se encontraron {transactional_entity} para procesar durante el período de ejecución."

        queue_statuses = [item.get("Status") for item in queue_items]
        status_counts = Counter(queue_statuses)

        full_message += f" Se procesaron {len(queue_items)} {transactional_entity}"
        is_failed_execution = False
        are_there_another_statuses = False
        transactional_message = ""
        for status, count in status_counts.items():
            transactional_message += f"  ➤ {count} {transactional_entity} con estado `{status}`\n"
            if status == "Failed":
                is_failed_execution = True
            if status not in ["Successful", "New", "Failed"]:
                are_there_another_statuses = True

        if is_failed_execution:
            full_message += f" con algunos errores :warning-icon::\n"
        elif are_there_another_statuses:
            full_message += ":\n"
        else:
            full_message += " correctamente :white_check_mark::\n"

        full_message += transactional_message

    elif framework == "uipath-dispatcher":
        uipath_platform = UiPathPlatform(uipath_credentials)
        count_new_transactions = await uipath_platform.get_count_trasactions(
            status_filter=["New"]
        )
        if bot_id == "AIN.002" and count_new_transactions == 0:
            raise IndexError("There are not new transactions - no send message")
        full_message += f"\n  ➤ {count_new_transactions} transacciones fueron agregadas para procesar."

    elif framework == "uipath-no-transactional":
        uipath_platform = UiPathPlatform(uipath_credentials)
        logs_response = await uipath_platform.fetch_job_logs(
        bot_data.get("job_key"),
            level=4
        )
        job_logs = logs_response.get("value")

        if job_logs and len(job_logs):
            full_message += f"con logs de error :warning-icon::\n```{job_logs[0]}```"
        else:
            full_message += "correctamente :white_check_mark: no se encontraron logs con errores!"

    print(full_message)
    return full_message
import os
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Request
from app.services.slack_services import send_slack_message
from app.utils.uipath.build_faulted_message import get_faulted_message
from app.utils.uipath.build_successful_message import get_message_uipath_transactional
from app.utils.config import get_data_bot

router = APIRouter(prefix="/uipath-webhook", tags=["uipath-webhook"])

@router.post("/start-execution")
async def start_execution(request: Request):
    try:
        payload = await request.json()
        bot_data = get_data_bot(payload)

        if not bot_data:
            raise HTTPException(status_code=404, detail="Bot not found")

        flag_send_start_message = bot_data.get("flag_send_start_message")
        bot_name = bot_data.get("bot_name")
        bot_id = bot_data.get("bot_id")
        channel_slack = bot_data.get("channel_slack")
        print(f"Bot {bot_data.get('bot_name_uipath')} - start exection")

        if not flag_send_start_message:
            raise HTTPException(
                status_code=409, detail=(f"Bot {bot_name} inactive for start message")
            )

        message_slack = (
            f"Hola equipo!\nEl bot "
            f"{f'*`{bot_id}`* ⮕ ' if bot_id else ''}"
            f"*{bot_name}* ha iniciado una ejecución :in_progress:"
        )
        print(message_slack)
        send_slack_message(channel_slack, message_slack)
        return {"status": "true", "received": "message sent successfully!"}
    except HTTPException as http_error:
        print(f"exception HTTP raised: {http_error}")
        raise http_error
    except Exception as e:
        print(f"Error processing /start-execution request: {e}")
        load_dotenv()
        CHANEL_SUPPORT = os.getenv("SLACK_CHANNEL_SUPPORT")
        send_slack_message(
            CHANEL_SUPPORT,
            f":radioactive_sign: *Error* al procesar el request para /start-execution:\n{e}`.",
        )

        payload = await request.json()
        print(f"Payload received: {payload}")

        raise HTTPException(status_code=500, detail="Internal Server Error")

@router.post("/complete-execution")
async def complete_execution(request: Request):
    try:
        payload = await request.json()
        bot_data = get_data_bot(payload)

        if not bot_data:
            raise HTTPException(status_code=404, detail="Bot not found")

        flag_send_end_message = bot_data.get("flag_send_end_message")
        bot_name = bot_data.get("bot_name")
        bot_id = bot_data.get("bot_id")
        channel_slack = bot_data.get("channel_slack")
        execution_status = bot_data.get("execution_status")
        print(f"Bot {bot_data.get('bot_name_uipath')} - complete exection")

        if not flag_send_end_message:
            raise HTTPException(
                status_code=409, detail=(f"Bot {bot_name} inactive for end message")
            )

        if execution_status == "job.faulted":
            faulted_message = await get_faulted_message(
                bot_id, bot_data.get("job_key"), bot_data
            )
            send_slack_message(channel_slack, faulted_message)
            return {
                "status": "true",
                "received": "message for failed execution sent successfully",
            }

        if execution_status == "job.completed":
            print(f"Building execution completed message for bot: {bot_id} - {bot_name} - {channel_slack}")
            successful_message = await get_message_uipath_transactional(bot_data)
            send_slack_message(channel_slack, successful_message)
            return {"status": "true", "received": "message sent successfully"}
        raise HTTPException(
            status_code=404,
            detail=(f"Execution status '{execution_status}' not handled"),
        )
    except HTTPException as http_error:
        print(f"exception HTTP raised: {http_error}")
        raise http_error
    except IndexError as e:
        print(f"IndexError /complete-execution request: {str(e)}")
        if "There are not new transactions" in str(e):
            raise HTTPException(status_code=422,detail=str(e))
        raise HTTPException(status_code=500, detail="Internal Server Error")
    except Exception as e:
        print(f"Error processing /complete-execution request: {e}")
        load_dotenv()
        CHANEL_SUPPORT = os.getenv("SLACK_CHANNEL_SUPPORT")
        send_slack_message(
            CHANEL_SUPPORT,
            f":radioactive_sign: *Error* al procesar el request para /complete-execution:\n{e}`.",
        )

        payload = await request.json()
        print(f"Payload received: {payload}")

        raise HTTPException(status_code=500, detail="Internal Server Error")

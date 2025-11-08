import asyncio
import os
import traceback
import uuid
from datetime import datetime, timedelta, timezone
from typing import Dict, Tuple

import discord
import dotenv
import httpx
from discord import app_commands
from discord.ext import tasks
from fastapi import APIRouter, Body, Depends, Header, HTTPException

dotenv.load_dotenv()

router = APIRouter()
clients: Dict[str, Tuple[discord.Client, asyncio.Task, int, str, str, str]] = {}
tz = timezone(timedelta(hours=9), "Asia/Tokyo")


async def verificationTS(tsToken: str = Body(embed=True)) -> bool:
    async with httpx.AsyncClient() as http:
        httpResponse = await http.post(
            "https://challenges.cloudflare.com/turnstile/v0/siteverify",
            json={
                "secret": os.getenv("turnstileSecret"),
                "response": tsToken,
                "idempotency_key": str(uuid.uuid4()),
            },
        )
        httpResponse.raise_for_status()
        jsonData = httpResponse.json()

    if not jsonData["success"]:
        raise HTTPException(
            400, detail=jsonData.get("error-codes", "Verification failed")
        )

    return True


@router.post("/api/start")
async def startBot(
    authorization: str = Header(),
    content: str = Body(),
    commandName: str = Body("crush"),
    commandDescription: str = Body("Crush!"),
    tsSuccess: bool = Depends(verificationTS),
):
    if authorization in clients:
        raise HTTPException(400)

    client = discord.Client(intents=discord.Intents.default())
    tree = app_commands.CommandTree(client)

    expiresAt = int(datetime.now(tz).timestamp()) + 10 * 60

    @client.event
    async def setup_hook():
        mustSync = True
        for command in await tree.fetch_commands():
            if command.name == commandName:
                mustSync = False

        if mustSync:
            await tree.sync()

        task2 = None

        @tasks.loop(seconds=1)
        async def timer():
            if int(datetime.now(tz).timestamp()) >= expiresAt:
                await client.application.owner.send(
                    embed=discord.Embed(
                        title="❌spammer有効期限切れ",
                        description="spammerの有効期限が切れました。再び使用するには、もう一度サイトから起動してください。",
                        color=discord.Color.red(),
                    )
                )

                await client.close()
                del clients[authorization]
                task.cancel()
                task2.cancel()

        task2 = timer.start()

        await client.application.owner.send(
            embed=discord.Embed(
                title="✅spammer起動完了",
                description="spammerの起動が完了しました。",
                color=discord.Color.green(),
            ).add_field(
                name="有効期限切れ時刻",
                value=f"`{datetime.fromtimestamp(expiresAt, tz).strftime('%H:%M:%S')}`",
            )
        )

    @app_commands.command(
        name=commandName,
        description=commandDescription,
    )
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.allowed_installs(guilds=False, users=True)
    async def spam(interaction: discord.Interaction):
        await interaction.response.send_message("OK", ephemeral=True)
        for _ in range(5):
            await interaction.followup.send(content, ephemeral=False)

    tree.add_command(spam)

    task = asyncio.create_task(client.start(authorization))

    def onTaskDone(task: asyncio.Task):
        try:
            task.result()
        except Exception:
            traceback.print_exc()
            if authorization in clients:
                del clients[authorization]

    task.add_done_callback(onTaskDone)

    clients[authorization] = (
        client,
        task,
        expiresAt,
        content,
        commandName,
        commandDescription,
    )

    return {
        "detail": "SUCCESS_START_BOT",
        "expiresAt": expiresAt,
        "commandName": commandName,
    }


@router.post("/api/check")
async def checkBot(
    authorization: str = Header(),
    tsSuccess: bool = Depends(verificationTS),
):
    _, _, expiresAt, content, commandName, commandDescription = clients[authorization]
    return {
        "detail": "SUCCESS_CHECK_BOT",
        "expiresAt": expiresAt,
        "limit": datetime.fromtimestamp(
            expiresAt - datetime.now(tz).timestamp(), tz
        ).strftime("%M:%S"),
        "content": content,
        "commandName": commandName,
        "commandDescription": commandDescription,
    }


@router.post("/api/stop")
async def stopBot(
    authorization: str = Header(),
    tsSuccess: bool = Depends(verificationTS),
):
    client, task, _, _, _, _ = clients[authorization]

    await client.close()
    task.cancel()

    del clients[authorization]

    return {
        "detail": "SUCCESS_STOP_BOT",
    }

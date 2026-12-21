import os
import random
import string
import asyncio

import aiohttp
import hikari

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN manquant")

API = "https://discord.com/api/v9/unique-username/username-attempt-unauthed"
HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "X-Discord-Locale": "en-US",
}
CHARSET = string.ascii_lowercase + string.digits
DELAY = 2.5
BATCH = 5

bot = hikari.GatewayBot(TOKEN)


async def check(session, pseudo):
    """True = libre, False = pris, None = non évalué."""
    for _ in range(6):
        try:
            async with session.post(API, headers=HEADERS, json={"username": pseudo}) as r:
                if r.status == 429:
                    data = await r.json()
                    await asyncio.sleep(float(data.get("retry_after", 5)) + 1)
                    continue
                if r.status == 200:
                    data = await r.json()
                    return data.get("taken") is False
                return None
        except (aiohttp.ClientError, asyncio.TimeoutError):
            await asyncio.sleep(3)
    return None


@bot.listen(hikari.StartedEvent)
async def on_started(event):
    app = await bot.rest.fetch_application()
    await bot.rest.set_application_commands(
        app.id,
        [hikari.impl.SlashCommandBuilder("generate", "Génère et vérifie 100 pseudos de 4 caractères")],
    )
    print("4LC Checker est connecté !")


@bot.listen(hikari.InteractionCreateEvent)
async def on_interaction(event):
    interaction = event.interaction
    if not isinstance(interaction, hikari.CommandInteraction):
        return
    if interaction.command_name != "generate":
        return

    await interaction.create_initial_response(hikari.ResponseType.DEFERRED_MESSAGE_CREATE)

    pseudos = set()
    while len(pseudos) < 100:
        pseudos.add("".join(random.choices(CHARSET, k=4)))

    pseudos = sorted(pseudos)
    lignes = []
    libres = []

    def rendu(final=False):
        corps = "".join(f"{e} `{p}`\n" for e, p in lignes)
        if final:
            recap = "\n".join(f"`{p}`" for p in libres) or "aucun"
            return f"🎲 **4LC Checker | {len(lignes)} testés, {len(libres)} libres**\n\n{corps}\n**Dispos :**\n{recap}"
        return f"🎲 **4LC Checker | {len(lignes)}/100**\n\n{corps}"

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
        for i, pseudo in enumerate(pseudos, 1):
            res = await check(session, pseudo)

            if res is True:
                emoji = "✅"
                libres.append(pseudo)
            elif res is False:
                emoji = "❌"
            else:
                emoji = "⚠️"

            lignes.append((emoji, pseudo))

            if i % BATCH == 0 and i < 100:
                await interaction.edit_initial_response(content=rendu())
            await asyncio.sleep(DELAY)

    await interaction.edit_initial_response(content=rendu(final=True))


bot.run()
import os
import random
import discord
from discord import app_commands

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


@tree.command(name="check", description="Vérifie le format d'un pseudo")
async def check(interaction: discord.Interaction, pseudo: str):
    valide = len(pseudo) == 4 and pseudo.isascii() and pseudo.isalnum()

    if valide:
        message = (
            f"✅ `{pseudo}` respecte le format de 4 caractères.\n"
            "⚠️ Sa disponibilité ne peut pas être vérifiée par le bot."
        )
    else:
        message = "❌ Le pseudo doit contenir exactement 4 lettres ou chiffres."

    await interaction.response.send_message(message, ephemeral=True)


@tree.command(name="generate", description="Génère des pseudos de 4 caractères")
async def generate(interaction: discord.Interaction, nombre: app_commands.Range[int, 1, 25] = 10):
    caracteres = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    pseudos = set()

    while len(pseudos) < nombre:
        pseudos.add("".join(random.choices(caracteres, k=4)))

    await interaction.response.send_message(
        "🎲 **Tes pseudos :**\n" + "\n".join(f"`{p}`" for p in pseudos)
    )


@client.event
async def on_ready():
    await tree.sync()
    print(f"Connecté en tant que {client.user}")


if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN manquant")

client.run(TOKEN)
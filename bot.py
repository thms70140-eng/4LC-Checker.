
import os
import random
import hikari

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN manquant")

bot = hikari.GatewayBot(TOKEN)


@bot.listen(hikari.StartedEvent)
async def on_started(event):
    app = await bot.rest.fetch_application()

    generate_command = hikari.impl.SlashCommandBuilder(
        "generate",
        "Génère et vérifie 100 pseudos de 4 caractères"
    )

    await bot.rest.set_application_commands(
        app.id,
        [generate_command]
    )

    print("4LC Checker est connecté !")


@bot.listen(hikari.InteractionCreateEvent)
async def on_interaction(event):
    interaction = event.interaction

    if not isinstance(interaction, hikari.CommandInteraction):
        return

    if interaction.command_name == "generate":

        await interaction.create_initial_response(
            hikari.ResponseType.DEFERRED_MESSAGE_CREATE
        )

        caracteres = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        pseudos = set()

        while len(pseudos) < 100:
            pseudo = "".join(
                random.choices(caracteres, k=4)
            )
            pseudos.add(pseudo)

        message = "🎲 **4LC Checker | Résultats**\n\n"

        for pseudo in sorted(pseudos):
            valide = (
                len(pseudo) == 4
                and pseudo.isascii()
                and pseudo.isalnum()
            )

            emoji = "✅" if valide else "❌"

            message += f"{emoji} `{pseudo}`\n"

        message += (
            "\n⚠️ La disponibilité réelle sur Discord "
            "n'est pas vérifiée."
        )

        await interaction.edit_initial_response(
            content=message
        )


bot.run()

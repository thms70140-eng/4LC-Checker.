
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

    check_command = hikari.impl.SlashCommandBuilder(
        "check",
        "Vérifie le format d'un pseudo"
    ).add_option(
        hikari.CommandOption(
            type=hikari.OptionType.STRING,
            name="pseudo",
            description="Pseudo de 4 caractères",
            is_required=True
        )
    )

    generate_command = hikari.impl.SlashCommandBuilder(
        "generate",
        "Génère 10 pseudos de 4 caractères"
    )

    await bot.rest.set_application_commands(
        app.id,
        [check_command, generate_command]
    )

    print("4LC Checker est connecté !")


@bot.listen(hikari.InteractionCreateEvent)
async def on_interaction(event):
    interaction = event.interaction

    if not isinstance(interaction, hikari.CommandInteraction):
        return

    if interaction.command_name == "check":

        await interaction.create_initial_response(
            hikari.ResponseType.DEFERRED_MESSAGE_CREATE,
            flags=hikari.MessageFlag.EPHEMERAL
        )

        pseudo = interaction.options[0].value

        valide = (
            len(pseudo) == 4
            and pseudo.isascii()
            and pseudo.isalnum()
        )

        if valide:
            message = (
                f"✅ `{pseudo}` respecte le format.\n"
                "⚠️ Disponibilité non vérifiable."
            )
        else:
            message = "❌ Il faut exactement 4 lettres ou chiffres."

        await interaction.edit_initial_response(
            content=message
        )

    elif interaction.command_name == "generate":

        await interaction.create_initial_response(
            hikari.ResponseType.DEFERRED_MESSAGE_CREATE
        )

        caracteres = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        pseudos = set()

        while len(pseudos) < 10:
            pseudos.add(
                "".join(random.choices(caracteres, k=4))
            )

        message = "🎲 **Tes pseudos :**\n"
        message += "\n".join(f"`{p}`" for p in pseudos)

        await interaction.edit_initial_response(
            content=message
        )


bot.run()

import discord
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)


# Função para tocar sons
def tocar_som(voz, caminho):

    if voz.is_playing():
        voz.stop()

    audio = discord.FFmpegPCMAudio(caminho)

    voz.play(audio)


# Painel de botões
class SoundboardView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

        pasta = "sons"

        if os.path.exists(pasta):

            arquivos = os.listdir(pasta)

            for arquivo in arquivos:

                if arquivo.endswith(".mp3"):

                    nome_som = arquivo.replace(".mp3", "")

                    botao = discord.ui.Button(
                        label=nome_som,
                        style=discord.ButtonStyle.primary,
                        custom_id=f"som_{nome_som}"
                    )

                    botao.callback = self.criar_callback(nome_som)

                    self.add_item(botao)


    def criar_callback(self, nome_som):

        async def callback(interaction):

            guild = interaction.guild

            if not guild.voice_client:
                await interaction.response.send_message(
                    "Eu preciso estar em um canal de voz primeiro!",
                    ephemeral=True
                )
                return


            caminho = f"sons/{nome_som}.mp3"

            voz = guild.voice_client

            tocar_som(voz, caminho)


            await interaction.response.send_message(
                f"Tocando som: {nome_som} 🔊",
                ephemeral=True
            )

        return callback



@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")



@bot.event
async def on_message(message):

    if message.author == bot.user:
        return


    if message.content == "!ping":
        await message.channel.send("Pong! 🏓")



    if message.content == "!entrar":

        if message.author.voice:

            canal = message.author.voice.channel

            if message.guild.voice_client:
                await message.guild.voice_client.move_to(canal)

            else:
                await canal.connect()


            await message.channel.send("Entrei no canal de voz 🔊")


        else:

            await message.channel.send(
                "Você precisa estar em um canal de voz!"
            )



    if message.content == "!painel":

        view = SoundboardView()

        await message.channel.send(
            "🎛️ **Soundboard**\n\nEscolha um som:",
            view=view
        )



    if message.content == "!sons":

        pasta = "sons"

        arquivos = os.listdir(pasta)

        sons = []

        for arquivo in arquivos:

            if arquivo.endswith(".mp3"):
                sons.append(arquivo.replace(".mp3", ""))


        lista = "\n".join(sons)

        await message.channel.send(
            f"🎵 Sons disponíveis:\n\n{lista}"
        )



    if message.content == "!parar":

        if not message.guild.voice_client:
            await message.channel.send(
                "Eu não estou conectado em nenhum canal de voz!"
            )
            return


        voz = message.guild.voice_client


        if voz.is_playing():

            voz.stop()

            await message.channel.send(
                "⏹️ Áudio parado!"
            )

        else:

            await message.channel.send(
                "Nenhum áudio está tocando."
            )



    if message.content.startswith("!som "):

        nome_som = message.content.replace("!som ", "").strip()

        caminho = f"sons/{nome_som}.mp3"


        if not message.guild.voice_client:

            await message.channel.send(
                "Eu preciso estar em um canal de voz primeiro!"
            )

            return


        if not os.path.exists(caminho):

            await message.channel.send(
                f"Som '{nome_som}' não encontrado!"
            )

            return


        voz = message.guild.voice_client


        tocar_som(
            voz,
            caminho
        )


        await message.channel.send(
            f"Tocando som: {nome_som} 🔊"
        )



bot.run(TOKEN)
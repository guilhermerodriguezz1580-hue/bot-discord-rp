import discord
from discord.ext import commands
from discord import app_commands
import asyncio
import os

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# CONFIG
CANAL_LOGS = 1482721051866566827
CARGO_RECRUTADOR_ID = 1482319506805227527

# PERGUNTAS
perguntas = [
    {"pergunta": "O que é DM?", "respostas": ["matar sem motivo", "matar alguém sem motivo"]},
    {"pergunta": "SAMU pode ser assaltado?", "respostas": ["não", "nao"]},
    {"pergunta": "Pode usar hack?", "respostas": ["não", "nao"]},
    {"pergunta": "O que é DARK RP?", "respostas": ["rp proibido", "roleplay proibido"]}
]

# PAINEL
class Painel(discord.ui.View):
    @discord.ui.button(label="📋 Alistar-se", style=discord.ButtonStyle.green)
    async def alistar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("✅ Alistamento enviado!", ephemeral=True)

        canal_logs = bot.get_channel(CANAL_LOGS)

        embed = discord.Embed(title="📥 Novo Alistamento", color=discord.Color.blue())
        embed.add_field(name="Jogador", value=interaction.user.mention)

        await canal_logs.send(embed=embed, view=AceitarView(interaction.user))


class AceitarView(discord.ui.View):
    def __init__(self, user):
        super().__init__(timeout=None)
        self.user = user

    @discord.ui.button(label="✅ Aceitar", style=discord.ButtonStyle.green)
    async def aceitar(self, interaction: discord.Interaction, button: discord.ui.Button):

        # VERIFICA CARGO PELO ID
        if not any(role.id == CARGO_RECRUTADOR_ID for role in interaction.user.roles):
            await interaction.response.send_message("❌ Você não é recrutador!", ephemeral=True)
            return

        guild = interaction.guild

        canal = await guild.create_text_channel(f"form-{self.user.name}")

        await canal.set_permissions(guild.default_role, read_messages=False)
        await canal.set_permissions(self.user, read_messages=True, send_messages=True)
        await canal.set_permissions(interaction.user, read_messages=True, send_messages=True)

        await interaction.response.send_message("✅ Formulário iniciado!", ephemeral=True)

        await iniciar_formulario(canal, self.user)


async def iniciar_formulario(canal, user):
    def check(m):
        return m.author == user and m.channel == canal

    for p in perguntas:
        await canal.send(f"📌 {p['pergunta']}")

        try:
            msg = await bot.wait_for("message", timeout=60.0, check=check)
        except asyncio.TimeoutError:
            await canal.send("⏰ Tempo esgotado! Reprovado.")
            return

        resposta = msg.content.lower()

        if resposta not in p["respostas"]:
            await canal.send("❌ Resposta incorreta! Reprovado.")
            return
        else:
            await canal.send("✅ Correto!")

    await canal.send("🎉 Você foi APROVADO!")


# COMANDOS

@bot.tree.command(name="dashboard", description="Painel de recrutamento")
async def dashboard(interaction: discord.Interaction):
    await interaction.response.send_message(
        "📋 Clique abaixo para se alistar:",
        view=Painel()
    )

@bot.tree.command(name="meta", description="Definir meta")
@app_commands.describe(texto="Texto da meta")
async def meta(interaction: discord.Interaction, texto: str):
    embed = discord.Embed(title="📊 META", color=discord.Color.green())
    embed.description = texto
    await interaction.response.send_message(embed=embed)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"🔥 Bot online como {bot.user}")


# TOKEN SEGURO
bot.run(os.getenv("TOKEN"))

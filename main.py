import re
from decimal import Decimal, InvalidOperation, ROUND_DOWN
import asyncio
import discord
from discord import app_commands, ui
from discord.ext import commands

# ==============================
# CONFIGURAÇÕES (CALCULADORA)
# ==============================

TOKEN = ""
GUILD_ID = 1565867628545843250

COR = 0x1A7BCF

VALOR_1000_ROBUX = Decimal("48.50")
MINIMO_ROBUX = Decimal("50")

MINIMO_REAIS = (
    MINIMO_ROBUX * VALOR_1000_ROBUX / Decimal("1000")
)

# Emojis personalizados
EMOJI_ROBUX_DOURADO = "<:robux:1571222835123327027>"
EMOJI_ROBUX_BRANCO = "<:robux:1570568205871616080>"


# ==============================
# CONFIGURAÇÕES (SUPORTE / TICKETS)
# ==============================

CANAL_PAINEL_SUPORTE_ID = 1566212071190958121
CATEGORIA_TICKET_ID = 1566258816910229694
CARGO_SUPORTE_ID = 1567234537556025424
COR_SUPORTE = 0xD92B2B
COR_FECHAMENTO = 0xE63946

EMOJI_ASSUMIR_ID = 1570451435013804112
LINHA_SEPARADORA = "────────────────────"

PREFIXOS_TICKET = ("atendimento-", "parceria-", "prêmio-", "premio-", "compra-", "denúncia-", "denuncia-")

# Armazena o ID do responsável por canal de ticket em memória
responsaveis_ticket: dict[int, int] = {}

# Texto da embed principal de suporte
TEXTO_PAINEL_SUPORTE = (
    "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>Utilize esse painel para・ ୨୧\n"
    "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
    "・<:PS_Atendimento:1579722924569399296> Atendimento com a Equipe\n"
    "・<:PS_Parceria:1579722040057790645> Fechar Parceria\n"
    "・<:PS_Presente:1580034437914304532> Resgatar Prêmios\n"
    "・<:PS_Compras:1580035087943204914> Fazer Compras Manualmente\n"
    "・<:PS_Compras:1571228272044413018> Fazer Denúncias\n"
    "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
    "୨୧・**Para qualquer outro assunto não listado acima, utilize a função __Atendimento com a Equipe__**\n"
    "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
    "୨୧・**Qualquer dúvida, acione a Equipe** <a:Prism_Borboletas:1570994839070314577>"
)

# ==============================================================================
# ONDE EDITAR OS TEXTOS DE CADA EMBED DENTRO DO CANAL PRIVADO
# ==============================================================================
# Altere livremente os campos "titulo", "conteudo_ticket" e "cor" de cada opção.
# Variáveis disponíveis:
#   {usuario}, {mencao} -> em todas as opções
#   {assunto}          -> disponível em "atendimento"
#   {categoria_compra}, {nick}, {quantidade_item} -> disponíveis em "compra"
MENSAGENS_TICKET = {
    "atendimento": {
        "prefixo_canal": "Atendimento",
        "titulo": "୨୧・Ticket ㅤ・ㅤ Atendimento ・ ✦",
        "conteudo_ticket": (
            "୨୧・**Olá, {mencao}! Seja muito bem-vindo(a) ao canal de atendimento da Prismatic Store**! ♡\n"
            "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "୨୧・**Agradecemos pelo seu contato! Pedimos que aguarde enquanto um de nossos membros da equipe assume seu atendimento. Em breve, estaremos à disposição para auxiliá-lo (a) da melhor maneira possível**!\n"
            "<:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "**Será um prazer atendê-lo (a)** !\n\n"
            "📌 **Assunto informado:**\n{assunto}"
        ),
        "cor": COR_SUPORTE,
    },
    "parceria": {
        "prefixo_canal": "Parceria",
        "titulo": "୨୧・Ticket ㅤ・ㅤ Parceria ・ ✦",
        "conteudo_ticket": (
            "୨୧・**Olá {mencao} ! Seja bem-vindo (a) Ao canal para Parceria da Prismatic Store**!\n\n"
            "୨୧・**Agradecemos imensamente pelo seu interesse em estabelecer uma parceria conosco. Ficamos felizes com a oportunidade de conhecer sua comunidade e avaliar a possibilidade de construirmos uma parceria sólida, proveitosa e duradoura para ambas as partes!**\n"
            "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "୨୧・**Pedimos que aguarde um instante enquanto nossa equipe responsável realiza o atendimento. Em breve, um de nossos membros da administração dará continuidade à sua solicitação**!\n"
            "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "୨୧・**Agradecemos pela preferência e pelo interesse na Prismatic Store**! ♡"
        ),
        "cor": COR_SUPORTE,
    },
    "premio": {
        "prefixo_canal": "Prêmio",
        "titulo": "୨୧・Ticket ㅤ・ㅤ Prêmios ・ ✦",
        "conteudo_ticket": (
            "୨୧・**Olá, {mencao}! Seja muito bem-vindo(a) ao canal Resgatar Prêmios da Prismatic Store**! ♡\n"
            "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "୨୧・**Agradecemos pelo seu contato! Pedimos que aguarde enquanto um de nossos membros da equipe assume seu atendimento. Em breve, estaremos à disposição para auxiliá-lo (a) da melhor maneira possíve**!\n"
            "<:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "**Será um prazer atendê-lo (a)** !"
        ),
        "cor": COR_SUPORTE,
    },
    "compra": {
        "prefixo_canal": "Compra",
        "titulo": "୨୧・Ticket ㅤ・ㅤ Manual ・ ✦",
        "conteudo_ticket": (
            "୨୧・**Olá, {mencao}! Seja muito bem-vindo(a) ao canal de Compras Manuais da Prismatic Store**! ♡\n"
            "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "୨୧・**Agradecemos imensamente pela preferência e por escolher nossa loja! Pedimos, por gentileza, que aguarde enquanto um de nossos membros da equipe assume o atendimento e dá continuidade à sua solicitação**!\n"
            "<:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "୨୧・**Estamos à disposição para auxiliá-lo(a) durante todo o processo de compra. Será um prazer atendê-lo(a)**!\n\n"
            "Informações fornecidas pelo usuário:\n"

            "<:PS_Compras:1580035087943204914> **O que deseja adquirir:** {categoria_compra}\n"
            "<:PS_Caixa:1569733820415090920> **Item que deseja:** {quantidade_item}\n"
            "👤 **Nick:** `{nick}`"
        ),
        "cor": COR_SUPORTE,
    },
    "denuncia": {
        "prefixo_canal": "Denúncia",
        "titulo": "୨୧・Ticket ㅤ・ㅤ Denúncia ・ ✦",
        "conteudo_ticket": (
            "୨୧・**Olá, {mencao}! Seja muito bem-vindo(a) ao canal de Denúncias da Prismatic Store!**! ♡\n"
            "<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "୨୧・**Agradecemos pelo seu contato! Pedimos que aguarde enquanto um de nossos membros da equipe assume seu atendimento. Em breve, estaremos à disposição para auxiliá-lo (a) da melhor maneira possível**!\n"
            "<:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・<:PS_Transparente:1580069295734530138><:PS_Transparente:1580069295734530138>・・・・\n"
            "୨୧・**Pedimos que envie as provas aqui no Ticket para que elas sejam analisadas e as medidas cabíveis sejam tomadas**!"
        ),
        "cor": COR_SUPORTE,
    },
}


# ==============================
# FUNÇÕES DE CONVERSÃO E SUPORTE
# ==============================

def formatar_reais(valor):
    valor = f"{valor:,.2f}"
    return "R$ " + valor.replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_numero(valor):
    return f"{valor:,.0f}".replace(",", ".")


def converter_valor(texto):
    try:
        valor = Decimal(texto.strip().replace(",", "."))

        if not valor.is_finite() or valor <= 0:
            return None

        return valor

    except InvalidOperation:
        return None


def sanitizar_nome_canal(nome: str) -> str:
    nome_limpo = re.sub(r"[^a-zA-Z0-9_-]", "", nome.lower())
    return nome_limpo[:80] if nome_limpo else "membro"


def construir_embed_painel_suporte() -> discord.Embed:
    embed = discord.Embed(
        title="𐙚 • Ticket   ·   Suporte • ✦",
        description=TEXTO_PAINEL_SUPORTE,
        color=COR_SUPORTE,
    )
    embed.set_footer(text="Prismatic Store | Suporte")
    return embed


def montar_descricao_embed_ticket(
    criador_mencao: str,
    responsavel_mencao: str | None,
    conteudo_ticket: str,
) -> str:
    """Monta a estrutura: pessoa que abriu -> responsável -> espaço do botão -> linha separadora -> mensagem."""
    texto_responsavel = responsavel_mencao if responsavel_mencao else "*Aguardando...*"
    bloco_superior = (
        f"• **Pessoa que abriu:** {criador_mencao}\n"
        f"  └ **Responsável:** {texto_responsavel}\n"
        f"{LINHA_SEPARADORA}"
    )
    return f"{bloco_superior}\n\n{conteudo_ticket}"


def buscar_ticket_ativo_do_membro(
    guild: discord.Guild,
    membro: discord.Member | discord.User,
) -> discord.TextChannel | None:
    """Verifica se o membro já possui um ticket aberto na categoria configurada."""
    categoria = guild.get_channel(CATEGORIA_TICKET_ID)
    if not isinstance(categoria, discord.CategoryChannel):
        return None

    nome_sanitizado = sanitizar_nome_canal(membro.name)
    sufixo_esperado = f"-{nome_sanitizado}"

    for canal in categoria.text_channels:
        nome_canal_lower = canal.name.lower()
        if nome_canal_lower.startswith(PREFIXOS_TICKET) and nome_canal_lower.endswith(sufixo_esperado):
            return canal

        perms = canal.permissions_for(membro)
        if nome_canal_lower.startswith(PREFIXOS_TICKET) and perms.view_channel:
            return canal

    return None


async def criar_canal_ticket(
    interaction: discord.Interaction,
    tipo_ticket: str,
    format_kwargs: dict,
):
    config = MENSAGENS_TICKET[tipo_ticket]
    guild = interaction.guild
    membro = interaction.user

    if guild is None:
        await interaction.response.send_message(
            "Este menu só funciona dentro de um servidor.",
            ephemeral=True,
        )
        return

    ticket_existente = buscar_ticket_ativo_do_membro(guild, membro)
    if ticket_existente is not None:
        msg = f"❌ Você já possui um ticket aberto em {ticket_existente.mention}! Feche-o antes de abrir outro."
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)
        return

    categoria = guild.get_channel(CATEGORIA_TICKET_ID)
    if not isinstance(categoria, discord.CategoryChannel):
        msg = f"Categoria com ID `{CATEGORIA_TICKET_ID}` não encontrada."
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)
        return

    if not interaction.response.is_done():
        await interaction.response.defer(ephemeral=True)

    cargo_suporte = guild.get_role(CARGO_SUPORTE_ID)
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        membro: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            attach_files=True,
            embed_links=True,
            read_message_history=True,
        ),
        guild.me: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            manage_channels=True,
            manage_messages=True,
            embed_links=True,
        ),
    }
    if cargo_suporte is not None:
        overwrites[cargo_suporte] = discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            attach_files=True,
            embed_links=True,
            read_message_history=True,
        )

    nome_usuario = sanitizar_nome_canal(membro.name)
    nome_canal = f"{config['prefixo_canal']}-{nome_usuario}"

    try:
        canal_ticket = await guild.create_text_channel(
            name=nome_canal,
            category=categoria,
            overwrites=overwrites,
            reason=f"Ticket ({config['prefixo_canal']}) aberto por {membro} ({membro.id})",
        )
    except discord.Forbidden:
        await interaction.followup.send(
            "Não tenho permissão para criar canais nessa categoria (`Gerenciar Canais`).",
            ephemeral=True,
        )
        return
    except discord.HTTPException as e:
        await interaction.followup.send(
            f"Erro ao criar o canal de ticket: `{e}`",
            ephemeral=True,
        )
        return

    dados_formatacao = {
        "usuario": membro.display_name,
        "mencao": membro.mention,
        **format_kwargs,
    }

    conteudo_formatado = config["conteudo_ticket"].format(**dados_formatacao)
    descricao_completa = montar_descricao_embed_ticket(
        criador_mencao=membro.mention,
        responsavel_mencao=None,
        conteudo_ticket=conteudo_formatado,
    )

    embed_interno = discord.Embed(
        title=config["titulo"].format(**dados_formatacao),
        description=descricao_completa,
        color=config["cor"],
    )

    conteudo_fora_embed = f"<@&{CARGO_SUPORTE_ID}> {membro.mention}"

    await canal_ticket.send(
        content=conteudo_fora_embed,
        embed=embed_interno,
        view=AssumirTicketView(),
        allowed_mentions=discord.AllowedMentions(roles=True, users=True),
    )

    await interaction.followup.send(
        f"Seu ticket foi criado em {canal_ticket.mention}!",
        ephemeral=True,
    )


# ==============================
# JANELAS (MODALS)
# ==============================

class CalculadoraModal(discord.ui.Modal):

    def __init__(self, modo):
        self.modo = modo

        if modo == "robux":
            titulo = "Robux para Reais"
            label = "Quantidade de Robux"
            placeholder = "Ex: 1000"
        else:
            titulo = "Reais para Robux"
            label = "Valor em Reais"
            placeholder = "Ex: 48,00"

        super().__init__(title=titulo)

        self.valor = discord.ui.TextInput(
            label=label,
            placeholder=placeholder,
            required=True,
            max_length=15
        )

        self.add_item(self.valor)

    async def on_submit(self, interaction: discord.Interaction):

        valor = converter_valor(self.valor.value)

        if valor is None:
            await interaction.response.send_message(
                "❌ Informe um valor válido e maior que zero.",
                ephemeral=True
            )
            return

        # ==========================
        # ROBUX PARA REAIS
        # ==========================

        if self.modo == "robux":

            if valor != valor.to_integral_value():
                await interaction.response.send_message(
                    "❌ Informe uma quantidade inteira de Robux.",
                    ephemeral=True
                )
                return

            if valor < MINIMO_ROBUX:
                await interaction.response.send_message(
                    f"❌ A quantidade mínima permitida é "
                    f"**{formatar_numero(MINIMO_ROBUX)} Robux**.",
                    ephemeral=True
                )
                return

            resultado = (
                valor * VALOR_1000_ROBUX / Decimal("1000")
            )

            mensagem = (
                f"{EMOJI_ROBUX_DOURADO} **Quantidade informada:** "
                f"{formatar_numero(valor)} Robux\n\n"
                f"💰 **Valor correspondente:** "
                f"{formatar_reais(resultado)}"
            )

        # ==========================
        # REAIS PARA ROBUX
        # ==========================

        else:

            if valor < MINIMO_REAIS:
                await interaction.response.send_message(
                    f"❌ O valor mínimo permitido é "
                    f"**{formatar_reais(MINIMO_REAIS)}**, "
                    f"equivalente a 50 Robux.",
                    ephemeral=True
                )
                return

            resultado = (
                valor * Decimal("1000") / VALOR_1000_ROBUX
            ).to_integral_value(rounding=ROUND_DOWN)

            mensagem = (
                f"💰 **Valor informado:** {formatar_reais(valor)}\n\n"
                f"{EMOJI_ROBUX_DOURADO} **Robux correspondentes:** "
                f"{formatar_numero(resultado)} Robux"
            )

        # ==========================
        # RESULTADO
        # ==========================

        embed = discord.Embed(
            title="Resultado da conversão",
            description=mensagem,
            color=COR
        )

        embed.set_footer(
            text="Prismatic Store • Conversão via Roblox Plus"
        )

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )


class AtendimentoModal(ui.Modal, title="Atendimento"):
    assunto = ui.TextInput(
        label="Qual o assunto do ticket?",
        placeholder="Ex: Dúvida sobre pedido, ajuda com conta...",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=500,
    )

    async def on_submit(self, interaction: discord.Interaction):
        await criar_canal_ticket(
            interaction=interaction,
            tipo_ticket="atendimento",
            format_kwargs={"assunto": self.assunto.value.strip()},
        )


class CompraManualModal(ui.Modal, title="Compras Manuais"):
    # Labels mantidos <= 45 caracteres conforme limite da API do Discord
    categoria = ui.TextInput(
        label="O que quer adquirir? (Robux, Murder, Ambos)",
        placeholder="Digite: Robux, Murder ou Ambos",
        style=discord.TextStyle.short,
        required=True,
        max_length=20,
    )

    nick = ui.TextInput(
        label="Qual o seu nick?",
        placeholder="Ex: SeuNickNoJogo",
        style=discord.TextStyle.short,
        required=True,
        max_length=100,
    )

    quantidade_item = ui.TextInput(
        label="O que ou quanto deseja adquirir?",
        placeholder="Ex: 1000 Robux / Faca X / 500 Robux + item Murder",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=500,
    )

    async def on_submit(self, interaction: discord.Interaction):
        mapa_opcoes = {
            "robux": "Robux",
            "murder": "Murder",
            "ambos": "Ambos",
        }
        categoria_normalizada = mapa_opcoes.get(self.categoria.value.strip().lower())

        if categoria_normalizada is None:
            await interaction.response.send_message(
                "❌ Escolha uma opção válida em **O que quer adquirir?**: **Robux**, **Murder** ou **Ambos**.",
                ephemeral=True,
            )
            return

        await criar_canal_ticket(
            interaction=interaction,
            tipo_ticket="compra",
            format_kwargs={
                "categoria_compra": categoria_normalizada,
                "nick": self.nick.value.strip(),
                "quantidade_item": self.quantidade_item.value.strip(),
            },
        )


class MotivoFechamentoModal(ui.Modal, title="Fechar Ticket"):
    motivo = ui.TextInput(
        label="Motivo do fechamento",
        placeholder="Ex: Atendimento concluído, dúvida resolvida...",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=500,
    )

    async def on_submit(self, interaction: discord.Interaction):
        canal = interaction.channel
        if not isinstance(canal, discord.TextChannel):
            await interaction.response.send_message(
                "❌ Este comando só pode ser usado em um canal de texto.",
                ephemeral=True,
            )
            return

        motivo_texto = self.motivo.value.strip()

        embed_fechamento = discord.Embed(
            title="🔒 Ticket em Encerramento",
            description=(
                f"Este ticket foi encerrado por {interaction.user.mention}.\n\n"
                f"📝 **Motivo:**\n{motivo_texto}\n\n"
                f"⏳ **Este canal será fechado em 10 segundos.**"
            ),
            color=COR_FECHAMENTO,
        )
        embed_fechamento.set_footer(text="Sistema de Tickets • Fechamento Automático")

        await interaction.response.send_message(embed=embed_fechamento)
        responsaveis_ticket.pop(canal.id, None)

        await asyncio.sleep(10)

        try:
            await canal.delete(reason=f"Ticket fechado por {interaction.user} | Motivo: {motivo_texto}")
        except discord.Forbidden:
            await canal.send("❌ Não tenho permissão para excluir este canal.")
        except discord.HTTPException:
            pass


# ==============================
# BOTÕES E MENUS
# ==============================

class CalculadoraView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Robux para Reais",
        emoji="<:robux:1571222835123327027>",
        style=discord.ButtonStyle.primary,
        custom_id="calculadora_robux"
    )
    async def robux_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        await interaction.response.send_modal(
            CalculadoraModal("robux")
        )

    @discord.ui.button(
        label="Reais para Robux",
        emoji="<:robux:1571222835123327027>",
        style=discord.ButtonStyle.primary,
        custom_id="calculadora_reais"
    )
    async def reais_button(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        await interaction.response.send_modal(
            CalculadoraModal("reais")
        )


class ConfirmarFecharTicketView(ui.View):
    def __init__(self):
        super().__init__(timeout=180)

    @ui.button(
        label="Fechar Ticket",
        emoji="🔒",
        style=discord.ButtonStyle.danger,
    )
    async def confirmar_fechar_button(
        self,
        interaction: discord.Interaction,
        button: ui.Button,
    ):
        canal = interaction.channel
        responsavel_id = responsaveis_ticket.get(canal.id) if isinstance(canal, discord.TextChannel) else None

        if responsavel_id is not None and interaction.user.id != responsavel_id:
            await interaction.response.send_message(
                f"❌ Apenas o responsável atual (<@{responsavel_id}>) pode fechar este ticket.",
                ephemeral=True,
            )
            return

        await interaction.response.send_modal(MotivoFechamentoModal())


class AssumirTicketView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(
        label=None,
        emoji=discord.PartialEmoji(name="assumir_ticket", id=EMOJI_ASSUMIR_ID),
        style=discord.ButtonStyle.secondary,
        custom_id="assumir_ticket_v1",
    )
    async def assumir_ticket_button(
        self,
        interaction: discord.Interaction,
        button: ui.Button,
    ):
        canal = interaction.channel
        if not isinstance(canal, discord.TextChannel) or interaction.guild is None:
            await interaction.response.send_message(
                "❌ Este botão só pode ser usado em um canal de texto.",
                ephemeral=True,
            )
            return

        responsavel_atual_id = responsaveis_ticket.get(canal.id)

        # Se o responsável atual apertar novamente no botão de assumir, exibe o botão de fechar em ephemeral
        if responsavel_atual_id is not None:
            if interaction.user.id == responsavel_atual_id:
                await interaction.response.send_message(
                    view=ConfirmarFecharTicketView(),
                    ephemeral=True,
                )
            else:
                await interaction.response.send_message(
                    f"❌ Este ticket já foi assumido por <@{responsavel_atual_id}>.",
                    ephemeral=True,
                )
            return

        # Primeira vez assumindo o ticket: define responsável e atualiza a linha da embed
        responsaveis_ticket[canal.id] = interaction.user.id

        if interaction.message and interaction.message.embeds:
            embed_atual = interaction.message.embeds[0]
            descricao_base = embed_atual.description or ""
            linha_antiga = "  └ **Responsável:** *Aguardando...*"
            linha_nova = f"  └ **Responsável:** {interaction.user.mention}"

            if linha_antiga in descricao_base:
                embed_atual.description = descricao_base.replace(linha_antiga, linha_nova, 1)
            else:
                embed_atual.description = f"{linha_nova}\n{descricao_base}"

            await interaction.message.edit(embed=embed_atual, view=self)

        await interaction.response.send_message(
            "✅ Você assumiu este ticket! Quando quiser fechá-lo, aperte o botão de assumir novamente.",
            ephemeral=True,
        )


class MenuTicketSelect(ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Atendimento",
                value="atendimento",
                description="Precisa de atendimento? Clique aqui",
                emoji="👤",
            ),
            discord.SelectOption(
                label="Parceria",
                value="parceria",
                description="Deseja fechar uma parceria? Clique aqui",
                emoji="🤝",
            ),
            discord.SelectOption(
                label="Resgatar prêmios",
                value="premio",
                description="Ganhou algum prêmio? Resgate aqui",
                emoji="🎁",
            ),
            discord.SelectOption(
                label="Compras manuais",
                value="compra",
                description="Quer fazer uma compra manual? Clique aqui",
                emoji="🛍️",
            ),
            discord.SelectOption(
                label="Denúncias",
                value="denuncia",
                description="Deseja realizar alguma denúncia? Clique aqui",
                emoji="⚠️",
            ),
        ]
        super().__init__(
            placeholder="Selecione o assunto do ticket...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="menu_assunto_ticket_v1",
        )

    async def callback(self, interaction: discord.Interaction):
        escolha = self.values[0]

        if interaction.guild is not None:
            ticket_existente = buscar_ticket_ativo_do_membro(interaction.guild, interaction.user)
            if ticket_existente is not None:
                await interaction.response.send_message(
                    f"❌ Você já possui um ticket aberto em {ticket_existente.mention}! Feche-o antes de abrir outro.",
                    ephemeral=True,
                )
                return

        if escolha == "atendimento":
            await interaction.response.send_modal(AtendimentoModal())
            return

        if escolha == "compra":
            await interaction.response.send_modal(CompraManualModal())
            return

        await criar_canal_ticket(
            interaction=interaction,
            tipo_ticket=escolha,
            format_kwargs={},
        )


class PainelTicketView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(MenuTicketSelect())


# ==============================
# INICIALIZAÇÃO DO BOT
# ==============================

class MeuBot(commands.Bot):

    async def setup_hook(self):

        self.add_view(CalculadoraView())
        self.add_view(PainelTicketView())
        self.add_view(AssumirTicketView())

        guild = discord.Object(id=GUILD_ID)

        self.tree.copy_global_to(guild=guild)

        synced = await self.tree.sync(guild=guild)

        print("==============================")
        print("       SINCRONIZAÇÃO")
        print("==============================")
        print(f"Comandos sincronizados: {len(synced)}")

        for comando in synced:
            print(f"Comando disponível: /{comando.name}")

        print("==============================")


intents = discord.Intents.default()
intents.message_content = True

bot = MeuBot(
    command_prefix="!",
    intents=intents
)


async def enviar_painel_suporte(guild: discord.Guild) -> tuple[bool, str]:
    canal_alvo = guild.get_channel(CANAL_PAINEL_SUPORTE_ID)
    if not isinstance(canal_alvo, discord.TextChannel):
        return False, f"Canal de destino `{CANAL_PAINEL_SUPORTE_ID}` não encontrado."

    try:
        await canal_alvo.send(
            embed=construir_embed_painel_suporte(),
            view=PainelTicketView(),
        )
        return True, f"Painel de suporte enviado em {canal_alvo.mention}!"
    except discord.Forbidden:
        return False, f"Sem permissão para enviar mensagens em {canal_alvo.mention}."
    except discord.HTTPException as e:
        return False, f"Erro ao enviar painel de suporte: `{e}`"


# ==============================
# COMANDO /CALCULADORA
# ==============================

@bot.tree.command(
    name="calculadora",
    description="Envia a calculadora de Robux"
)
@app_commands.default_permissions(administrator=True)
async def calculadora(interaction: discord.Interaction):

    # VERIFICAR PERMISSÃO DE ADMINISTRADOR
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "❌ Você precisa ter permissão de Administrador para utilizar este comando.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title="💰 Calculadora de Robux via Plus",
        description=(
            "Calcule o valor dos seus Robux e descubra "
            "a opção mais vantajosa para o seu bolso!"
        ),
        color=COR
    )

    embed.add_field(
        name=f"{EMOJI_ROBUX_DOURADO} Robux para Reais",
        value=(
            "Informe a quantidade de Robux e descubra "
            "quanto ela representa em reais.\n"
            f"Mínimo: **{formatar_numero(MINIMO_ROBUX)} Robux.**"
        ),
        inline=False
    )

    embed.add_field(
        name=f"{EMOJI_ROBUX_BRANCO} Reais para Robux",
        value=(
            "Informe um valor em reais e descubra "
            "quantos Robux você consegue adquirir."
        ),
        inline=False
    )

    embed.set_footer(
        text="Prismatic Calculator",
        icon_url="https://cdn.discordapp.com/attachments/1567230086447636681/1570980762843353098/IMG-20261113-WA0024.jpg?ex=6b18b559&is=6b1763d9&hm=ad58904da35532da78959dc38f970d9c2132b325cbe1d66295cd6373f5d63fa1&"
    )

    await interaction.response.defer(ephemeral=True)

    canal = bot.get_channel(1580709920444129382)

    if canal is None:
        canal = await bot.fetch_channel(1580709920444129382)

    await canal.send(
        embed=embed,
        view=CalculadoraView()
    )

    await interaction.delete_original_response()

    # ENVIAR PAINEL NO CANAL DEFINIDO
    await interaction.response.defer(ephemeral=True)

    canal = bot.get_channel(1580709920444129382)

    if canal is None:
        canal = await bot.fetch_channel(1580709920444129382)

    await canal.send(
        embed=embed,
        view=CalculadoraView()
    )

    await interaction.delete_original_response()


# ==============================
# COMANDO PAINEL SUPORTE
# ==============================

@bot.tree.command(
    name="painel_suporte",
    description="Envia o painel de suporte de tickets no canal configurado"
)
@app_commands.default_permissions(administrator=True)
async def painel_suporte(interaction: discord.Interaction):
    if interaction.guild is None:
        await interaction.response.send_message(
            "Este comando só pode ser usado em um servidor.",
            ephemeral=True
        )
        return

    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "❌ Você precisa ter permissão de Administrador para utilizar este comando.",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)
    _, resposta = await enviar_painel_suporte(interaction.guild)
    await interaction.followup.send(resposta, ephemeral=True)


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or not message.guild:
        return

    if message.content.strip().lower() in ("painel suporte", "!painel suporte"):
        if not message.author.guild_permissions.administrator:
            await message.reply(
                "❌ Você precisa ter permissão de Administrador para utilizar este comando.",
                mention_author=False
            )
            return

        _, resposta = await enviar_painel_suporte(message.guild)
        await message.reply(resposta, mention_author=False)

    await bot.process_commands(message)


# ==============================
# BOT ONLINE
# ==============================

@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")
    print("Calculadora e sistema de suporte prontos para uso!")


# ==============================
# EXECUTAR
# ==============================

async def main():
    async with bot:
        await bot.start(TOKEN)


asyncio.run(main())

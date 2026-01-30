import discord
from discord.ext import commands
import json
import os
from datetime import datetime
from config import *

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=".", intents=intents)

# ================= UTILIDADES =================

def load(path):
    with open(path, "r") as f:
        return json.load(f)

def save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def tem_permissao(interaction: discord.Interaction):
    return any(role.id == CARGO_AUTORIZADO_ID for role in interaction.user.roles)

async def enviar_log(bot, mensagem: str):
    canal = bot.get_channel(CANAL_LOGS_ID)
    if canal:
        await canal.send(mensagem)

def agora():
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")

def calcular_producao_drogas(arvore, meta, papoula, pasta):
    producao = {
        "maconha": arvore * 5,
        "meta": meta * 5,
        "coca": papoula * 5,
        "crack": pasta * 5
    }

    custo_zip = (arvore + meta) * 5 * ZIPLOCK
    custo_pino = papoula * 5 * PINO
    custo_bica = pasta * 5 * BICARBONATO

    custo_total = custo_zip + custo_pino + custo_bica
    total = sum(producao.values())

    return producao, custo_total, total

# ================= BOT =================

@bot.event
async def on_ready():
    print(f"✅ Bot online como {bot.user}")
    bot.add_view(MainMenu())

## ==================== COMANDO PAINEL ===================

@bot.command()
@commands.has_permissions(administrator=True)
async def painel(ctx):
    embed = discord.Embed(
        title="📊 MENU BRASÍLIA RP",
        color=0x2B2D31
    )

    embed.set_image(
        url="https://cdn.discordapp.com/attachments/1435851082952740975/1466734190958612582/content.png?ex=697dd229&is=697c80a9&hm=4698f80616d9a26ec21638f6ba26cf84e52ce3cdf4f67d1a392a827e420fc715&"
    )

    embed.set_footer(text="Sistema de Gestão BRP • Desenvolvido por JPBDev")

    await ctx.send(embed=embed, view=MainMenu())

# ================= MENU PRINCIPAL =================

class MainMenu(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="🔫 Armas",
        style=discord.ButtonStyle.primary,
        custom_id="menu_armas"
    )
    async def armas(self, interaction, button):
        await interaction.response.send_message(
            embed=discord.Embed(
                title="🔫 Módulo de Armas",
                description="Produção, vendas e estoque",
                color=0x5865F2
            ),
            view=ArmasMenu(),
            ephemeral=True
        )

    @discord.ui.button(
        label="💊 Drogas",
        style=discord.ButtonStyle.primary,
        custom_id="menu_drogas"
    )
    async def drogas(self, interaction, button):
        await interaction.response.send_message(
            embed=discord.Embed(
                title="💊 Módulo de Drogas",
                description="Produção, vendas e estoque",
                color=0x57F287
            ),
            view=DrogasMenu(),
            ephemeral=True
        )

    @discord.ui.button(
        label="🧼 Lavagem",
        style=discord.ButtonStyle.secondary,
        custom_id="menu_lavagem"
    )
    async def lavagem(self, interaction, button):
        await interaction.response.send_message(
            embed=discord.Embed(
                title="🧼 Lavagem",
                description="Conversão de dinheiro",
                color=0xFEE75C
            ),
            view=LavagemMenu(),
            ephemeral=True
        )

    @discord.ui.button(
    label="📈 Resumo Geral",
    style=discord.ButtonStyle.success,
    custom_id="menu_resumo"
)
    async def resumo(self, interaction, button):
        armas = load("storage/armas.json")
        drogas = load("storage/drogas.json")
        lavagem = load("storage/lavagem.json")

        embed = discord.Embed(
            title="📊 RESUMO GERAL — DEVs GANG",
            color=0x1E1F22
    )

    # ===== ARMAS =====
        embed.add_field(
            name="🔫 ARMAS — ESTOQUE",
            value=(
                f"**Glock:** {armas['glocks']} | Muni: {armas['muni_glock']}\n"
                f"**SMG:** {armas['smg']} | Muni: {armas['muni_smg']}\n"
                f"**Parafal:** {armas['parafal']} | Muni: {armas['muni_parafal']}\n"
                f"**Coletes:** {armas['coletes']}"
        ),
        inline=False
    )

        embed.add_field(
           name="💰 ARMAS — CAIXA",
           value=(
               f"**Koch:** ${armas['caixa_koch']}\n"
               f"**Dupla:** ${armas['caixa_dupla']}\n"
               f"**Vendas PVP:** ${armas['caixa_dupla_pvp']}"
        ),
        inline=False
    )

    # ===== DROGAS =====
        custo_total_drogas = drogas["custo_drops"] + drogas["custo_insumos"]

        embed.add_field(
            name="💊 DROGAS — PRODUÇÃO",
            value=(
               f"**Produzido:** {drogas['total_produzido']}\n"
               f"**Vendido:** {drogas['total_vendido']}\n"
               f"**Estoque:** {drogas['estoque']}"
        ),
        inline=False
    )
        
        embed.add_field(
            name="💸 DROGAS — FINANCEIRO",
            value=(
                f"**Dinheiro Sujo:** ${drogas['dinheiro_sujo']}\n\n"
                f"**Gasto Drops:** ${drogas['custo_drops']}\n"
                f"**Gasto Insumos:** ${drogas['custo_insumos']}\n"
                f"**Custo Total:** ${custo_total_drogas}\n\n"
                f"**Lucro Bruto:** ${drogas['lucro_bruto']}\n"
                f"**Lucro Líquido:** ${drogas['lucro_liquido']}"
        ),
        inline=False
    )

    # ===== LAVAGEM =====
        embed.add_field(
            name="🧼 LAVAGEM",
            value=(
                f"**Sujo em lavagem:** ${lavagem['dinheiro_sujo']}\n"
                f"**Total limpo:** ${lavagem['dinheiro_limpo']}"
        ),
        inline=False
    )

        embed.set_footer(text="JPBDev • Brasilia RP • Resumo Geral")
        await interaction.response.send_message(embed=embed, ephemeral=True)

# ================= ARMAS =================

class ArmasMenu(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    # ===== PRODUÇÃO =====
    @discord.ui.button(label="📦 Produção Armas", style=discord.ButtonStyle.success, row=0)
    async def prod_armas(self, interaction, button):
        await interaction.response.send_modal(ArmasProducaoModal())

    @discord.ui.button(label="🔫 Produção Munição", style=discord.ButtonStyle.secondary, row=0)
    async def prod_muni(self, interaction, button):
        await interaction.response.send_modal(ArmasMunicaoModal())

    # ===== VENDAS =====
    @discord.ui.button(label="💰 Venda Glock", style=discord.ButtonStyle.primary, row=1)
    async def venda_glock(self, interaction, button):
        await interaction.response.send_modal(VendaGlockModal())

    @discord.ui.button(label="💰 Venda SMG", style=discord.ButtonStyle.primary, row=1)
    async def venda_smg(self, interaction, button):
        await interaction.response.send_modal(VendaSMGModal())

    @discord.ui.button(label="💰 Venda Parafal", style=discord.ButtonStyle.primary, row=2)
    async def venda_parafal(self, interaction, button):
        await interaction.response.send_modal(VendaParafalModal())

    # ===== AJUSTES =====
    @discord.ui.button(label="➖ Remover do Estoque", style=discord.ButtonStyle.secondary, row=3)
    async def remover(self, interaction, button):
        await interaction.response.send_modal(RemoverArmasModal())

    @discord.ui.button(label="💣 Venda PVP", style=discord.ButtonStyle.danger, row=3)
    async def pvp(self, interaction, button):
        await interaction.response.send_modal(VendaPVPModal())

# Remover Armas Modal

class RemoverArmasModal(discord.ui.Modal, title="Remover Armas do Estoque"):
    glock = discord.ui.TextInput(label="Glocks", default="0")
    muni_glock = discord.ui.TextInput(label="Muni Glock", default="0")

    smg = discord.ui.TextInput(label="SMGs", default="0")
    muni_smg = discord.ui.TextInput(label="Munição SMG", default="0")

    parafal = discord.ui.TextInput(label="Parafal", default="0")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)

        dados = load("storage/armas.json")

        g = int(self.glock.value)
        mg = int(self.muni_glock.value)
        s = int(self.smg.value)
        ms = int(self.muni_smg.value)
        p = int(self.parafal.value)

        # valida estoque
        if (
            g > dados["glocks"] or mg > dados["muni_glock"] or
            s > dados["smg"] or ms > dados["muni_smg"] or
            p > dados["parafal"]
        ):
            return await interaction.response.send_message(
                "❌ Estoque insuficiente para remover.",
                ephemeral=True
            )

        # remove do estoque
        dados["glocks"] -= g
        dados["muni_glock"] -= mg
        dados["smg"] -= s
        dados["muni_smg"] -= ms
        dados["parafal"] -= p

        save("storage/armas.json", dados)

        await enviar_log(
            interaction.client,
            f"[ARMAS | REMOÇÃO]\n"
            f"Usuário: {interaction.user}\n"
            f"Glock: -{g}\n"
            f"Muni Glock: -{mg}\n"
            f"SMG: -{s}\n"
            f"Muni SMG: -{ms}\n"
            f"Parafal: -{p}\n"
            f"{agora()}"
        )

        await interaction.response.send_message(
            "➖ **Estoque ajustado com sucesso**",
            ephemeral=True
        )

#Modal de Munição

class ArmasMunicaoModal(discord.ui.Modal, title="Produção de Munições"):
    muni_glock = discord.ui.TextInput(label="Munição Glock (pacotes)", default="0")
    muni_smg = discord.ui.TextInput(label="Munição SMG (pacotes)", default="0")
    muni_parafal = discord.ui.TextInput(label="Munição Parafal (pacotes)", default="0")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)

        dados = load("storage/armas.json")

        dados["muni_glock"] += int(self.muni_glock.value)
        dados["muni_smg"] += int(self.muni_smg.value)
        dados["muni_parafal"] += int(self.muni_parafal.value)

        save("storage/armas.json", dados)

        await enviar_log(
            interaction.client,
            f"[ARMAS | PRODUÇÃO MUNIÇÃO]\n"
            f"Usuário: {interaction.user}\n"
            f"Muni Glock: +{self.muni_glock.value}\n"
            f"Muni SMG: +{self.muni_smg.value}\n"
            f"Muni Parafal: +{self.muni_parafal.value}\n"
            f"{agora()}"
        )

        await interaction.response.send_message(
            "✅ Produção de munições registrada.",
            ephemeral=True
        )

# Produção de armas

class ArmasProducaoModal(discord.ui.Modal, title="Produção de Armas"):
    glocks = discord.ui.TextInput(label="Glocks produzidas", default="0")
    smg = discord.ui.TextInput(label="SMGs produzidas", default="0")
    parafal = discord.ui.TextInput(label="Parafal produzidas", default="0")
    coletes = discord.ui.TextInput(label="Coletes produzidos", default="0")

    async def on_submit(self, interaction: discord.Interaction):
        if not tem_permissao(interaction):
            await interaction.response.send_message("❌ Sem permissão", ephemeral=True)
            return

        dados = load("storage/armas.json")

        dados["glocks"] += int(self.glocks.value)
        dados["smg"] += int(self.smg.value)
        dados["parafal"] += int(self.parafal.value)
        dados["coletes"] += int(self.coletes.value)

        save("storage/armas.json", dados)

        await enviar_log(
            interaction.client,
            f"[ARMAS | PRODUÇÃO]\n"
            f"Usuário: {interaction.user}\n"
            f"Glock: +{self.glocks.value}\n"
            f"SMG: +{self.smg.value}\n"
            f"Parafal: +{self.parafal.value}\n"
            f"Coletes: +{self.coletes.value}\n"
            f"{agora()}"
        )

        await interaction.response.send_message(
            "✅ Produção registrada com sucesso.",
            ephemeral=True
        )

# Modal de Venda de Armas

class VendaGlockModal(discord.ui.Modal, title="Venda Glock"):
    glock = discord.ui.TextInput(label="Glocks", default="0")
    muni = discord.ui.TextInput(label="Munição Glock", default="0")
    colete = discord.ui.TextInput(label="Coletes", default="0")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)

        dados = load("storage/armas.json")

        g = int(self.glock.value)
        m = int(self.muni.value)
        c = int(self.colete.value)

        if g > dados["glocks"] or m > dados["muni_glock"] or c > dados["coletes"]:
            return await interaction.response.send_message("❌ Estoque insuficiente.", ephemeral=True)

        total = g * PRECO_GLOCK + m * PRECO_MUNI_GLOCK + c * PRECO_COLETE
        parte_dupla = m * PRECO_MUNI_GLOCK + c * PRECO_COLETE
        parte_koch = total - parte_dupla

        dados["glocks"] -= g
        dados["muni_glock"] -= m
        dados["coletes"] -= c
        dados["caixa_dupla"] += parte_dupla
        dados["caixa_koch"] += parte_koch

        save("storage/armas.json", dados)

        await enviar_log(
            interaction.client,
            f"[VENDA GLOCK]\nUsuário: {interaction.user}\n"
            f"Glocks: {g}\nMuni: {m}\nColete: {c}\n"
            f"Total: ${total}\nDupla: ${parte_dupla}\nKoch: ${parte_koch}\n{agora()}"
        )

        await interaction.response.send_message(
            f"💰 **VENDA GLOCK REGISTRADA**\nTotal: ${total}",
            ephemeral=True
        )

class VendaSMGModal(discord.ui.Modal, title="Venda SMG"):
    smg = discord.ui.TextInput(label="SMGs", default="0")
    muni = discord.ui.TextInput(label="Munição SMG", default="0")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)

        dados = load("storage/armas.json")

        s = int(self.smg.value)
        m = int(self.muni.value)

        if s > dados["smg"] or m > dados["muni_smg"]:
            return await interaction.response.send_message("❌ Estoque insuficiente.", ephemeral=True)

        total = s * PRECO_SMG + m * PRECO_MUNI_SMG
        parte_dupla = m * PRECO_MUNI_SMG
        parte_koch = total - parte_dupla

        dados["smg"] -= s
        dados["muni_smg"] -= m
        dados["caixa_dupla"] += parte_dupla
        dados["caixa_koch"] += parte_koch

        save("storage/armas.json", dados)

        await enviar_log(
            interaction.client,
            f"[VENDA SMG]\nUsuário: {interaction.user}\n"
            f"SMG: {s}\nMuni: {m}\n"
            f"Total: ${total}\nDupla: ${parte_dupla}\nKoch: ${parte_koch}\n{agora()}"
        )

        await interaction.response.send_message(
            f"💰 **VENDA SMG REGISTRADA**\nTotal: ${total}",
            ephemeral=True
        )

class VendaParafalModal(discord.ui.Modal, title="Venda Parafal"):
    parafal = discord.ui.TextInput(label="Parafal", default="0")
    muni = discord.ui.TextInput(label="Munição Parafal", default="0")
    colete = discord.ui.TextInput(label="Coletes", default="0")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)

        dados = load("storage/armas.json")

        p = int(self.parafal.value)
        m = int(self.muni.value)
        c = int(self.colete.value)

        if p > dados["parafal"] or m > dados["muni_parafal"] or c > dados["coletes"]:
            return await interaction.response.send_message("❌ Estoque insuficiente.", ephemeral=True)

        total = p * PRECO_PARAFAL + m * PRECO_MUNI_PARAFAL + c * PRECO_COLETE
        parte_dupla = m * PRECO_MUNI_PARAFAL + c * PRECO_COLETE
        parte_koch = total - parte_dupla

        dados["parafal"] -= p
        dados["muni_parafal"] -= m
        dados["coletes"] -= c
        dados["caixa_dupla"] += parte_dupla
        dados["caixa_koch"] += parte_koch

        save("storage/armas.json", dados)

        await enviar_log(
            interaction.client,
            f"[VENDA PARAFAL]\nUsuário: {interaction.user}\n"
            f"Parafal: {p}\nMuni: {m}\nColete: {c}\n"
            f"Total: ${total}\nDupla: ${parte_dupla}\nKoch: ${parte_koch}\n{agora()}"
        )

        await interaction.response.send_message(
            f"💰 **VENDA PARAFAL REGISTRADA**\nTotal: ${total}",
            ephemeral=True
        )

class VendaPVPModal(discord.ui.Modal, title="Venda PVP"):
    valor = discord.ui.TextInput(label="Valor")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)

        dados = load("storage/armas.json")
        v = int(self.valor.value)
        dados["caixa_dupla_pvp"] += v
        save("storage/armas.json", dados)

        await enviar_log(bot, f"[ARMAS PVP]\nUsuário: {interaction.user}\nValor: ${v}\nData: {agora()}")
        await interaction.response.send_message("💣 Venda PVP registrada", ephemeral=True)

# ================= DROGAS =================

class DrogasMenu(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🧮 Insumos", style=discord.ButtonStyle.secondary)
    async def insumos(self, interaction, button):
        await interaction.response.send_modal(DrogasInsumosModal())

    @discord.ui.button(label="📦 Produção", style=discord.ButtonStyle.success)
    async def prod(self, interaction, button):
        await interaction.response.send_modal(DrogasProducaoModal())

    @discord.ui.button(label="💰 Venda", style=discord.ButtonStyle.primary)
    async def venda(self, interaction, button):
        await interaction.response.send_modal(DrogasVendaModal())

class DrogasProducaoModal(discord.ui.Modal, title="Produção de Drogas"):
    arvore = discord.ui.TextInput(label="Árvore")
    meta = discord.ui.TextInput(label="Meta")
    papoula = discord.ui.TextInput(label="Papoula")
    pasta = discord.ui.TextInput(label="Pasta")
    drops = discord.ui.TextInput(label="Custo Drops")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)
        
        dados = load("storage/drogas.json")
        
        arv = int(self.arvore.value)
        met = int(self.meta.value)
        pap = int(self.papoula.value)
        pas = int(self.pasta.value)
        drops = int(self.drops.value)
        
        total_produzido = (arv + met + pap + pas) * 5
        custo_insumos = ((arv + met) * 5 * ZIPLOCK) + (pap * 5 * PINO) + (pas * 5 * BICARBONATO)

    # acumula produção e estoque
        dados["total_produzido"] += total_produzido
        dados["estoque"] += total_produzido

    # acumula custos
        dados["custo_drops"] += drops
        dados["custo_insumos"] += custo_insumos

        save("storage/drogas.json", dados)
    
        await enviar_log(
          interaction.client,
          f"[DROGAS | PRODUÇÃO]\n"
          f"Usuário: {interaction.user}\n"
          f"Produzido: {total_produzido}\n"
          f"Custo insumos: ${custo_insumos}\n"
          f"Custo drops: ${drops}\n"
          f"{agora()}"
    )
    
        await interaction.response.send_message(
          f"✅ **Produção registrada**\n\n"
          f"📦 Produzido agora: {total_produzido}\n"
          f"📦 Estoque atual: {dados['estoque']}",
          ephemeral=True
    )

class DrogasVendaModal(discord.ui.Modal, title="Venda de Drogas"):
    quantidade = discord.ui.TextInput(label="Quantidade vendida")
    sujo = discord.ui.TextInput(label="Dinheiro sujo recebido")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)

        dados = load("storage/drogas.json")

        qtd_vendida = int(self.quantidade.value)
        dinheiro_sujo = int(self.sujo.value)

        if qtd_vendida > dados["estoque"]:
            return await interaction.response.send_message(
                f"❌ Estoque insuficiente.\nDisponível: {dados['estoque']}",
                ephemeral=True
            )

        # custo médio por unidade
        custo_total = dados["custo_drops"] + dados["custo_insumos"]
        custo_unitario = custo_total / dados["total_produzido"]
        custo_venda = int(custo_unitario * qtd_vendida)

        lucro_bruto = dinheiro_sujo - custo_venda
        dinheiro_limpo = int(dinheiro_sujo * (1 - DESCONTO_TOTAL))
        lucro_liquido = dinheiro_limpo - custo_venda

        # atualiza estoque e vendas
        dados["total_vendido"] += qtd_vendida
        dados["estoque"] -= qtd_vendida

        # acumula resultados
        dados["dinheiro_sujo"] += dinheiro_sujo
        dados["lucro_bruto"] += lucro_bruto
        dados["lucro_liquido"] += lucro_liquido

        save("storage/drogas.json", dados)

        await enviar_log(
            interaction.client,
            f"[DROGAS | VENDA]\n"
            f"Usuário: {interaction.user}\n"
            f"Qtd vendida: {qtd_vendida}\n"
            f"Sujo: ${dinheiro_sujo}\n"
            f"Custo venda: ${custo_venda}\n"
            f"Lucro líquido: ${lucro_liquido}\n"
            f"{agora()}"
        )

        await interaction.response.send_message(
            f"💰 **VENDA REGISTRADA**\n\n"
            f"📦 Vendido: {qtd_vendida}\n"
            f"📦 Estoque restante: {dados['estoque']}\n\n"
            f"💸 Dinheiro sujo: ${dinheiro_sujo}\n"
            f"🧾 Custo da venda: ${custo_venda}\n"
            f"📈 Lucro bruto: ${lucro_bruto}\n"
            f"🏆 Lucro líquido: ${lucro_liquido}",
            ephemeral=True
        )

class DrogasInsumosModal(discord.ui.Modal, title="Calculadora de Insumos"):
    arvore = discord.ui.TextInput(label="Árvores de maconha", default="0")
    meta = discord.ui.TextInput(label="Metanfetamina", default="0")
    papoula = discord.ui.TextInput(label="Papoula", default="0")
    pasta = discord.ui.TextInput(label="Pasta de crack", default="0")

    async def on_submit(self, interaction: discord.Interaction):
        arv = int(self.arvore.value)
        met = int(self.meta.value)
        pap = int(self.papoula.value)
        pas = int(self.pasta.value)

        # Insumos
        ziplocks = (arv + met) * 5
        pinos = pap * 5
        bicarbonato = pas * 5

        custo_zip = ziplocks * ZIPLOCK
        custo_pino = pinos * PINO
        custo_bica = bicarbonato * BICARBONATO

        custo_total = custo_zip + custo_pino + custo_bica

        # Produção
        produzido = (arv + met + pap + pas) * 5

        await interaction.response.send_message(
            f"🧮 **CALCULADORA DE INSUMOS**\n\n"
            f"📦 **Insumos necessários:**\n"
            f"• Ziplock: {ziplocks} ($ {custo_zip})\n"
            f"• Pino: {pinos} ($ {custo_pino})\n"
            f"• Bicarbonato: {bicarbonato} ($ {custo_bica})\n\n"
            f"💸 **Custo total:** $ {custo_total}\n\n"
            f"📊 **Produção estimada:** {produzido} unidades",
            ephemeral=True
        )

# ================= LAVAGEM =================

class LavagemMenu(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="💸 Lavar", style=discord.ButtonStyle.primary)
    async def lavar(self, interaction, button):
        await interaction.response.send_modal(LavagemModal())

class LavagemModal(discord.ui.Modal, title="Lavagem"):
    valor = discord.ui.TextInput(label="Valor Sujo")

    async def on_submit(self, interaction):
        if not tem_permissao(interaction):
            return await interaction.response.send_message("❌ Sem permissão", ephemeral=True)

        dados = load("storage/lavagem.json")
        v = int(self.valor.value)
        desconto = int(v * DESCONTO_TOTAL)
        limpo = v - desconto

        dados["dinheiro_sujo"] -= v
        dados["dinheiro_limpo"] += limpo
        save("storage/lavagem.json", dados)

        await enviar_log(bot, f"[LAVAGEM]\nUsuário: {interaction.user}\nValor: ${v}\nData: {agora()}")
        await interaction.response.send_message("🧼 Lavagem concluída", ephemeral=True)

bot.run("MTQ2NjcxMDc4MDA1NjQzNjc4Ng.Gc19UE.uZE8_3n-zuVsJJUXgVe6nw51NgCNIw92T2hJKo")
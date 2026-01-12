import os
import discord
from discord import app_commands, ui
from flask import Flask
from threading import Thread

# --- 1. GIỮ ONLINE 24/7 ---
app = Flask('')
@app.route('/')
def home(): return "Ticket & Help System is Online!"
def run(): app.run(host='0.0.0.0', port=10000)
def keep_alive(): Thread(target=run).start()

# --- 2. GIAO DIỆN TICKET ---
class CloseTicketView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Đóng Ticket", style=discord.ButtonStyle.red, custom_id="close_t", emoji="🔒")
    async def close_button(self, interaction: discord.Interaction):
        await interaction.response.send_message("🔒 Ticket này sẽ được xóa sau vài giây...")
        await interaction.channel.delete()

class TicketView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Mở Ticket", style=discord.ButtonStyle.green, custom_id="open_t", emoji="📩")
    async def open_button(self, interaction: discord.Interaction):
        guild = interaction.guild
        user = interaction.user
        channel_name = f"ticket-{user.name}".lower().replace(" ", "-")
        
        existing_channel = discord.utils.get(guild.channels, name=channel_name)
        if existing_channel:
            return await interaction.response.send_message(f"Bạn đã có ticket tại {existing_channel.mention}!", ephemeral=True)

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }

        channel = await guild.create_text_channel(name=channel_name, overwrites=overwrites)
        embed = discord.Embed(
            title="🎫 Ticket Hỗ Trợ",
            description=f"Chào {user.mention}, vui lòng mô tả vấn đề của bạn.\nAdmin sẽ phản hồi sớm nhất có thể.",
            color=0x2ECC71
        )
        await channel.send(embed=embed, view=CloseTicketView())
        await interaction.response.send_message(f"✅ Đã tạo ticket tại {channel.mention}", ephemeral=True)

# --- 3. CẤU TRÚC BOT ---
class SupportBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        self.add_view(TicketView())
        self.add_view(CloseTicketView())
        await self.tree.sync()

bot = SupportBot()

# --- 4. CÁC LỆNH SLASH ---

# LỆNH HELP (Dành cho tất cả mọi người)
@bot.tree.command(name="help", description="Xem danh sách lệnh và hướng dẫn sử dụng bot")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📖 Danh Sách Lệnh & Hướng Dẫn",
        description="Chào mừng bạn đến với hệ thống hỗ trợ của Lucifero!",
        color=0x3498DB
    )
    
    # Mục lệnh người dùng
    embed.add_field(
        name="👤 Người dùng",
        value="`/help`: Hiển thị bảng hướng dẫn này.",
        inline=False
    )
    
    # Mục lệnh Admin
    embed.add_field(
        name="🛠️ Quản trị viên (Admin)",
        value="`/setup_ticket`: Tạo bảng điều khiển để người dùng mở Ticket hỗ trợ.",
        inline=False
    )
    
    # Hướng dẫn Ticket
    embed.add_field(
        name="🎫 Cách mở Ticket",
        value="Tìm kênh hỗ trợ và nhấn vào nút **Mở Ticket**. Một kênh chat riêng tư sẽ được tạo ra giữa bạn và Admin.",
        inline=False
    )
    
    embed.set_footer(text="Support System • 2026")
    embed.set_thumbnail(url=bot.user.display_avatar.url)
    
    await interaction.response.send_message(embed=embed)

# LỆNH SETUP TICKET (Chỉ Admin)
@bot.tree.command(name="setup_ticket", description="Gửi bảng điều khiển Ticket (Admin)")
@app_commands.checks.has_permissions(administrator=True)
async def setup_ticket(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📩 Trung Tâm Hỗ Trợ",
        description="Nhấn nút bên dưới để mở kênh hỗ trợ riêng tư với đội ngũ Admin.",
        color=0x3498DB
    )
    await interaction.channel.send(embed=embed, view=TicketView())
    await interaction.response.send_message("✅ Bảng Ticket đã được tạo!", ephemeral=True)

# --- 5. CHẠY BOT ---
if __name__ == "__main__":
    keep_alive()
    token = os.getenv('TOKEN')
    if token:
        bot.run(token)
    else:
        print("❌ Thiếu TOKEN!")

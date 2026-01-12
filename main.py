import os
import discord
from discord import app_commands, ui
from flask import Flask
from threading import Thread

# --- 1. GIỮ ONLINE 24/7 (Kết nối với UptimeRobot nếu cần) ---
app = Flask('')
@app.route('/')
def home(): return "Ticket & Help System is Online!"
def run(): app.run(host='0.0.0.0', port=10000)
def keep_alive(): Thread(target=run).start()

# --- 2. GIAO DIỆN NÚT BẤM TICKET (Đã sửa lỗi tham số) ---

# Nút Đóng Ticket
class CloseTicketView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Đóng Ticket", style=discord.ButtonStyle.red, custom_id="close_t", emoji="🔒")
    async def close_button(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message("🔒 Ticket này sẽ được xóa sau vài giây...")
        await interaction.channel.delete()

# Nút Mở Ticket
class TicketView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Mở Ticket", style=discord.ButtonStyle.green, custom_id="open_t", emoji="📩")
    async def open_button(self, interaction: discord.Interaction, button: ui.Button):
        guild = interaction.guild
        user = interaction.user
        
        # Tạo tên kênh từ tên người dùng
        clean_name = "".join(c for c in user.name if c.isalnum() or c in ('-', '_')).lower()
        channel_name = f"ticket-{clean_name}"
        
        # Kiểm tra nếu ticket đã tồn tại
        existing_channel = discord.utils.get(guild.channels, name=channel_name)
        if existing_channel:
            return await interaction.response.send_message(f"Bạn đã có một ticket tại {existing_channel.mention}!", ephemeral=True)

        # Cài đặt quyền riêng tư
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }

        # Tạo kênh mới
        channel = await guild.create_text_channel(name=channel_name, overwrites=overwrites)
        
        embed = discord.Embed(
            title="🎫 Ticket Hỗ Trợ",
            description=f"Chào {user.mention}, Admin đã sẵn sàng hỗ trợ bạn.\nHãy nhập nội dung cần trợ giúp và nhấn **Đóng Ticket** khi xong.",
            color=0x2ECC71
        )
        await channel.send(embed=embed, view=CloseTicketView())
        await interaction.response.send_message(f"✅ Đã tạo ticket tại {channel.mention}", ephemeral=True)

# --- 3. CẤU TRÚC BOT CHÍNH ---
class SupportBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.guilds = True
        intents.members = True # Cần thiết nếu muốn quản lý thành viên
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        # Giúp các nút bấm sống sót khi bot restart
        self.add_view(TicketView())
        self.add_view(CloseTicketView())
        await self.tree.sync()
        print(f"✅ Đã đăng nhập: {self.user}")

bot = SupportBot()

# --- 4. CÁC LỆNH SLASH ---

# Lệnh HELP
@bot.tree.command(name="help", description="Xem hướng dẫn sử dụng bot")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📖 Hướng Dẫn Sử Dụng Bot",
        description="Chào mừng bạn đến với hệ thống hỗ trợ!",
        color=0xFF69B4 # Màu hồng Lucifero
    )
    embed.add_field(name="👤 Cho Thành Viên", value="Tìm kênh hỗ trợ và nhấn nút **Mở Ticket** để chat riêng với Admin.", inline=False)
    embed.add_field(name="🛠️ Cho Admin", value="Sử dụng `/setup_ticket` để đặt bảng điều khiển ở bất kỳ kênh nào.", inline=False)
    embed.set_footer(text="Lucifero System • 2026")
    await interaction.response.send_message(embed=embed)

# Lệnh SETUP TICKET (Chỉ Admin)
@bot.tree.command(name="setup_ticket", description="Tạo bảng Ticket hỗ trợ (Admin)")
@app_commands.checks.has_permissions(administrator=True)
async def setup_ticket(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📩 Trung Tâm Hỗ Trợ",
        description="Nếu bạn gặp vấn đề hoặc cần báo cáo, hãy nhấn nút dưới đây để mở một kênh chat riêng với Admin.",
        color=0x3498DB
    )
    embed.set_footer(text="Hệ thống Ticket tự động")
    await interaction.channel.send(embed=embed, view=TicketView())
    await interaction.response.send_message("✅ Đã tạo bảng Ticket thành công!", ephemeral=True)

# --- 5. KHỞI CHẠY ---
if __name__ == "__main__":
    keep_alive()
    token = os.getenv('TOKEN')
    if token:
        bot.run(token)
    else:
        print("❌ LỖI: Không tìm thấy TOKEN trong biến môi trường!")


import discord
from discord.ext import commands
from discord.commands import slash_command

class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @slash_command(description="📚 Tampilkan semua command yang tersedia")
    async def bantuan(self, ctx):
        """Display all available commands with mobile-optimized interface"""
        
        embed = discord.Embed(
            title="🤖 Bot All-in-One Commands",
            description="**Semua fitur bot dengan interface yang dioptimalkan untuk mobile!**",
            color=0x00D4FF
        )

        # Music Commands
        embed.add_field(
            name="🎵 **Musik**",
            value=(
                "`/play <lagu>` - Putar musik\n"
                "`/auto_play <lagu>` - Auto-play mode\n"
                "`/queue` - Lihat antrian\n"
                "`/stop` - Stop musik\n"
                "`/remove <posisi>` - Hapus dari queue\n"
                "`/cleanup` - Bersihkan file download"
            ),
            inline=False
        )

        # Moderation Commands
        embed.add_field(
            name="🛡️ **Moderasi**",
            value=(
                "`/ban <user>` - Ban anggota\n"
                "`/kick <user>` - Kick anggota\n"
                "`/warn <user>` - Beri peringatan\n"
                "`/timeout <user>` - Timeout anggota\n"
                "`/clear <jumlah>` - Hapus pesan\n"
                "`/warnings <user>` - Lihat peringatan\n"
                "`/welcome_setup` - Set welcome message\n"
                "`/goodbye_setup` - Set goodbye message\n"
                "`/auto_role_setup` - Set auto role"
            ),
            inline=False
        )

        # Role Commands
        embed.add_field(
            name="👥 **Role Management**",
            value=(
                "`/addrole <user> <role>` - Tambah role\n"
                "`/removerole <user> <role>` - Hapus role\n"
                "`/add_reaction_role` - Setup reaction role\n"
                "`/remove_reaction_role` - Hapus reaction role\n"
                "`/list_reaction_roles` - List reaction roles"
            ),
            inline=False
        )

        # Search Commands
        embed.add_field(
            name="🔍 **Pencarian**",
            value="`/search <query>` - Cari di Google",
            inline=False
        )

        # General Commands
        embed.add_field(
            name="⚙️ **Umum**",
            value=(
                "`/bantuan` - Tampilkan menu ini\n"
                "`/ping` - Cek latency bot"
            ),
            inline=False
        )

        embed.add_field(
            name="📱 **Mobile Features**",
            value=(
                "✅ Tombol interaktif\n"
                "✅ Menu dropdown\n"
                "✅ Layout responsif\n"
                "✅ Touch-friendly interface"
            ),
            inline=False
        )

        embed.set_footer(
            text="🚀 Bot ini dioptimalkan untuk mobile • Semua fitur tersedia",
            icon_url=ctx.bot.user.avatar.url if ctx.bot.user.avatar else None
        )
        embed.set_thumbnail(url=self.bot.user.avatar.url if self.bot.user.avatar else None)

        await ctx.respond(embed=embed)

def setup(bot):
    bot.add_cog(Help(bot))
    print("✅ Help cog loaded successfully")

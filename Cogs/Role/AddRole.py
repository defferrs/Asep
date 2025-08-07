
import discord
from discord.ext import commands
from discord.commands import slash_command, Option

class AddRole(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @slash_command(description="👥 Tambahkan role ke anggota")
    async def addrole(self, ctx, member: discord.Member, role: discord.Role):
        """Tambahkan role ke anggota"""
        
        # Check permissions
        if not ctx.author.guild_permissions.manage_roles:
            embed = discord.Embed(
                title="❌ Akses Ditolak",
                description="Anda tidak memiliki izin untuk mengelola role!",
                color=0xFF0000
            )
            await ctx.respond(embed=embed, ephemeral=True)
            return
        
        # Check if bot can manage the role
        if role >= ctx.guild.me.top_role:
            embed = discord.Embed(
                title="❌ Role Terlalu Tinggi",
                description="Saya tidak dapat memberikan role yang lebih tinggi dari role saya!",
                color=0xFF0000
            )
            await ctx.respond(embed=embed, ephemeral=True)
            return
        
        # Check if user already has the role
        if role in member.roles:
            embed = discord.Embed(
                title="❌ Role Sudah Ada",
                description=f"**{member.display_name}** sudah memiliki role **{role.name}**!",
                color=0xFFA500
            )
            await ctx.respond(embed=embed, ephemeral=True)
            return
        
        try:
            # Add the role
            await member.add_roles(role, reason=f"Role added by {ctx.author}")
            
            embed = discord.Embed(
                title="✅ Role Berhasil Ditambahkan",
                description=f"Role **{role.name}** telah ditambahkan ke **{member.display_name}**",
                color=0x00FF00
            )
            embed.add_field(name="👤 Member", value=member.mention, inline=True)
            embed.add_field(name="🎭 Role", value=role.mention, inline=True)
            embed.add_field(name="🛡️ Moderator", value=ctx.author.mention, inline=True)
            embed.set_footer(text=f"Member ID: {member.id} • Role ID: {role.id}")
            
            await ctx.respond(embed=embed)
            
        except discord.Forbidden:
            embed = discord.Embed(
                title="❌ Akses Ditolak",
                description="Saya tidak memiliki izin untuk memberikan role ini!",
                color=0xFF0000
            )
            await ctx.respond(embed=embed, ephemeral=True)
            
        except Exception as e:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Terjadi kesalahan: {str(e)}",
                color=0xFF0000
            )
            await ctx.respond(embed=embed, ephemeral=True)

def setup(bot):
    bot.add_cog(AddRole(bot))
    print("✅ AddRole cog loaded successfully")

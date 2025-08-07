import discord
from discord.ext import commands
from discord.commands import slash_command, Option
import os
import json
import asyncio

class ReactionRole(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.reaction_roles = {}
        self.load_reaction_roles()
        self.bot.loop.create_task(self.check_reaction_roles())

    def load_reaction_roles(self):
        """Load reaction roles from file"""
        try:
            file_path = "Cogs/Role/RoleData/reaction_roles.json"
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    content = f.read().strip()
                    if content:
                        self.reaction_roles = json.loads(content)
                    else:
                        self.reaction_roles = {}
                print("Reaction roles loaded")
            else:
                # Create directory if it doesn't exist
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                self.reaction_roles = {}
                print("Reaction roles file created")
        except Exception as e:
            print(f"Error loading reaction roles: {e}")
            self.reaction_roles = {}

    def save_reaction_roles(self):
        """Save reaction roles to file"""
        try:
            file_path = "Cogs/Role/RoleData/reaction_roles.json"
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w') as f:
                json.dump(self.reaction_roles, f, indent=2)
            print("Reaction roles saved")
        except Exception as e:
            print(f"Error saving reaction roles: {e}")

    async def check_reaction_roles(self):
        """Background task to check and assign reaction roles"""
        await self.bot.wait_until_ready()
        await asyncio.sleep(10)  # Initial delay

        while not self.bot.is_closed():
            try:
                for guild_id_str, roles in self.reaction_roles.items():
                    guild_id = int(guild_id_str)
                    for role_id_str, message_data in roles.items():
                        try:
                            role_id = int(role_id_str)
                            guild = self.bot.get_guild(guild_id)
                            if guild:
                                role = guild.get_role(role_id)
                                if role and len(message_data) >= 3:
                                    channel_id, message_id, emoji = message_data[0], message_data[1], message_data[2]
                                    channel = guild.get_channel(channel_id)
                                    if channel:
                                        try:
                                            message = await channel.fetch_message(message_id)
                                            if message:
                                                for reaction in message.reactions:
                                                    if str(reaction.emoji) == emoji:
                                                        async for user in reaction.users():
                                                            if user != self.bot.user and role not in user.roles:
                                                                try:
                                                                    await user.add_roles(role)
                                                                    print(f"Added role {role.name} to {user.name}")
                                                                except discord.Forbidden:
                                                                    print(f"No permission to add role {role.name}")
                                                                except discord.HTTPException as e:
                                                                    print(f"Failed to add role: {e}")
                                        except discord.NotFound:
                                            print(f"Message {message_id} not found")
                                        except discord.Forbidden:
                                            print(f"No permission to fetch message {message_id}")
                        except Exception as e:
                            print(f"Error processing role {role_id_str}: {e}")
                            continue

                # Wait 30 seconds before next check
                await asyncio.sleep(30)

            except Exception as e:
                print(f"Error in reaction role checker: {e}")
                await asyncio.sleep(60)  # Wait longer on error

    @slash_command(description="Menambahkan reaction role ke pesan terbaru di channel.")
    async def add_reaction_role(self, ctx, role: discord.Role, channel: discord.TextChannel, emoji: str):
        """Menambahkan reaction role ke pesan terbaru di channel.

        Args:
            ctx (commands.Context): Konteks perintah.
            role (discord.Role): Role yang akan diberikan.
            channel (discord.TextChannel): Channel tempat pesan berada.
            emoji (str): Emoji yang akan digunakan sebagai reaction.
        """
        if ctx.author.guild_permissions.manage_roles:
            try:
                # Get the latest message from the channel
                async for message in channel.history(limit=1):
                    latest_message = message
                    break
                else:
                    await ctx.respond(f"Tidak ada pesan ditemukan di {channel.name}", ephemeral=True)
                    return

                guild_id_str = str(ctx.guild.id)
                role_id_str = str(role.id)

                if guild_id_str not in self.reaction_roles:
                    self.reaction_roles[guild_id_str] = {}
                self.reaction_roles[guild_id_str][role_id_str] = [channel.id, latest_message.id, emoji]

                # Save immediately
                self.save_reaction_roles()

                # Add the reaction to the message
                await latest_message.add_reaction(emoji)

                await ctx.respond(f"Berhasil menambahkan reaction role {role.name} ke pesan terbaru di {channel.name} dengan emoji {emoji}", ephemeral=True)
                print(f"Added reaction role {role.name} to message {latest_message.id} in channel {channel.name} with emoji {emoji}")
            except Exception as e:
                await ctx.respond(f"Error setting up reaction role: {str(e)}", ephemeral=True)
                print(f"Error in add_reaction_role: {e}")
        else:
            await ctx.respond("🚫 Anda tidak memiliki izin untuk mengelola role.", ephemeral=True)

    @slash_command(description="Menghapus reaction role dari role tertentu.")
    async def remove_reaction_role(self, ctx, role: discord.Role):
        """Menghapus reaction role dari role tertentu.

        Args:
            ctx (commands.Context): Konteks perintah.
            role (discord.Role): Role yang akan dihapus reaction rolenya.
        """
        if ctx.author.guild_permissions.manage_roles:
            guild_id_str = str(ctx.guild.id)
            role_id_str = str(role.id)

            if guild_id_str in self.reaction_roles:
                if role_id_str in self.reaction_roles[guild_id_str]:
                    del self.reaction_roles[guild_id_str][role_id_str]
                    self.save_reaction_roles()
                    await ctx.respond(f"Berhasil menghapus reaction role {role.name}", ephemeral=True)
                    print(f"Removed reaction role {role.name}")
                else:
                    await ctx.respond(f"Reaction role {role.name} tidak ditemukan", ephemeral=True)
            else:
                await ctx.respond("Tidak ada reaction role ditemukan untuk guild ini", ephemeral=True)
        else:
            await ctx.respond("🚫 Anda tidak memiliki izin untuk mengelola role.", ephemeral=True)

    @slash_command(description="Menampilkan daftar reaction role yang ada di guild ini.")
    async def list_reaction_roles(self, ctx):
        """Menampilkan daftar reaction role yang ada di guild ini."""
        if ctx.author.guild_permissions.manage_roles:
            guild_id_str = str(ctx.guild.id)
            if guild_id_str in self.reaction_roles:
                roles = self.reaction_roles[guild_id_str]
                if roles:
                    embed = discord.Embed(title="Reaction Roles", color=discord.Color.blue())
                    for role_id_str, message_data in roles.items():
                        try:
                            role_id = int(role_id_str)
                            role = ctx.guild.get_role(role_id)
                            if role and len(message_data) >= 3:
                                channel_id, message_id, emoji = message_data[0], message_data[1], message_data[2]
                                channel = ctx.guild.get_channel(channel_id)
                                if channel:
                                    try:
                                        message = await channel.fetch_message(message_id)
                                        embed.add_field(name=role.name, value=f"Pesan: {message.jump_url}\nEmoji: {emoji}", inline=False)
                                    except discord.NotFound:
                                        embed.add_field(name=role.name, value=f"Channel: {channel.name}\nEmoji: {emoji}\n⚠️ Message not found", inline=False)
                        except Exception as e:
                            print(f"Error listing reaction role: {e}")
                    await ctx.respond(embed=embed, ephemeral=True)
                    print(f"Listed reaction roles for guild {ctx.guild.name}")
                else:
                    await ctx.respond("Tidak ada reaction role ditemukan", ephemeral=True)
                    print("No reaction roles found")
            else:
                await ctx.respond("Tidak ada reaction role ditemukan untuk guild ini", ephemeral=True)
        else:
            await ctx.respond("🚫 Anda tidak memiliki izin untuk mengelola role.", ephemeral=True)

def setup(bot):
    bot.add_cog(ReactionRole(bot))
    print("ReactionRole cog loaded")
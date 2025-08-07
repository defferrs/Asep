import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
import asyncio

load_dotenv()
TOKEN = os.getenv('TOKEN')
if not TOKEN:
    print("ERROR: No TOKEN environment variable found!")
    exit(1)
intents = discord.Intents.all() #need to enable
# Ensure voice intents are enabled
intents.voice_states = True
intents.guilds = True

bot = commands.Bot(
    command_prefix='~', 
    intents=intents,
    help_command=None,
    case_insensitive=True
)

@bot.event
async def on_ready():
    print(f'\n🤖 {bot.user} sekarang ONLINE dan siap!')
    print(f'📱 UI dioptimalkan untuk mobile telah aktif')
    print(f'🌟 Semua fitur bot All-in-One telah dimuat')
    print(f'🏠 Terhubung ke {len(bot.guilds)} server')
    print(f'👥 Melayani {len(bot.users)} pengguna')
    
    # Check voice capabilities
    try:
        import nacl
        print("✅ Dukungan voice diaktifkan (PyNaCl terinstal)")
    except ImportError:
        print("⚠️ Dukungan voice dinonaktifkan (PyNaCl tidak terinstal)")
    
    # Check Opus library
    try:
        if not discord.opus.is_loaded():
            # Try different opus library names
            opus_loaded = False
            for opus_name in ['libopus.so.0', 'libopus.so', 'opus', 'libopus']:
                try:
                    discord.opus.load_opus(opus_name)
                    opus_loaded = True
                    print(f"✅ Pustaka Opus dimuat ({opus_name})")
                    break
                except:
                    continue
            
            if not opus_loaded:
                print("⚠️ Pustaka Opus tidak ditemukan - fitur musik mungkin tidak berfungsi")
        else:
            print("✅ Pustaka Opus sudah dimuat")
    except Exception as e:
        print(f"⚠️ Pemeriksaan Opus gagal: {e}")
    
    # py-cord automatically syncs slash commands, no manual sync needed
    print(f"✅ Perintah slash siap")
    print(f'🚀 Bot sepenuhnya operasional dengan fitur interaktif!')

@bot.event
async def on_voice_state_update(member, before, after):
    """Handle voice state changes - minimal logging only"""
    # Only handle bot's own voice state changes for logging
    if member.id != bot.user.id:
        return
    
    # Just log the changes, let the Music cog handle all cleanup
    try:
        if before.channel is not None and after.channel is None:
            print(f"Bot terputus dari saluran suara: {before.channel.name}")
        elif before.channel != after.channel and after.channel is not None:
            print(f"Bot pindah ke saluran suara: {after.channel.name}")
    except Exception as e:
        print(f"Error dalam logging voice state: {e}")

@bot.event
async def on_disconnect():
    """Handle cleanup when bot disconnects"""
    print("Bot sedang terputus...")

@bot.event
async def on_resumed():
    """Handle reconnection"""
    print("Koneksi bot dilanjutkan")

@bot.event
async def on_guild_join(guild):
    """Send welcome message when bot joins a server"""
    # Find the best channel to send welcome message
    channel = None
    
    # Try to find system channel first
    if guild.system_channel and guild.system_channel.permissions_for(guild.me).send_messages:
        channel = guild.system_channel
    else:
        # Find first text channel we can send to
        for text_channel in guild.text_channels:
            if text_channel.permissions_for(guild.me).send_messages:
                channel = text_channel
                break
    
    if channel:
        embed = discord.Embed(
            title="🤖 Terima kasih telah menambahkan saya!",
            description="**Saya bot Discord all-in-one baru Anda dengan visual menakjubkan dan optimasi mobile!**",
            color=0x00D4FF
        )
        
        embed.add_field(
            name="🌟 Apa yang bisa saya lakukan:",
            value="```\n🛡️ Moderasi Canggih\n🎵 Musik Berkualitas Tinggi\n👤 Manajemen Role\n🔍 Pencarian Google\n⚙️ Pengaturan Server```",
            inline=True
        )
        
        embed.add_field(
            name="📱 Fitur Mobile:",
            value="```\n✅ Tombol ramah sentuh\n✅ Menu interaktif\n✅ Desain responsif\n✅ Layout yang dioptimalkan```",
            inline=True
        )
        
        embed.add_field(
            name="🚀 Mulai:",
            value="Gunakan `/bantuan` untuk melihat semua fitur saya!\nSemua command berfungsi sempurna di perangkat mobile.",
            inline=False
        )
        
        embed.set_footer(text="🎯 Ketik /bantuan untuk menjelajahi semua fitur • Dioptimalkan untuk mobile")
        
        try:
            await channel.send(embed=embed)
        except:
            pass  # If we can't send, that's okay

print("🔄 Memuat cogs...")
if not os.path.exists('./Cogs'):
    print("❌ Direktori Cogs tidak ditemukan!")
    exit(1)

cogs_loaded = 0
cogs_failed = 0

for foldername in os.listdir('./Cogs'): #for every folder in cogs
    if os.path.isdir(f'./Cogs/{foldername}'):  # Make sure it's a directory
        for filename in os.listdir(f'./Cogs/{foldername}'):# for every file in a folder in cogs
            if filename.endswith('.py') and not filename in ['util.py', 'error.py']: #if the file is a python file and if the file is a cog
                try:
                    bot.load_extension(f'Cogs.{foldername}.{filename[:-3]}')#load the extension
                    print(f"✅ Berhasil memuat {foldername}.{filename[:-3]}")
                    cogs_loaded += 1
                except Exception as e:
                    print(f"❌ Gagal memuat {foldername}.{filename[:-3]}: {e}")
                    cogs_failed += 1
                    import traceback
                    traceback.print_exc()

print(f"📊 Ringkasan pemuatan cog: {cogs_loaded} dimuat, {cogs_failed} gagal")

print("🚀 Memulai bot...")

try:
    if not TOKEN:
        print("❌ ERROR: TOKEN tidak ditemukan dalam variabel environment!")
        print("📝 Silakan atur token Discord bot Anda di Replit Secrets:")
        print("   1. Klik tab 'Secrets' di sebelah kiri")
        print("   2. Tambahkan key: TOKEN")
        print("   3. Tambahkan value: token_discord_bot_anda")
        exit(1)
    
    print(f"🔑 Token ditemukan (panjang: {len(TOKEN)})")
    bot.run(TOKEN)
except discord.LoginFailure:
    print("❌ ERROR: TOKEN yang diberikan tidak valid!")
    print("🔧 Silakan periksa bahwa token Discord bot Anda benar")
except discord.HTTPException as e:
    print(f"❌ ERROR: Discord HTTP error: {e}")
except Exception as e:
    print(f"❌ ERROR: Bot gagal dimulai: {e}")
    import traceback
    traceback.print_exc()
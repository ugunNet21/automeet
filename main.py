# main.py
import discord
from discord.ext import tasks
import logging
import datetime
import pytz
import asyncio
from config import Config
from services import llm_service, audio_service

# --- Setup Logging ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler("bot.log"), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# --- Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.guilds = True

class MeetingBot(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tz = pytz.timezone(Config.TIMEZONE)
    
    async def setup_hook(self):
        logger.info("Setup hook running... Starting background tasks.")
        self.check_time_task.start()

    async def on_ready(self):
        logger.info(f'Logged in as {self.user} (ID: {self.user.id})')
        logger.info('--- DAFTAR SERVER & CHANNEL YANG BISA DIAKSES ---')
        
        # FITUR BARU: Menampilkan List Server dan Channel
        found_any = False
        for guild in self.guilds:
            logger.info(f"📂 Server: {guild.name} (ID: {guild.id})")
            found_any = True
            voice_channels = guild.voice_channels
            if voice_channels:
                for vc in voice_channels:
                    logger.info(f"   🔈 Channel: {vc.name} | ID: {vc.id}")
            else:
                logger.info("   ⚠️ Tidak ada voice channel di server ini.")
        
        if not found_any:
            logger.warning("Bot belum join server manapun! Silakan invite bot ke server dulu.")
        
        logger.info('-------------------------------------------------')
        logger.info('Bot sudah siap. Menunggu waktu rapat atau perintah !laporan / !bicara')

    # --- HELPER: Cari Channel ---
    def find_target_channel(self):
        # 1. Coba cari pakai ID (Paling Akurat)
        if Config.VOICE_CHANNEL_ID != 0:
            channel = self.get_channel(Config.VOICE_CHANNEL_ID)
            if channel:
                return channel
            else:
                logger.warning(f"ID {Config.VOICE_CHANNEL_ID} tidak ditemukan. Mencoba cari pakai nama...")

        # 2. Coba cari pakai NAMA (Server & Channel)
        if Config.GUILD_NAME and Config.CHANNEL_NAME:
            target_guild = discord.utils.get(self.guilds, name=Config.GUILD_NAME)
            if target_guild:
                target_channel = discord.utils.get(target_guild.voice_channels, name=Config.CHANNEL_NAME)
                if target_channel:
                    return target_channel
                else:
                    logger.error(f"Server '{Config.GUILD_NAME}' ketemu, tapi channel '{Config.CHANNEL_NAME}' tidak ada.")
            else:
                logger.error(f"Server dengan nama '{Config.GUILD_NAME}' tidak ditemukan. Pastikan bot sudah di-invite.")
        
        return None

    # --- FITUR 1: AUTO JOIN ---
    async def join_channel(self):
        if self.voice_clients:
            logger.info("Bot sudah ada di channel.")
            return

        channel = self.find_target_channel()

        if not channel:
            logger.error("Gagal menemukan channel target (Cek .env ID atau Nama).")
            return

        try:
            logger.info(f"Menghubungkan ke: {channel.guild.name} -> {channel.name}...")
            await channel.connect()
            logger.info(f"Berhasil join ke {channel.name}")
        except Exception as e:
            logger.error(f"Gagal join: {e}")

    @tasks.loop(seconds=60)
    async def check_time_task(self):
        now = datetime.datetime.now(self.tz)
        current_time = now.strftime("%H:%M")
        
        if current_time == Config.TARGET_TIME:
            logger.info("Waktu rapat tiba! Menjalankan Auto Join.")
            await self.join_channel()

    @check_time_task.before_loop
    async def before_check(self):
        await self.wait_until_ready()

    # --- FITUR 2: AUTO LEAVE ---
    async def on_voice_state_update(self, member, before, after):
        if member == self.user:
            return

        if not self.voice_clients:
            return

        vc = self.voice_clients[0]
        
        if len(vc.channel.members) == 1:
            logger.info("Sendirian di channel. Menunggu 60 detik sebelum leave...")
            await asyncio.sleep(60)
            if self.voice_clients and len(vc.channel.members) == 1:
                logger.info("Auto leave executing...")
                await vc.disconnect()

    # --- FITUR 3: BICARA ---
    async def on_message(self, message):
        if message.author == self.user:
            return

        # Cek perintah manual join (opsional, buat testing)
        if message.content == '!join':
            await self.join_channel()
            return

        if message.content.startswith('!laporan') or message.content.startswith('!bicara'):
            if not self.voice_clients:
                # Coba auto-join jika diperintah bicara tapi belum masuk
                await self.join_channel()
                # Tunggu sebentar biar konek
                await asyncio.sleep(2)
                
                if not self.voice_clients:
                    await message.channel.send("❌ Gagal join channel. Cek log bot.")
                    return

            vc = self.voice_clients[0]
            user_input = message.content.replace('!bicara', '').replace('!laporan', '').strip()
            if not user_input:
                user_input = "Berikan laporan singkat."

            status_msg = await message.channel.send(f"🤖 Berpikir: '{user_input}'...")
            
            ai_text = llm_service.generate_response(user_input)
            audio_file = audio_service.text_to_speech(ai_text)
            
            if audio_file:
                try:
                    source = discord.FFmpegPCMAudio(audio_file)
                    if not vc.is_playing():
                        vc.play(source, after=lambda e: logger.info("Selesai bicara."))
                        await status_msg.edit(content=f"🗣️ **Gugun:** {ai_text}")
                    else:
                        await status_msg.edit(content="⚠️ Sedang bicara, antri.")
                except Exception as e:
                    await status_msg.edit(content=f"❌ Error Audio: {e}")

if __name__ == "__main__":
    try:
        Config.validate()
        client = MeetingBot()
        client.run(Config.TOKEN)
    except ValueError as e:
        logger.critical(f"Config Error: {e}")
    except Exception as e:
        logger.critical(f"Bot Crash: {e}")
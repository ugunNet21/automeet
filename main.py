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
        # JANGAN start task di sini. Loop belum jalan.
    
    # --- PERBAIKAN DI SINI ---
    async def setup_hook(self):
        """Method ini jalan otomatis saat bot mulai inisialisasi loop"""
        logger.info("Setup hook running... Starting background tasks.")
        self.check_time_task.start()

    async def on_ready(self):
        logger.info(f'Logged in as {self.user} (ID: {self.user.id})')
        logger.info('Bot sudah siap menerima perintah !laporan atau !bicara')

    # --- FITUR 1: AUTO JOIN (Time Based) ---
    async def join_channel(self):
        channel = self.get_channel(Config.VOICE_CHANNEL_ID)
        if not channel:
            logger.error(f"Channel ID {Config.VOICE_CHANNEL_ID} tidak ditemukan atau bot tidak punya akses.")
            return

        if self.voice_clients:
            logger.info("Bot sudah ada di channel.")
            return

        try:
            await channel.connect()
            logger.info(f"Berhasil join ke {channel.name}")
        except Exception as e:
            logger.error(f"Gagal join: {e}")

    @tasks.loop(seconds=60)
    async def check_time_task(self):
        now = datetime.datetime.now(self.tz)
        current_time = now.strftime("%H:%M")
        
        # Logging debug agar terlihat bot sedang bekerja
        # logger.info(f"Cek waktu: {current_time} (Target: {Config.TARGET_TIME})") 
        
        if current_time == Config.TARGET_TIME:
            logger.info("Waktu rapat tiba! Menjalankan Auto Join.")
            await self.join_channel()

    @check_time_task.before_loop
    async def before_check(self):
        await self.wait_until_ready()

    # --- FITUR 2: AUTO LEAVE (Jika sendirian) ---
    async def on_voice_state_update(self, member, before, after):
        if member == self.user:
            return

        if not self.voice_clients:
            return

        vc = self.voice_clients[0]
        
        # Jika channel bot hanya tersisa 1 orang (si bot itu sendiri)
        if len(vc.channel.members) == 1:
            logger.info("Sendirian di channel. Menunggu 60 detik sebelum leave...")
            await asyncio.sleep(60)
            
            # Cek lagi setelah 1 menit, pastikan bot masih connect dan masih sendirian
            if self.voice_clients and len(vc.channel.members) == 1:
                logger.info("Masih sendirian. Auto leave executing...")
                await vc.disconnect()
            else:
                logger.info("Seseorang join kembali atau bot sudah disconnect. Batal leave.")

    # --- FITUR 3: BICARA DENGAN OLLAMA ---
    async def on_message(self, message):
        if message.author == self.user:
            return

        if message.content.startswith('!laporan') or message.content.startswith('!bicara'):
            if not self.voice_clients:
                await message.channel.send("❌ Saya belum join voice channel. Tunggu jam rapat atau panggil saya manual.")
                return

            vc = self.voice_clients[0]
            
            user_input = message.content.replace('!bicara', '').replace('!laporan', '').strip()
            if not user_input:
                user_input = "Berikan laporan singkat progres kerja hari ini."

            status_msg = await message.channel.send(f"🤖 Berpikir tentang: '{user_input}'...")
            
            # Generate Text via Ollama
            ai_text = llm_service.generate_response(user_input)
            
            # Generate Audio
            audio_file = audio_service.text_to_speech(ai_text)
            
            if audio_file:
                # Play Audio
                # NOTE: Pastikan ffmpeg terinstall di OS
                try:
                    source = discord.FFmpegPCMAudio(audio_file)
                    if not vc.is_playing():
                        vc.play(source, after=lambda e: logger.info("Selesai berbicara."))
                        await status_msg.edit(content=f"🗣️ **Gugun:** {ai_text}")
                    else:
                        await status_msg.edit(content="⚠️ Saya sedang berbicara, antri dulu.")
                except Exception as e:
                    await status_msg.edit(content=f"❌ Error Audio: {e}. Pastikan FFmpeg terinstall.")
            else:
                await status_msg.edit(content="❌ Gagal membuat audio.")

# --- Execution ---
if __name__ == "__main__":
    try:
        Config.validate()
        client = MeetingBot()
        client.run(Config.TOKEN)
    except ValueError as e:
        logger.critical(f"Config Error: {e}")
    except Exception as e:
        logger.critical(f"Bot Crash: {e}")
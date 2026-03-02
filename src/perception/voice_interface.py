"""
GENESIS Voice Interface
Wake word detection, Speech-to-Text, and Text-to-Speech
All using FREE tools!
"""

import os
import sys
import asyncio
import numpy as np
from pathlib import Path
from typing import Optional, Callable
from loguru import logger

# Conditional imports for platform compatibility
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    logger.warning("speech_recognition not available")

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    logger.warning("whisper not available - will use speech_recognition")

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    logger.warning("edge_tts not available")


class VoiceInterface:
    """
    Complete voice interface: wake word detection, STT, TTS
    Uses 100% FREE tools!
    """
    
    def __init__(self, config=None):
        from src.core.config import config as default_config
        self.config = config or default_config.voice
        
        # Speech recognizer for wake word and basic STT
        if SPEECH_RECOGNITION_AVAILABLE:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Calibrate for ambient noise
            with self.microphone as source:
                logger.info("Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        # Whisper model for accurate STT
        self.whisper_model = None
        if WHISPER_AVAILABLE:
            self._load_whisper()
            
        self.is_listening = False
        self.wake_word = self.config.wake_word.lower()
        
        logger.info(f"🎤 Voice interface initialized (wake word: '{self.wake_word}')")
        
    def _load_whisper(self):
        """Load Whisper model for STT"""
        try:
            import torch
            
            # Determine device
            if torch.cuda.is_available():
                device = "cuda"
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                device = "mps"
            else:
                device = "cpu"
                
            logger.info(f"Loading Whisper '{self.config.stt_model}' on {device}...")
            self.whisper_model = whisper.load_model(self.config.stt_model, device=device)
            logger.info("✅ Whisper model loaded")
            
        except Exception as e:
            logger.error(f"Failed to load Whisper: {e}")
            self.whisper_model = None
            
    def listen_for_wake_word(self, timeout: float = None) -> bool:
        """
        Listen for the wake word
        
        Args:
            timeout: Maximum time to wait (None = indefinite)
            
        Returns:
            True if wake word detected
        """
        if not SPEECH_RECOGNITION_AVAILABLE:
            logger.error("Speech recognition not available")
            return False
            
        logger.info(f"🎤 Listening for wake word: '{self.wake_word}'...")
        
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=5)
                
            # Use Google's free STT for wake word (fast)
            try:
                text = self.recognizer.recognize_google(audio).lower()
                logger.debug(f"Heard: '{text}'")
                
                if self.wake_word in text:
                    logger.info("✅ Wake word detected!")
                    return True
                    
            except sr.UnknownValueError:
                pass  # Didn't understand
            except sr.RequestError as e:
                logger.warning(f"Google STT error: {e}")
                
        except sr.WaitTimeoutError:
            pass  # Timeout, no speech
        except Exception as e:
            logger.error(f"Listen error: {e}")
            
        return False
        
    def get_command(self, timeout: float = 10) -> Optional[str]:
        """
        Record and transcribe a voice command
        
        Args:
            timeout: Maximum recording time
            
        Returns:
            Transcribed text or None
        """
        if not SPEECH_RECOGNITION_AVAILABLE:
            return None
            
        logger.info("🎤 Listening for command...")
        
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=15)
                
            # Use Whisper if available (more accurate)
            if self.whisper_model and WHISPER_AVAILABLE:
                # Convert audio to numpy array
                audio_data = np.frombuffer(audio.get_wav_data(), dtype=np.int16)
                audio_float = audio_data.astype(np.float32) / 32768.0
                
                result = self.whisper_model.transcribe(
                    audio_float,
                    language=self.config.language if self.config.language != "auto" else None
                )
                text = result["text"].strip()
                
            else:
                # Fallback to Google's free STT
                text = self.recognizer.recognize_google(audio)
                
            logger.info(f"📝 Transcribed: '{text}'")
            return text
            
        except sr.WaitTimeoutError:
            logger.warning("No speech detected")
            return None
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return None
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return None
            
    async def speak_async(self, text: str):
        """
        Convert text to speech using Edge-TTS (FREE!)
        
        Args:
            text: Text to speak
        """
        if not EDGE_TTS_AVAILABLE:
            logger.warning("Edge-TTS not available, using pyttsx3 fallback")
            self._speak_pyttsx3(text)
            return
            
        logger.info(f"🗣️ Speaking: '{text[:50]}{'...' if len(text) > 50 else ''}'")
        
        try:
            communicate = edge_tts.Communicate(text, self.config.tts_voice)
            
            # Save to temp file and play
            temp_file = Path("/tmp/genesis_speech.mp3")
            await communicate.save(str(temp_file))
            
            # Play the audio
            self._play_audio(temp_file)
            
        except Exception as e:
            logger.error(f"Edge-TTS error: {e}")
            self._speak_pyttsx3(text)
            
    def speak(self, text: str):
        """Synchronous wrapper for speak_async"""
        try:
            asyncio.run(self.speak_async(text))
        except RuntimeError:
            # Already in async context
            loop = asyncio.get_event_loop()
            loop.run_until_complete(self.speak_async(text))
            
    def _speak_pyttsx3(self, text: str):
        """Fallback TTS using pyttsx3"""
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            logger.error(f"pyttsx3 error: {e}")
            
    def _play_audio(self, file_path: Path):
        """Play an audio file"""
        try:
            import sounddevice as sd
            import soundfile as sf
            
            data, samplerate = sf.read(str(file_path))
            sd.play(data, samplerate)
            sd.wait()
            
        except Exception as e:
            logger.warning(f"sounddevice error: {e}, trying alternative...")
            
            # Alternative: use system command
            import platform
            import subprocess
            
            system = platform.system()
            if system == "Darwin":  # macOS
                subprocess.run(["afplay", str(file_path)], check=True)
            elif system == "Linux":
                subprocess.run(["mpg123", "-q", str(file_path)], check=True)
            elif system == "Windows":
                os.startfile(str(file_path))
                
    def start_continuous_listening(self, on_command: Callable[[str], None]):
        """
        Start continuous listening loop
        
        Args:
            on_command: Callback function when command is received
        """
        self.is_listening = True
        logger.info("🎧 Starting continuous listening mode...")
        
        while self.is_listening:
            try:
                # Wait for wake word
                if self.listen_for_wake_word():
                    self.speak("Yes?")
                    
                    # Get command
                    command = self.get_command(timeout=10)
                    
                    if command:
                        on_command(command)
                    else:
                        self.speak("Sorry, I didn't catch that.")
                        
            except KeyboardInterrupt:
                logger.info("Stopping voice interface...")
                break
            except Exception as e:
                logger.error(f"Listening loop error: {e}")
                
        self.is_listening = False
        
    def stop_listening(self):
        """Stop the listening loop"""
        self.is_listening = False
        logger.info("🛑 Voice interface stopped")

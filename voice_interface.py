"""
Voice Integration for Chatbot
Adds voice input (Whisper) and voice output (TTS) capabilities
"""

import os
from pathlib import Path
from typing import Optional
import wave
import tempfile

# Optional imports
try:
    import sounddevice as sd
    import numpy as np
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False
    print("Warning: sounddevice not installed. Install with: pip install sounddevice numpy")

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    print("Warning: whisper not installed. Install with: pip install openai-whisper")

try:
    from TTS.api import TTS
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("Warning: TTS not installed. Install with: pip install TTS")
except Exception as e:
    TTS_AVAILABLE = False
    print(f"Warning: TTS not available: {e}. TTS requires Python <3.13")


class VoiceRecorder:
    """Records audio from microphone"""
    
    def __init__(self, sample_rate: int = 16000):
        if not AUDIO_AVAILABLE:
            raise ImportError("sounddevice is required. Install with: pip install sounddevice numpy")
        
        self.sample_rate = sample_rate
        self.recording = []
        self.is_recording = False
    
    def record(self, duration: Optional[float] = None) -> np.ndarray:
        """
        Record audio from microphone
        
        Args:
            duration: Recording duration in seconds (None for manual stop)
        
        Returns:
            Audio data as numpy array
        """
        print("Recording... (Press Ctrl+C to stop)" if duration is None else f"Recording for {duration} seconds...")
        
        if duration:
            audio = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32'
            )
            sd.wait()
            return audio.flatten()
        else:
            # Manual recording
            self.recording = []
            self.is_recording = True
            
            def callback(indata, frames, time, status):
                if self.is_recording:
                    self.recording.append(indata.copy())
            
            try:
                with sd.InputStream(
                    samplerate=self.sample_rate,
                    channels=1,
                    callback=callback
                ):
                    while self.is_recording:
                        sd.sleep(100)
            except KeyboardInterrupt:
                self.is_recording = False
            
            return np.concatenate(self.recording, axis=0).flatten()
    
    def save_audio(self, audio: np.ndarray, filepath: str):
        """Save audio data to WAV file"""
        with wave.open(filepath, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(self.sample_rate)
            
            # Convert float32 to int16
            audio_int16 = (audio * 32767).astype(np.int16)
            wf.writeframes(audio_int16.tobytes())


class SpeechToText:
    """Converts speech to text using Whisper"""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize Whisper model
        
        Args:
            model_size: Model size (tiny, base, small, medium, large)
        """
        if not WHISPER_AVAILABLE:
            raise ImportError("whisper is required. Install with: pip install openai-whisper")
        
        print(f"Loading Whisper model ({model_size})...")
        self.model = whisper.load_model(model_size)
        print("Whisper model loaded!")
    
    def transcribe(self, audio_path: str, language: Optional[str] = None) -> str:
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'en', 'es') or None for auto-detect
        
        Returns:
            Transcribed text
        """
        result = self.model.transcribe(
            audio_path,
            language=language,
            fp16=False
        )
        return result["text"].strip()
    
    def transcribe_audio_data(self, audio: np.ndarray, sample_rate: int = 16000) -> str:
        """
        Transcribe audio data directly
        
        Args:
            audio: Audio data as numpy array
            sample_rate: Sample rate of audio
        
        Returns:
            Transcribed text
        """
        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            recorder = VoiceRecorder(sample_rate=sample_rate)
            recorder.save_audio(audio, tmp_path)
            return self.transcribe(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


class TextToSpeech:
    """Converts text to speech using TTS"""
    
    def __init__(self, model_name: str = "tts_models/en/ljspeech/tacotron2-DDC"):
        """
        Initialize TTS model
        
        Args:
            model_name: TTS model name
        """
        if not TTS_AVAILABLE:
            raise ImportError("TTS is required. Install with: pip install TTS")
        
        print(f"Loading TTS model...")
        self.tts = TTS(model_name=model_name)
        print("TTS model loaded!")
    
    def synthesize(self, text: str, output_path: str):
        """
        Synthesize speech from text and save to file
        
        Args:
            text: Text to synthesize
            output_path: Path to save audio file
        """
        self.tts.tts_to_file(text=text, file_path=output_path)
    
    def speak(self, text: str):
        """
        Synthesize and play speech
        
        Args:
            text: Text to speak
        """
        if not AUDIO_AVAILABLE:
            print("Audio playback not available")
            return
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            self.synthesize(text, tmp_path)
            self._play_audio(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def _play_audio(self, filepath: str):
        """Play audio file"""
        import soundfile as sf
        
        data, sample_rate = sf.read(filepath)
        sd.play(data, sample_rate)
        sd.wait()


class VoiceInterface:
    """Combined voice interface for chatbot"""
    
    def __init__(
        self,
        whisper_model: str = "base",
        tts_model: str = "tts_models/en/ljspeech/tacotron2-DDC",
        enable_stt: bool = True,
        enable_tts: bool = True
    ):
        """
        Initialize voice interface
        
        Args:
            whisper_model: Whisper model size
            tts_model: TTS model name
            enable_stt: Enable speech-to-text
            enable_tts: Enable text-to-speech
        """
        self.recorder = VoiceRecorder() if AUDIO_AVAILABLE else None
        
        self.stt = None
        if enable_stt and WHISPER_AVAILABLE:
            try:
                self.stt = SpeechToText(model_size=whisper_model)
            except Exception as e:
                print(f"Could not initialize STT: {e}")
        
        self.tts = None
        if enable_tts and TTS_AVAILABLE:
            try:
                self.tts = TextToSpeech(model_name=tts_model)
            except Exception as e:
                print(f"Could not initialize TTS: {e}")
    
    def listen(self, duration: Optional[float] = None) -> Optional[str]:
        """
        Listen to microphone and transcribe
        
        Args:
            duration: Recording duration in seconds (None for manual stop)
        
        Returns:
            Transcribed text or None if failed
        """
        if not self.recorder or not self.stt:
            print("Voice input not available")
            return None
        
        try:
            audio = self.recorder.record(duration=duration)
            text = self.stt.transcribe_audio_data(audio)
            return text
        except Exception as e:
            print(f"Error during voice input: {e}")
            return None
    
    def speak(self, text: str):
        """
        Speak text
        
        Args:
            text: Text to speak
        """
        if not self.tts:
            print("Voice output not available")
            return
        
        try:
            self.tts.speak(text)
        except Exception as e:
            print(f"Error during voice output: {e}")
    
    def is_available(self) -> tuple[bool, bool]:
        """
        Check availability of voice features
        
        Returns:
            Tuple of (stt_available, tts_available)
        """
        return (self.stt is not None, self.tts is not None)


# Example usage
if __name__ == "__main__":
    print("Voice Interface Test")
    print("=" * 60)
    
    # Check availability
    print("\nChecking components:")
    print(f"  Audio (sounddevice): {AUDIO_AVAILABLE}")
    print(f"  Whisper (STT): {WHISPER_AVAILABLE}")
    print(f"  TTS: {TTS_AVAILABLE}")
    
    if not any([AUDIO_AVAILABLE, WHISPER_AVAILABLE, TTS_AVAILABLE]):
        print("\nNo voice components available. Install with:")
        print("  pip install sounddevice numpy openai-whisper TTS")
        exit(1)
    
    print("\n" + "=" * 60)
    
    # Initialize interface
    try:
        voice = VoiceInterface(
            whisper_model="tiny",  # Use tiny model for faster loading
            enable_stt=WHISPER_AVAILABLE,
            enable_tts=TTS_AVAILABLE
        )
        
        stt_available, tts_available = voice.is_available()
        print(f"\nVoice Interface initialized:")
        print(f"  Speech-to-Text: {stt_available}")
        print(f"  Text-to-Speech: {tts_available}")
        
        # Test STT
        if stt_available:
            print("\n" + "=" * 60)
            response = input("Test voice input? (y/n): ")
            if response.lower() == 'y':
                print("\nSpeak now (recording for 5 seconds)...")
                text = voice.listen(duration=5)
                if text:
                    print(f"Transcribed: {text}")
        
        # Test TTS
        if tts_available:
            print("\n" + "=" * 60)
            response = input("Test voice output? (y/n): ")
            if response.lower() == 'y':
                test_text = "Hello! I am a voice-enabled chatbot."
                print(f"\nSpeaking: {test_text}")
                voice.speak(test_text)
        
    except Exception as e:
        print(f"\nError: {e}")
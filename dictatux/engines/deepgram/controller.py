# ABOUTME: Controller and runner for Deepgram Speech-to-Text API STT engine.
# ABOUTME: Implements STT interfaces for Deepgram streaming recognition.

from __future__ import annotations

import io
import logging
import os
import threading
from enum import Enum, auto
from typing import Callable, Optional

from dictatux.base_controller import StreamingControllerBase
from dictatux.status import DictationStatus
from dictatux.input_simulator import type_text
from dictatux.streaming_runner_base import (
    StreamingRunnerBase,
    extract_raw_audio_from_wav,
)
from dictatux.partial_handler import PartialTextHandler
from .settings import DeepgramSettings


class DeepgramSpeechState(Enum):
    IDLE = auto()
    STARTING = auto()
    CONNECTING = auto()
    READY = auto()
    RECORDING = auto()
    TRANSCRIBING = auto()
    SUSPENDED = auto()
    FAILED = auto()


STATE_MAP = {
    "idle": DeepgramSpeechState.IDLE,
    "starting": DeepgramSpeechState.STARTING,
    "connecting": DeepgramSpeechState.CONNECTING,
    "ready": DeepgramSpeechState.READY,
    "recording": DeepgramSpeechState.RECORDING,
    "transcribing": DeepgramSpeechState.TRANSCRIBING,
    "suspended": DeepgramSpeechState.SUSPENDED,
    "failed": DeepgramSpeechState.FAILED,
}


class DeepgramSpeechController(StreamingControllerBase[DeepgramSpeechState]):
    """Controller for Deepgram Speech API that interprets states."""

    def __init__(self, settings: DeepgramSettings) -> None:
        super().__init__(
            initial_state=DeepgramSpeechState.IDLE,
            state_map=STATE_MAP,
            engine_name="Deepgram",
        )
        self._settings = settings
        self._stop_requested = False

    def start(self) -> None:
        self._stop_requested = False
        self.transition_to("starting")

    def stop_requested(self) -> None:
        self._stop_requested = True

    def fail_to_start(self) -> None:
        self._stop_requested = False
        super().fail_to_start()

    def set_ready(self) -> None:
        self.transition_to("ready")

    def set_recording(self) -> None:
        self.transition_to("recording")

    def set_transcribing(self) -> None:
        self.transition_to("transcribing")

    def handle_output(self, line: str) -> None:
        self._emit_output(line)

    def handle_exit(self, return_code: int) -> None:
        if return_code == 0:
            self.transition_to("idle")
        else:
            self.transition_to("failed")
        self._emit_exit(return_code)
        self._stop_requested = False

    def get_status_string(self) -> str:
        model_name = self._settings.model
        language = self._settings.language
        return f"Deepgram | Model: {model_name} | Lang: {language}"

    @property
    def dictation_status(self) -> DictationStatus:
        if self.state in (
            DeepgramSpeechState.STARTING,
            DeepgramSpeechState.CONNECTING,
        ):
            return DictationStatus.INITIALIZING
        elif self.state in (
            DeepgramSpeechState.READY,
            DeepgramSpeechState.RECORDING,
            DeepgramSpeechState.TRANSCRIBING,
        ):
            return DictationStatus.LISTENING
        elif self.state == DeepgramSpeechState.SUSPENDED:
            return DictationStatus.SUSPENDED
        elif self.state == DeepgramSpeechState.FAILED:
            return DictationStatus.FAILED
        else:
            return DictationStatus.IDLE


class DeepgramSpeechProcessRunner(StreamingRunnerBase):
    """Manages Deepgram Speech API streaming recognition."""

    def __init__(
        self,
        controller: DeepgramSpeechController,
        *,
        api_key: Optional[str] = None,
        model: str = "nova-3",
        language: str = "en-US",
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_duration: float = 0.1,
        vad_enabled: bool = True,
        vad_threshold: float = 500.0,
        use_partials: bool = False,
        endpointing: Optional[int] = None,
        smart_format: bool = True,
        punctuate: bool = True,
        device: Optional[str] = None,
        input_simulator: Optional[Callable[[str], None]] = None,
    ) -> None:
        super().__init__(
            controller,
            sample_rate=sample_rate,
            channels=channels,
            chunk_duration=chunk_duration,
            device=device,
            input_simulator=input_simulator,
        )
        self._controller = controller
        self._api_key = api_key
        self._model = model
        self._language = language
        # Disable local VAD - Deepgram handles voice detection on the server side
        self._vad_enabled = False
        self._vad_threshold = vad_threshold
        self._use_partials = use_partials
        self._endpointing = endpointing
        self._smart_format = smart_format
        self._punctuate = punctuate
        self._input_simulator = input_simulator or type_text

        self._connection = None
        self._context_manager = None
        self._listen_thread: Optional[threading.Thread] = None
        self._partial_handler: Optional[PartialTextHandler] = None
        if self._use_partials:
            self._partial_handler = PartialTextHandler(self._input_simulator)

    def _preflight_checks(self) -> bool:
        """Verify Deepgram API key is available."""
        api_key = self._api_key or os.environ.get("DEEPGRAM_API_KEY")
        if not api_key:
            logging.error("Deepgram API key not configured")
            self._controller.emit_error("Deepgram API key not configured")
            return False
        return True

    def _initialize_connection(self) -> bool:
        try:
            from deepgram import DeepgramClient
            from deepgram.core.events import EventType
        except ImportError:
            logging.error(
                "deepgram-sdk is not installed. Install with: pip install deepgram-sdk"
            )
            self._controller.emit_error("deepgram-sdk package is required")
            return False

        self._controller.transition_to("connecting")

        try:
            api_key = self._api_key or os.environ.get("DEEPGRAM_API_KEY", "")
            if api_key:
                self._deepgram = DeepgramClient(api_key=api_key)
            else:
                self._deepgram = DeepgramClient()

            # Build connection options
            options = {
                "model": self._model,
                "language": self._language,
                "encoding": "linear16",
                "sample_rate": str(self._sample_rate),
                "channels": str(self._channels),
                "punctuate": str(self._punctuate).lower(),
                "smart_format": str(self._smart_format).lower(),
                "interim_results": "true",
            }

            if self._endpointing is not None:
                options["endpointing"] = str(self._endpointing)

            # Get context manager but don't enter it yet
            self._context_manager = self._deepgram.listen.v1.connect(**options)
            try:
                # Enter the context manager to get the socket
                self._connection = self._context_manager.__enter__()
            except Exception as enter_exc:
                # Exit the context manager on failure to clean up
                try:
                    self._context_manager.__exit__(type(enter_exc), enter_exc, None)
                except Exception:
                    pass
                self._context_manager = None
                raise

            # Set up event handlers using EventType enum
            self._connection.on(EventType.OPEN, self._on_open)
            self._connection.on(EventType.MESSAGE, self._on_message)
            self._connection.on(EventType.CLOSE, self._on_close)
            self._connection.on(EventType.ERROR, self._on_error)

            # Start listening in a separate thread (this handles incoming messages)
            self._listen_thread = threading.Thread(
                target=self._listen_loop, daemon=True
            )
            self._listen_thread.start()

            self._controller.set_ready()
            return True

        except Exception as exc:
            logging.exception("Failed to initialize Deepgram connection")
            self._controller.emit_error(f"Connection failed: {exc}")
            return False

    def _process_audio_chunk(self, audio_data: bytes) -> None:
        # Extract raw PCM audio from WAV
        raw_audio = self._extract_raw_audio(audio_data)

        # Send the raw PCM data
        if self._connection is not None:
            try:
                self._controller.set_transcribing()
                self._connection.send_media(raw_audio)
            except Exception as exc:
                logging.warning(f"Failed to send audio: {exc}")

    def _cleanup_connection(self) -> None:
        if self._listen_thread:
            self._listen_thread.join(timeout=2)
            self._listen_thread = None

        if self._connection:
            try:
                self._connection.send_close_stream()
            except Exception:  # pragma: no cover - defensive
                pass
            self._connection = None

        # Exit the context manager to close the websocket
        if self._context_manager is not None:
            try:
                self._context_manager.__exit__(None, None, None)
            except Exception:  # pragma: no cover - defensive
                pass
            self._context_manager = None

        self._deepgram = None

    # ------------------------------------------------------------------
    # Deepgram event handlers
    # ------------------------------------------------------------------

    def _on_open(self, *args, **kwargs) -> None:
        logging.info("Deepgram connection opened")

    def _on_message(self, message, *args, **kwargs) -> None:
        try:
            msg_type = getattr(message, "type", None)
            if msg_type == "Results":
                self._handle_transcription_result(message)
            elif msg_type == "Metadata":
                pass  # Ignore metadata messages
            elif msg_type == "UtteranceEnd":
                pass  # Handled via speech_final
            elif msg_type == "SpeechStarted":
                pass  # Not needed for basic transcription
        except Exception as exc:
            logging.warning(f"Error handling Deepgram message: {exc}")

    def _on_close(self, *args, **kwargs) -> None:
        logging.info("Deepgram connection closed")

    def _on_error(self, error, *args, **kwargs) -> None:
        error_msg = str(error)
        logging.error(f"Deepgram error: {error_msg}")
        self._controller.emit_error(error_msg)
        self._failure_exit = True
        self._stop_event.set()

    # ------------------------------------------------------------------
    # Streaming helpers
    # ------------------------------------------------------------------

    def _listen_loop(self) -> None:
        """Thread that handles incoming messages from Deepgram."""
        if not self._connection:
            return

        try:
            self._connection.start_listening()
        except Exception as exc:
            logging.exception("Deepgram listen loop error")
            self._controller.emit_error(f"Listen error: {exc}")
            self._failure_exit = True
            self._stop_event.set()

    def _handle_transcription_result(self, message) -> None:
        """Process transcription result from Deepgram."""
        is_final = getattr(message, "is_final", False)

        # Extract transcript
        transcript = ""
        if hasattr(message, "channel") and message.channel:
            alternatives = getattr(message.channel, "alternatives", [])
            if alternatives:
                transcript = getattr(alternatives[0], "transcript", "")

        # Always emit transcription (both partial and final)
        self._controller.emit_transcription(transcript)

        if not transcript.strip():
            return

        # Handle text output
        if self._partial_handler:
            if is_final:
                self._partial_handler.handle_final(transcript)
            else:
                self._partial_handler.handle_partial(transcript)
        else:
            # No partial handler - only output final results
            if is_final:
                self._input_simulator(transcript)

        self._controller.set_recording()

    def _calculate_audio_level(self, audio_data: bytes) -> float:
        """Calculate RMS audio level from WAV data."""
        import struct
        import wave

        try:
            wav_buffer = io.BytesIO(audio_data)
            with wave.open(wav_buffer, "rb") as wav_file:
                frames = wav_file.readframes(wav_file.getnframes())

            sample_width = 2  # 16-bit audio
            samples = struct.unpack(f"<{len(frames) // sample_width}h", frames)
            rms = (sum(s**2 for s in samples) / len(samples)) ** 0.5
            return rms
        except Exception as exc:
            logging.warning(f"Error calculating audio level: {exc}")
            return float("inf")

    def _extract_raw_audio(self, wav_data: bytes) -> bytes:
        """Extract raw PCM audio from WAV file using proper header parsing."""
        return extract_raw_audio_from_wav(wav_data)

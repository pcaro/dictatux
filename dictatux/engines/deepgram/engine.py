"""Plugin definition for Deepgram speech-to-text engine."""

from __future__ import annotations

from dataclasses import asdict
from typing import Dict, Tuple, TYPE_CHECKING

from dictatux.engine_plugin import EnginePlugin, register_plugin, register_plugin_alias
from .settings import DeepgramSettings
from dictatux.stt_engine import STTController, STTProcessRunner
from .controller import (
    DeepgramSpeechController,
    DeepgramSpeechProcessRunner,
)

if TYPE_CHECKING:  # pragma: no cover
    from dictatux.settings import Settings


class DeepgramSpeechPlugin(EnginePlugin):
    """Built-in plugin for Deepgram Speech-to-Text."""

    @property
    def name(self) -> str:
        return "deepgram-speech"

    @property
    def display_name(self) -> str:
        return "Deepgram"

    def get_settings_schema(self):  # type: ignore[override]
        return DeepgramSettings

    def create_controller_runner(
        self, settings: DeepgramSettings
    ) -> Tuple[STTController, STTProcessRunner]:  # type: ignore[override]
        params: Dict[str, object] = asdict(settings)
        params.pop("engine_type", None)
        params.pop("device_name", None)
        controller = DeepgramSpeechController(settings)
        runner = DeepgramSpeechProcessRunner(controller, **params)
        return controller, runner

    def apply_to_settings(
        self, app_settings: "Settings", engine_settings: DeepgramSettings
    ) -> None:
        app_settings.sttEngine = self.name
        app_settings.deviceName = engine_settings.device_name
        app_settings.deepgramApiKey = engine_settings.api_key
        app_settings.deepgramModel = engine_settings.model
        app_settings.deepgramLanguage = engine_settings.language
        app_settings.deepgramSampleRate = engine_settings.sample_rate
        app_settings.deepgramChannels = engine_settings.channels
        app_settings.deepgramVadEnabled = engine_settings.vad_enabled
        app_settings.deepgramVadThreshold = engine_settings.vad_threshold
        app_settings.deepgramUsePartials = engine_settings.use_partials
        app_settings.deepgramEndpointing = engine_settings.endpointing
        app_settings.deepgramSmartFormat = engine_settings.smart_format
        app_settings.deepgramPunctuate = engine_settings.punctuate

    def load_settings_from_app(self, app_settings: "Settings") -> DeepgramSettings:
        """Create DeepgramSettings from application Settings."""
        return DeepgramSettings(
            engine_type=self.name,
            device_name=app_settings.deviceName,
            api_key=app_settings.deepgramApiKey,
            model=app_settings.deepgramModel,
            language=app_settings.deepgramLanguage,
            sample_rate=app_settings.deepgramSampleRate,
            channels=app_settings.deepgramChannels,
            vad_enabled=app_settings.deepgramVadEnabled,
            vad_threshold=app_settings.deepgramVadThreshold,
            use_partials=app_settings.deepgramUsePartials,
            endpointing=app_settings.deepgramEndpointing,
            smart_format=app_settings.deepgramSmartFormat,
            punctuate=app_settings.deepgramPunctuate,
        )

    def check_availability(self):  # type: ignore[override]
        try:
            import deepgram  # noqa: F401
        except ImportError:
            return False, "python package 'deepgram-sdk' is not installed"
        return True, ""


plugin = DeepgramSpeechPlugin()
register_plugin(plugin)
register_plugin_alias("deepgram", plugin.name)

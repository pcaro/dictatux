"""Tests for Deepgram Speech engine."""

import pytest

from dictatux.engines.deepgram.settings import DeepgramSettings
from dictatux.engines.deepgram.controller import (
    DeepgramSpeechController,
    DeepgramSpeechProcessRunner,
    DeepgramSpeechState,
)


class TestDeepgramSettings:
    def test_deepgram_settings_defaults(self):
        settings = DeepgramSettings()
        assert settings.engine_type == "deepgram-speech"
        assert settings.api_key == ""
        assert settings.model == "nova-3"
        assert settings.language == "en-US"
        assert settings.sample_rate == 16000
        assert settings.channels == 1
        assert settings.vad_enabled is True
        assert settings.vad_threshold == 50.0
        assert settings.use_partials is False
        assert settings.endpointing == 300
        assert settings.smart_format is True
        assert settings.punctuate is True

    def test_deepgram_settings_custom_values(self):
        settings = DeepgramSettings(
            api_key="test-key",
            model="nova-2",
            language="es-ES",
            sample_rate=48000,
            channels=2,
            vad_enabled=False,
            vad_threshold=100.0,
            use_partials=True,
            endpointing=500,
            smart_format=False,
            punctuate=False,
        )
        assert settings.api_key == "test-key"
        assert settings.model == "nova-2"
        assert settings.language == "es-ES"
        assert settings.sample_rate == 48000
        assert settings.channels == 2
        assert settings.vad_enabled is False
        assert settings.vad_threshold == 100.0
        assert settings.use_partials is True
        assert settings.endpointing == 500
        assert settings.smart_format is False
        assert settings.punctuate is False

    def test_deepgram_settings_validates_sample_rate_too_low(self):
        with pytest.raises(ValueError, match="Invalid sample rate"):
            DeepgramSettings(sample_rate=1000)

    def test_deepgram_settings_validates_sample_rate_too_high(self):
        with pytest.raises(ValueError, match="Invalid sample rate"):
            DeepgramSettings(sample_rate=100000)

    def test_deepgram_settings_accepts_valid_sample_rates(self):
        valid_rates = [8000, 16000, 44100, 48000]
        for rate in valid_rates:
            settings = DeepgramSettings(sample_rate=rate)
            assert settings.sample_rate == rate


class TestDeepgramController:
    def test_controller_initial_state(self):
        settings = DeepgramSettings()
        controller = DeepgramSpeechController(settings)
        assert controller.state == DeepgramSpeechState.IDLE

    def test_controller_state_transitions(self):
        settings = DeepgramSettings()
        controller = DeepgramSpeechController(settings)

        controller.start()
        assert controller.state == DeepgramSpeechState.STARTING

        controller.transition_to("connecting")
        assert controller.state == DeepgramSpeechState.CONNECTING

        controller.transition_to("ready")
        assert controller.state == DeepgramSpeechState.READY

        controller.transition_to("recording")
        assert controller.state == DeepgramSpeechState.RECORDING

        controller.transition_to("idle")
        assert controller.state == DeepgramSpeechState.IDLE

    def test_controller_suspend_resume(self):
        settings = DeepgramSettings()
        controller = DeepgramSpeechController(settings)

        controller.start()
        controller.set_ready()
        controller.set_recording()

        assert controller.state == DeepgramSpeechState.RECORDING
        assert controller.is_suspended is False

        controller.suspend_requested()
        assert controller.state == DeepgramSpeechState.SUSPENDED
        assert controller.is_suspended is True

        controller.resume_requested()
        assert controller.state == DeepgramSpeechState.RECORDING
        assert controller.is_suspended is False

    def test_controller_fail_to_start(self):
        settings = DeepgramSettings()
        controller = DeepgramSpeechController(settings)

        controller.start()
        controller.fail_to_start()
        assert controller.state == DeepgramSpeechState.FAILED

    def test_controller_output_listener(self):
        settings = DeepgramSettings()
        controller = DeepgramSpeechController(settings)

        received = []
        controller.add_output_listener(received.append)
        controller.emit_transcription("test transcript")
        assert received == ["test transcript"]

    def test_controller_handle_exit(self):
        settings = DeepgramSettings()
        controller = DeepgramSpeechController(settings)

        controller.start()
        controller.handle_exit(0)
        assert controller.state == DeepgramSpeechState.IDLE

        controller.start()
        controller.handle_exit(1)
        assert controller.state == DeepgramSpeechState.FAILED

    def test_controller_status_string(self):
        settings = DeepgramSettings(model="nova-2", language="es-ES")
        controller = DeepgramSpeechController(settings)
        assert "nova-2" in controller.get_status_string()
        assert "es-ES" in controller.get_status_string()
        assert "Deepgram" in controller.get_status_string()


class TestDeepgramProcessRunner:
    def test_runner_configuration(self):
        settings = DeepgramSettings(
            api_key="test-key",
            model="nova-2",
            language="es-ES",
            sample_rate=48000,
            channels=2,
            vad_enabled=False,
            vad_threshold=100.0,
            use_partials=True,
            endpointing=500,
            smart_format=False,
            punctuate=False,
        )
        controller = DeepgramSpeechController(settings)
        runner = DeepgramSpeechProcessRunner(
            controller,
            api_key=settings.api_key,
            model=settings.model,
            language=settings.language,
            sample_rate=settings.sample_rate,
            channels=settings.channels,
            vad_enabled=settings.vad_enabled,
            vad_threshold=settings.vad_threshold,
            use_partials=settings.use_partials,
            endpointing=settings.endpointing,
            smart_format=settings.smart_format,
            punctuate=settings.punctuate,
        )
        assert runner._api_key == "test-key"
        assert runner._model == "nova-2"
        assert runner._language == "es-ES"
        assert runner._sample_rate == 48000
        assert runner._channels == 2
        assert runner._vad_enabled is False
        assert runner._vad_threshold == 100.0
        assert runner._use_partials is True
        assert runner._endpointing == 500
        assert runner._smart_format is False
        assert runner._punctuate is False

    def test_runner_is_not_running_initially(self):
        settings = DeepgramSettings()
        controller = DeepgramSpeechController(settings)
        runner = DeepgramSpeechProcessRunner(
            controller,
            api_key="test",
            sample_rate=16000,
            channels=1,
            chunk_duration=0.1,
        )
        assert runner.is_running() is False


class TestDeepgramPlugin:
    def test_plugin_name(self):
        from dictatux.engines.deepgram.engine import plugin

        assert plugin.name == "deepgram-speech"
        assert plugin.display_name == "Deepgram"

    def test_plugin_settings_schema(self):
        from dictatux.engines.deepgram.engine import plugin

        schema = plugin.get_settings_schema()
        assert schema == DeepgramSettings

    def test_factory_creates_deepgram_engine(self):
        from dictatux.engines.deepgram.engine import plugin

        settings = DeepgramSettings(api_key="test-key")
        controller, runner = plugin.create_controller_runner(settings)

        assert isinstance(controller, DeepgramSpeechController)
        assert isinstance(runner, DeepgramSpeechProcessRunner)

    def test_get_available_engines(self):
        from dictatux import engines
        from dictatux.engine_plugin import get_all_engine_ids

        # Ensure engines are loaded
        _ = engines

        assert "deepgram-speech" in get_all_engine_ids()

    def test_settings_deepgram_fields(self):
        from dictatux.engines.deepgram.engine import plugin

        schema = plugin.get_settings_schema()
        fields = {f.name for f in schema.__dataclass_fields__.values()}

        expected_fields = {
            "engine_type",
            "device_name",
            "api_key",
            "model",
            "language",
            "sample_rate",
            "channels",
            "vad_enabled",
            "vad_threshold",
            "use_partials",
            "endpointing",
            "smart_format",
            "punctuate",
        }
        assert expected_fields.issubset(fields)

# ABOUTME: Settings schema for Deepgram Speech engine with UI metadata.
# ABOUTME: Defines DeepgramSettings dataclass with field metadata for dynamic UI generation.

from __future__ import annotations

from dataclasses import dataclass, field

from dictatux.base_settings import EngineSettings


@dataclass
class DeepgramSettings(EngineSettings):
    """Settings for Deepgram Speech-to-Text engine."""

    engine_type: str = field(default="deepgram-speech", metadata={"hidden": True})

    api_key: str = field(
        default="",
        metadata={
            "label": "API Key",
            "widget": "text",
            "password": True,
            "tooltip": (
                "<b>Deepgram API Key</b><br>"
                "Your Deepgram API key for authentication.<br><br>"
                "<i>How to obtain:</i><br>"
                "1. Sign up at <b>deepgram.com</b><br>"
                "2. Go to Dashboard → API Keys<br>"
                "3. Create a new API key<br><br>"
                "Can also be set via DEEPGRAM_API_KEY environment variable."
            ),
        },
    )

    model: str = field(
        default="nova-3",
        metadata={
            "label": "Model",
            "widget": "dropdown",
            "options": [
                {"label": "Nova-3 (Latest)", "value": "nova-3"},
                {"label": "Nova-2", "value": "nova-2"},
                {"label": "Nova-3-E (Enhanced)", "value": "nova-3-e"},
                {"label": "Nova-3-Mini", "value": "nova-3-mini"},
                {"label": "Base", "value": "base"},
            ],
            "tooltip": (
                "<b>Deepgram Speech Model</b><br>"
                "Model used for speech recognition.<br><br>"
                "<b>Recommended models:</b><br>"
                "<b>nova-3:</b> Latest, highest accuracy<br>"
                "<b>nova-2:</b> Previous generation, still excellent<br>"
                "<b>base:</b> Fastest, lower accuracy"
            ),
        },
    )

    language: str = field(
        default="en-US",
        metadata={
            "label": "Language",
            "widget": "text",
            "tooltip": (
                "<b>Language Code</b><br>"
                "BCP-47 language tag for the primary spoken language.<br><br>"
                "<b>Examples:</b><br>"
                "<b>en-US:</b> English (United States)<br>"
                "<b>en-GB:</b> English (United Kingdom)<br>"
                "<b>es-ES:</b> Spanish (Spain)<br>"
                "<b>fr-FR:</b> French (France)"
            ),
        },
    )

    sample_rate: int = field(
        default=16000,
        metadata={
            "label": "Sample Rate",
            "widget": "text",
            "tooltip": "Sample rate in Hz for audio sent to Deepgram",
        },
    )

    channels: int = field(
        default=1,
        metadata={
            "label": "Channels",
            "widget": "text",
            "tooltip": "Number of audio channels (must match recorder configuration)",
        },
    )

    vad_enabled: bool = field(
        default=True,
        metadata={
            "label": "VAD Enabled",
            "widget": "checkbox",
            "tooltip": "Enable voice activity detection to skip silent audio chunks",
        },
    )

    vad_threshold: float = field(
        default=50.0,
        metadata={
            "label": "VAD Threshold",
            "widget": "text",
            "tooltip": "RMS loudness threshold used when VAD is enabled",
        },
    )

    use_partials: bool = field(
        default=False,
        metadata={
            "label": "Use Partials",
            "widget": "checkbox",
            "tooltip": (
                "<b>Experimental: Real-time Partials</b><br>"
                "Show intermediate results as you speak.<br><br>"
                "<i>Note:</i> Uses backspaces to correct text in real-time. "
                "Works best in terminals and editors with fast input."
            ),
        },
    )

    endpointing: int = field(
        default=300,
        metadata={
            "label": "Endpointing (ms)",
            "widget": "text",
            "tooltip": (
                "<b>Endpointing</b><br>"
                "How long (in ms) to wait for end-of-speech detection.<br>"
                "Set to 0 to disable automatic endpointing.<br><br>"
                "<b>Recommended values:</b><br>"
                "<b>300:</b> Good for normal speech<br>"
                "<b>500:</b> Better for slower speakers<br>"
                "<b>0:</b> Disable, wait for explicit pause"
            ),
        },
    )

    smart_format: bool = field(
        default=True,
        metadata={
            "label": "Smart Format",
            "widget": "checkbox",
            "tooltip": (
                "<b>Smart Formatting</b><br>"
                "Automatically format numbers, currency, dates, and other entities<br>"
                "for improved readability."
            ),
        },
    )

    punctuate: bool = field(
        default=True,
        metadata={
            "label": "Punctuate",
            "widget": "checkbox",
            "tooltip": "Automatically add punctuation and capitalization",
        },
    )

    def __post_init__(self):
        """Validate sample rate is in valid range."""
        if not 8000 <= self.sample_rate <= 48000:
            raise ValueError(f"Invalid sample rate: {self.sample_rate}")

from __future__ import annotations

import os
from typing import Dict, List, Optional

from PySide6.QtCore import QSettings

from dictatux.engine_plugin import (
    normalize_engine_name,
    get_plugin,
    PluginNotFoundError,
)
from dictatux.base_settings import EngineSettings

DEFAULT_RATE: int = 44100


class Settings:
    """Wrapper around QSettings storing Dictatux preferences and models.

    Security Note: This class stores sensitive credentials (API keys) in QSettings.
    QSettings stores data in the user's config directory with filesystem permissions.
    For enhanced security, consider:
    - Using system keyring (e.g., keyring Python package) for API keys
    - Never logging API key values
    - Restricting filesystem permissions on the config directory
    """

    def __init__(self, backend: Optional[QSettings] = None) -> None:
        if backend is None:
            if os.environ.get("PYTEST_CURRENT_TEST"):
                backend = QSettings(
                    QSettings.Format.IniFormat,
                    QSettings.Scope.UserScope,
                    "DictatuxTests",
                    "Dictatux",
                )
                backend.clear()
            else:
                backend = QSettings("Dictatux", "Dictatux")
        self._backend = backend
        self.models: List[Dict[str, str]] = []
        self.precommand: str = ""
        self.postcommand: str = ""
        self.sampleRate: int = DEFAULT_RATE
        self.timeout: int = 0
        self.idleTime: int = 100
        self.punctuate: int = 0
        self.fullSentence: bool = False
        self.digits: bool = False
        self.useSeparator: bool = False
        self.freeCommand: str = ""
        self.tool: str = ""
        self.env: str = ""
        self.deviceName: str = "default"
        self.directClick: bool = True
        self.keyboard: str = ""
        self.beginShortcut: str = ""
        self.endShortcut: str = ""
        self.suspendShortcut: str = ""
        self.resumeShortcut: str = ""
        self.toggleShortcut: str = ""
        self.sttEngine: str = "vosk-local"
        self.interfaceLanguage: str = "en"
        self.whisperModel: str = "base"
        self.whisperLanguage: str = ""
        self.whisperPort: int = 9000
        self.whisperChunkDuration: float = 5.0
        self.whisperSampleRate: int = 16000
        self.whisperChannels: int = 1
        self.whisperVadEnabled: bool = True
        self.whisperVadThreshold: float = 500.0
        self.whisperAutoReconnect: bool = True
        self.googleCloudCredentialsPath: str = ""
        self.googleCloudProjectId: str = ""
        self.googleCloudLocation: str = "global"
        self.googleCloudLanguageCode: str = "en-US"
        self.googleCloudModel: str = "chirp_3"
        self.googleCloudSampleRate: int = 16000
        self.googleCloudChannels: int = 1
        self.googleCloudVadEnabled: bool = True
        self.googleCloudVadThreshold: float = 50.0
        self.googleCloudUsePartials: bool = False
        self.openaiApiKey: str = ""
        self.openaiModel: str = "gpt-4o-mini-transcribe"
        self.openaiApiVersion: str = "2025-08-28"
        self.openaiSampleRate: int = 16000
        self.openaiChannels: int = 1
        self.openaiVadEnabled: bool = True
        self.openaiVadThreshold: float = 0.5
        self.openaiVadPrefixPaddingMs: int = 300
        self.openaiVadSilenceDurationMs: int = 200
        self.openaiLanguage: str = "en-US"
        self.openaiUsePartials: bool = False

        # Deepgram settings
        self.deepgramApiKey: str = ""
        self.deepgramModel: str = "nova-3"
        self.deepgramLanguage: str = "en-US"
        self.deepgramSampleRate: int = 16000
        self.deepgramChannels: int = 1
        self.deepgramVadEnabled: bool = True
        self.deepgramVadThreshold: float = 50.0
        self.deepgramUsePartials: bool = False
        self.deepgramEndpointing: int = 300
        self.deepgramSmartFormat: bool = True
        self.deepgramPunctuate: bool = True

        # Vosk Local settings
        self.voskModelPath: str = ""
        self.voskVadType: str = "silero"
        self.voskVadThreshold: float = 0.5
        self.voskSilenceTimeoutMs: int = 500
        self.voskSampleRate: int = 16000
        self.voskPartialResults: bool = False
        self.voskTextFormatting: bool = True
        self.voskLocale: str = "en_US"
        self.voskMaxQueueDepth: int = 3

        # Whisper Local settings
        self.whisperLocalModelSize: str = "base"
        self.whisperLocalLanguage: str = "auto"
        self.whisperLocalDevice: str = "auto"
        self.whisperLocalComputeType: str = "auto"
        self.whisperLocalVadThreshold: float = 0.5
        self.whisperLocalContextLimitChars: int = 100
        self.whisperLocalAutoResetContext: bool = True
        self.whisperLocalLocale: str = "en_US"
        self.whisperLocalMaxQueueDepth: int = 2

    def load(self) -> None:
        backend = self._backend
        self.precommand = backend.value("Precommand", "", type=str)
        self.postcommand = backend.value("Postcommand", "", type=str)
        self.sampleRate = backend.value("SampleRate", DEFAULT_RATE, type=int)
        self.timeout = backend.value("Timeout", 0, type=int)
        self.idleTime = backend.value("IdleTime", 100, type=int)
        self.punctuate = backend.value("Punctuate", 0, type=int)
        self.fullSentence = backend.value("FullSentence", False, type=bool)
        self.digits = backend.value("Digits", False, type=bool)
        self.useSeparator = backend.value("UseSeparator", False, type=bool)
        self.freeCommand = backend.value("FreeCommand", "", type=str)
        self.tool = backend.value("Tool", "", type=str)
        self.env = backend.value("Env", "", type=str)
        self.deviceName = backend.value("DeviceName", "default", type=str)
        self.directClick = backend.value("DirectClick", True, type=bool)
        self.keyboard = backend.value("Keyboard", "", type=str)
        self.beginShortcut = backend.value("BeginShortcut", "", type=str)
        self.endShortcut = backend.value("EndShortcut", "", type=str)
        self.suspendShortcut = backend.value("SuspendShortcut", "", type=str)
        self.resumeShortcut = backend.value("ResumeShortcut", "", type=str)
        self.toggleShortcut = backend.value("ToggleShortcut", "", type=str)
        self.interfaceLanguage = backend.value("InterfaceLanguage", "en", type=str)
        self.sttEngine = backend.value("STTEngine", "vosk-local", type=str)
        self.sttEngine = normalize_engine_name(self.sttEngine)
        self.whisperModel = backend.value("WhisperModel", "base", type=str)
        self.whisperLanguage = backend.value("WhisperLanguage", "", type=str)
        self.whisperPort = backend.value("WhisperPort", 9000, type=int)
        self.whisperChunkDuration = backend.value(
            "WhisperChunkDuration", 5.0, type=float
        )
        self.whisperSampleRate = backend.value("WhisperSampleRate", 16000, type=int)
        self.whisperChannels = backend.value("WhisperChannels", 1, type=int)
        self.whisperVadEnabled = backend.value("WhisperVadEnabled", True, type=bool)
        self.whisperVadThreshold = backend.value(
            "WhisperVadThreshold", 500.0, type=float
        )
        self.whisperAutoReconnect = backend.value(
            "WhisperAutoReconnect", True, type=bool
        )
        self.googleCloudCredentialsPath = backend.value(
            "GoogleCloudCredentialsPath", "", type=str
        )
        self.googleCloudProjectId = backend.value("GoogleCloudProjectId", "", type=str)
        self.googleCloudLocation = backend.value(
            "GoogleCloudLocation", "global", type=str
        )
        self.googleCloudLanguageCode = backend.value(
            "GoogleCloudLanguageCode", "en-US", type=str
        )
        self.googleCloudModel = backend.value("GoogleCloudModel", "chirp_3", type=str)
        self.googleCloudSampleRate = backend.value(
            "GoogleCloudSampleRate", 16000, type=int
        )
        self.googleCloudChannels = backend.value("GoogleCloudChannels", 1, type=int)
        self.googleCloudVadEnabled = backend.value(
            "GoogleCloudVadEnabled", True, type=bool
        )
        self.googleCloudVadThreshold = backend.value(
            "GoogleCloudVadThreshold", 50.0, type=float
        )
        self.googleCloudUsePartials = backend.value(
            "GoogleCloudUsePartials", False, type=bool
        )
        self.openaiApiKey = backend.value("OpenaiApiKey", "", type=str)
        self.openaiModel = backend.value(
            "OpenaiModel", "gpt-4o-mini-transcribe", type=str
        )
        legacy_session_models = {
            "gpt-4o-realtime-preview": "gpt-4o-transcribe",
            "gpt-4o-mini-realtime-preview": "gpt-4o-mini-transcribe",
        }
        if self.openaiModel in legacy_session_models:
            self.openaiModel = legacy_session_models[self.openaiModel]
            backend.setValue("OpenaiModel", self.openaiModel)
        self.openaiApiVersion = backend.value(
            "OpenaiApiVersion", "2025-08-28", type=str
        )
        self.openaiSampleRate = backend.value("OpenaiSampleRate", 16000, type=int)
        self.openaiChannels = backend.value("OpenaiChannels", 1, type=int)
        self.openaiVadEnabled = backend.value("OpenaiVadEnabled", True, type=bool)
        self.openaiVadThreshold = backend.value("OpenaiVadThreshold", 0.5, type=float)
        self.openaiVadPrefixPaddingMs = backend.value(
            "OpenaiVadPrefixPaddingMs", 300, type=int
        )
        self.openaiVadSilenceDurationMs = backend.value(
            "OpenaiVadSilenceDurationMs", 200, type=int
        )
        self.openaiLanguage = backend.value("OpenaiLanguage", "en-US", type=str)
        self.openaiUsePartials = backend.value("OpenaiUsePartials", False, type=bool)

        # Deepgram
        self.deepgramApiKey = backend.value("DeepgramApiKey", "", type=str)
        self.deepgramModel = backend.value("DeepgramModel", "nova-3", type=str)
        self.deepgramLanguage = backend.value("DeepgramLanguage", "en-US", type=str)
        self.deepgramSampleRate = backend.value("DeepgramSampleRate", 16000, type=int)
        self.deepgramChannels = backend.value("DeepgramChannels", 1, type=int)
        self.deepgramVadEnabled = backend.value("DeepgramVadEnabled", True, type=bool)
        self.deepgramVadThreshold = backend.value(
            "DeepgramVadThreshold", 50.0, type=float
        )
        self.deepgramUsePartials = backend.value(
            "DeepgramUsePartials", False, type=bool
        )
        self.deepgramEndpointing = backend.value("DeepgramEndpointing", 300, type=int)
        self.deepgramSmartFormat = backend.value("DeepgramSmartFormat", True, type=bool)
        self.deepgramPunctuate = backend.value("DeepgramPunctuate", True, type=bool)

        # Vosk Local
        self.voskModelPath = backend.value("VoskModelPath", "", type=str)
        self.voskVadType = backend.value("VoskVadType", "silero", type=str)
        self.voskVadThreshold = backend.value("VoskVadThreshold", 0.5, type=float)
        self.voskSilenceTimeoutMs = backend.value("VoskSilenceTimeoutMs", 500, type=int)
        self.voskSampleRate = backend.value("VoskSampleRate", 16000, type=int)
        self.voskPartialResults = backend.value("VoskPartialResults", False, type=bool)
        self.voskTextFormatting = backend.value("VoskTextFormatting", True, type=bool)
        self.voskLocale = backend.value("VoskLocale", "en_US", type=str)
        self.voskMaxQueueDepth = backend.value("VoskMaxQueueDepth", 3, type=int)

        # Whisper Local
        self.whisperLocalModelSize = backend.value(
            "WhisperLocalModelSize", "base", type=str
        )
        self.whisperLocalLanguage = backend.value(
            "WhisperLocalLanguage", "auto", type=str
        )
        self.whisperLocalDevice = backend.value("WhisperLocalDevice", "auto", type=str)
        self.whisperLocalComputeType = backend.value(
            "WhisperLocalComputeType", "auto", type=str
        )
        self.whisperLocalVadThreshold = backend.value(
            "WhisperLocalVadThreshold", 0.5, type=float
        )
        self.whisperLocalContextLimitChars = backend.value(
            "WhisperLocalContextLimitChars", 100, type=int
        )
        self.whisperLocalAutoResetContext = backend.value(
            "WhisperLocalAutoResetContext", True, type=bool
        )
        self.whisperLocalLocale = backend.value("WhisperLocalLocale", "en_US", type=str)
        self.whisperLocalMaxQueueDepth = backend.value(
            "WhisperLocalMaxQueueDepth", 2, type=int
        )

        self.models = []
        count = backend.beginReadArray("Models")
        for index in range(count):
            backend.setArrayIndex(index)
            entry = {
                "name": backend.value("name", ""),
                "language": backend.value("language", ""),
                "size": backend.value("size", ""),
                "type": backend.value("type", ""),
                "version": backend.value("version", ""),
                "location": backend.value("location", ""),
            }
            self.models.append(entry)
        backend.endArray()

    def save(self) -> None:
        backend = self._backend
        self._set_or_remove("Precommand", self.precommand)
        self._set_or_remove("Postcommand", self.postcommand)
        if self.timeout == 0:
            backend.remove("Timeout")
        else:
            backend.setValue("Timeout", self.timeout)
        if self.sampleRate == DEFAULT_RATE:
            backend.remove("SampleRate")
        else:
            backend.setValue("SampleRate", self.sampleRate)
        if self.idleTime == 100:
            backend.remove("IdleTime")
        else:
            backend.setValue("IdleTime", self.idleTime)
        if self.punctuate == 0:
            backend.remove("Punctuate")
        else:
            backend.setValue("Punctuate", self.punctuate)

        backend.setValue("FullSentence", int(self.fullSentence))
        backend.setValue("Digits", int(self.digits))
        backend.setValue("UseSeparator", int(self.useSeparator))
        backend.setValue("DirectClick", int(self.directClick))
        backend.setValue("Tool", self.tool)
        self._set_or_remove("FreeCommand", self.freeCommand)
        self._set_or_remove("Env", self.env)
        self._set_or_remove("Keyboard", self.keyboard)
        self._set_or_remove("BeginShortcut", self.beginShortcut)
        self._set_or_remove("EndShortcut", self.endShortcut)
        self._set_or_remove("SuspendShortcut", self.suspendShortcut)
        self._set_or_remove("ResumeShortcut", self.resumeShortcut)
        self._set_or_remove("ToggleShortcut", self.toggleShortcut)
        backend.setValue("InterfaceLanguage", self.interfaceLanguage)
        backend.setValue("STTEngine", self.sttEngine)
        backend.setValue("WhisperModel", self.whisperModel)
        self._set_or_remove("WhisperLanguage", self.whisperLanguage)
        if self.whisperPort == 9000:
            backend.remove("WhisperPort")
        else:
            backend.setValue("WhisperPort", self.whisperPort)
        if self.whisperChunkDuration == 5.0:
            backend.remove("WhisperChunkDuration")
        else:
            backend.setValue("WhisperChunkDuration", self.whisperChunkDuration)
        if self.whisperSampleRate == 16000:
            backend.remove("WhisperSampleRate")
        else:
            backend.setValue("WhisperSampleRate", self.whisperSampleRate)
        if self.whisperChannels == 1:
            backend.remove("WhisperChannels")
        else:
            backend.setValue("WhisperChannels", self.whisperChannels)
        backend.setValue("WhisperVadEnabled", int(self.whisperVadEnabled))
        if self.whisperVadThreshold == 500.0:
            backend.remove("WhisperVadThreshold")
        else:
            backend.setValue("WhisperVadThreshold", self.whisperVadThreshold)
        backend.setValue("WhisperAutoReconnect", int(self.whisperAutoReconnect))
        self._set_or_remove(
            "GoogleCloudCredentialsPath", self.googleCloudCredentialsPath
        )
        self._set_or_remove("GoogleCloudProjectId", self.googleCloudProjectId)
        if self.googleCloudLocation == "global":
            backend.remove("GoogleCloudLocation")
        else:
            backend.setValue("GoogleCloudLocation", self.googleCloudLocation)
        if self.googleCloudLanguageCode == "en-US":
            backend.remove("GoogleCloudLanguageCode")
        else:
            backend.setValue("GoogleCloudLanguageCode", self.googleCloudLanguageCode)
        if self.googleCloudModel == "chirp_3":
            backend.remove("GoogleCloudModel")
        else:
            backend.setValue("GoogleCloudModel", self.googleCloudModel)
        if self.googleCloudSampleRate == 16000:
            backend.remove("GoogleCloudSampleRate")
        else:
            backend.setValue("GoogleCloudSampleRate", self.googleCloudSampleRate)
        if self.googleCloudChannels == 1:
            backend.remove("GoogleCloudChannels")
        else:
            backend.setValue("GoogleCloudChannels", self.googleCloudChannels)
        backend.setValue("GoogleCloudVadEnabled", int(self.googleCloudVadEnabled))
        if self.googleCloudVadThreshold == 50.0:
            backend.remove("GoogleCloudVadThreshold")
        else:
            backend.setValue("GoogleCloudVadThreshold", self.googleCloudVadThreshold)
        backend.setValue("GoogleCloudUsePartials", int(self.googleCloudUsePartials))
        self._set_or_remove("OpenaiApiKey", self.openaiApiKey)
        if self.openaiModel == "gpt-4o-mini-transcribe":
            backend.remove("OpenaiModel")
        else:
            backend.setValue("OpenaiModel", self.openaiModel)
        if self.openaiApiVersion == "2025-08-28":
            backend.remove("OpenaiApiVersion")
        else:
            backend.setValue("OpenaiApiVersion", self.openaiApiVersion)
        if self.openaiSampleRate == 16000:
            backend.remove("OpenaiSampleRate")
        else:
            backend.setValue("OpenaiSampleRate", self.openaiSampleRate)
        if self.openaiChannels == 1:
            backend.remove("OpenaiChannels")
        else:
            backend.setValue("OpenaiChannels", self.openaiChannels)
        backend.setValue("OpenaiVadEnabled", int(self.openaiVadEnabled))
        if self.openaiVadThreshold == 0.5:
            backend.remove("OpenaiVadThreshold")
        else:
            backend.setValue("OpenaiVadThreshold", self.openaiVadThreshold)
        if self.openaiVadPrefixPaddingMs == 300:
            backend.remove("OpenaiVadPrefixPaddingMs")
        else:
            backend.setValue("OpenaiVadPrefixPaddingMs", self.openaiVadPrefixPaddingMs)
        if self.openaiVadSilenceDurationMs == 200:
            backend.remove("OpenaiVadSilenceDurationMs")
        else:
            backend.setValue(
                "OpenaiVadSilenceDurationMs", self.openaiVadSilenceDurationMs
            )
        if self.openaiLanguage == "en-US":
            backend.remove("OpenaiLanguage")
        else:
            backend.setValue("OpenaiLanguage", self.openaiLanguage)
        backend.setValue("OpenaiUsePartials", int(self.openaiUsePartials))

        # Deepgram
        self._set_or_remove("DeepgramApiKey", self.deepgramApiKey)
        if self.deepgramModel == "nova-3":
            backend.remove("DeepgramModel")
        else:
            backend.setValue("DeepgramModel", self.deepgramModel)
        if self.deepgramLanguage == "en-US":
            backend.remove("DeepgramLanguage")
        else:
            backend.setValue("DeepgramLanguage", self.deepgramLanguage)
        if self.deepgramSampleRate == 16000:
            backend.remove("DeepgramSampleRate")
        else:
            backend.setValue("DeepgramSampleRate", self.deepgramSampleRate)
        if self.deepgramChannels == 1:
            backend.remove("DeepgramChannels")
        else:
            backend.setValue("DeepgramChannels", self.deepgramChannels)
        backend.setValue("DeepgramVadEnabled", int(self.deepgramVadEnabled))
        if self.deepgramVadThreshold == 50.0:
            backend.remove("DeepgramVadThreshold")
        else:
            backend.setValue("DeepgramVadThreshold", self.deepgramVadThreshold)
        backend.setValue("DeepgramUsePartials", int(self.deepgramUsePartials))
        if self.deepgramEndpointing == 300:
            backend.remove("DeepgramEndpointing")
        else:
            backend.setValue("DeepgramEndpointing", self.deepgramEndpointing)
        backend.setValue("DeepgramSmartFormat", int(self.deepgramSmartFormat))
        backend.setValue("DeepgramPunctuate", int(self.deepgramPunctuate))

        # Vosk Local
        self._set_or_remove("VoskModelPath", self.voskModelPath)
        if self.voskVadType == "silero":
            backend.remove("VoskVadType")
        else:
            backend.setValue("VoskVadType", self.voskVadType)
        if self.voskVadThreshold == 0.5:
            backend.remove("VoskVadThreshold")
        else:
            backend.setValue("VoskVadThreshold", self.voskVadThreshold)
        if self.voskSilenceTimeoutMs == 500:
            backend.remove("VoskSilenceTimeoutMs")
        else:
            backend.setValue("VoskSilenceTimeoutMs", self.voskSilenceTimeoutMs)
        if self.voskSampleRate == 16000:
            backend.remove("VoskSampleRate")
        else:
            backend.setValue("VoskSampleRate", self.voskSampleRate)
        backend.setValue("VoskPartialResults", int(self.voskPartialResults))
        backend.setValue("VoskTextFormatting", int(self.voskTextFormatting))
        if self.voskLocale == "en_US":
            backend.remove("VoskLocale")
        else:
            backend.setValue("VoskLocale", self.voskLocale)
        if self.voskMaxQueueDepth == 3:
            backend.remove("VoskMaxQueueDepth")
        else:
            backend.setValue("VoskMaxQueueDepth", self.voskMaxQueueDepth)

        # Whisper Local
        if self.whisperLocalModelSize == "base":
            backend.remove("WhisperLocalModelSize")
        else:
            backend.setValue("WhisperLocalModelSize", self.whisperLocalModelSize)
        if self.whisperLocalLanguage == "auto":
            backend.remove("WhisperLocalLanguage")
        else:
            backend.setValue("WhisperLocalLanguage", self.whisperLocalLanguage)
        if self.whisperLocalDevice == "auto":
            backend.remove("WhisperLocalDevice")
        else:
            backend.setValue("WhisperLocalDevice", self.whisperLocalDevice)
        if self.whisperLocalComputeType == "auto":
            backend.remove("WhisperLocalComputeType")
        else:
            backend.setValue("WhisperLocalComputeType", self.whisperLocalComputeType)
        if self.whisperLocalVadThreshold == 0.5:
            backend.remove("WhisperLocalVadThreshold")
        else:
            backend.setValue("WhisperLocalVadThreshold", self.whisperLocalVadThreshold)
        if self.whisperLocalContextLimitChars == 100:
            backend.remove("WhisperLocalContextLimitChars")
        else:
            backend.setValue(
                "WhisperLocalContextLimitChars", self.whisperLocalContextLimitChars
            )
        backend.setValue(
            "WhisperLocalAutoResetContext", int(self.whisperLocalAutoResetContext)
        )
        if self.whisperLocalLocale == "en_US":
            backend.remove("WhisperLocalLocale")
        else:
            backend.setValue("WhisperLocalLocale", self.whisperLocalLocale)
        if self.whisperLocalMaxQueueDepth == 2:
            backend.remove("WhisperLocalMaxQueueDepth")
        else:
            backend.setValue(
                "WhisperLocalMaxQueueDepth", self.whisperLocalMaxQueueDepth
            )

        if self.deviceName == "default":
            backend.remove("DeviceName")
        else:
            backend.setValue("DeviceName", self.deviceName)

    def add_model(self, language, name, version, size, mclass, location) -> None:
        entry = {
            "name": name,
            "language": language,
            "size": size,
            "type": mclass,
            "version": version,
            "location": location,
        }
        self.models.append(entry)
        self.write_models()

    def remove_model(self, index) -> None:
        del self.models[index]
        self.write_models()

    def write_models(self) -> None:
        backend = self._backend
        count = backend.beginReadArray("Models")
        backend.endArray()
        backend.beginWriteArray("Models")
        for idx in range(count):
            backend.setArrayIndex(idx)
            backend.remove(str(idx))
        backend.endArray()

        backend.beginWriteArray("Models")
        for idx, model in enumerate(self.models):
            backend.setArrayIndex(idx)
            backend.setValue("language", model.get("language", ""))
            backend.setValue("name", model.get("name", ""))
            backend.setValue("version", model.get("version", ""))
            backend.setValue("size", model.get("size", ""))
            backend.setValue("type", model.get("type", ""))
            backend.setValue("location", model.get("location", ""))
        backend.endArray()
        backend.sync()

    def setValue(self, key: str, value) -> None:  # noqa: N802 - Qt naming
        self._backend.setValue(key, value)

    def value(self, key: str, default=None, type=None):  # noqa: N802
        if type is None:
            return self._backend.value(key, default)
        return self._backend.value(key, default, type=type)

    def contains(self, key: str) -> bool:  # noqa: N802
        return self._backend.contains(key)

    def remove(self, key: str) -> None:  # noqa: N802
        self._backend.remove(key)

    def beginReadArray(self, prefix: str) -> int:  # noqa: N802
        return self._backend.beginReadArray(prefix)

    def beginWriteArray(self, prefix: str) -> None:  # noqa: N802
        self._backend.beginWriteArray(prefix)

    def endArray(self) -> None:  # noqa: N802
        self._backend.endArray()

    def setArrayIndex(self, index: int) -> None:  # noqa: N802
        self._backend.setArrayIndex(index)

    def _set_or_remove(self, key: str, value: str) -> None:
        backend = self._backend
        if value:
            backend.setValue(key, value)
        else:
            backend.remove(key)

    def current_model(self):
        name = ""
        location = ""
        if self.contains("Model/name"):
            name = self.value("Model/name")
            for entry in self.models:
                if entry.get("name") == name:
                    location = entry.get("location", "")
                    break
        if not location:
            for entry in self.models:
                loc = entry.get("location", "")
                if loc:
                    name = entry.get("name", name)
                    location = loc
                    break
        return name, location

    def get_engine_settings(self, engine_type: Optional[str] = None) -> EngineSettings:
        """
        Get type-safe engine settings dataclass for the requested engine.

        Args:
            engine_type: Optional override; defaults to current ``sttEngine``.

        Returns:
            Dataclass instance with validated settings for the engine.

        Raises:
            ValueError: If engine settings validation fails (e.g., invalid port).
        """
        requested_type = engine_type or self.sttEngine
        canonical_type = normalize_engine_name(requested_type)

        try:
            plugin = get_plugin(canonical_type)
            return plugin.load_settings_from_app(self)
        except PluginNotFoundError:
            # Fallback to base settings for unknown engines
            return EngineSettings(
                engine_type=canonical_type,
                device_name=self.deviceName,
            )

    def update_from_dataclass(self, engine_settings: EngineSettings) -> None:
        """
        Update settings from a dataclass instance via its plugin.

        Args:
            engine_settings: Validated engine settings dataclass.
        """
        plugin = get_plugin(engine_settings.engine_type)
        plugin.apply_to_settings(self, engine_settings)

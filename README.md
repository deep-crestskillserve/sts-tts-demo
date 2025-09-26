---
title: sts-demo
app_file: stt-tts-final.py
sdk: gradio
sdk_version: 5.47.1
---
# Offline TTS/STS/LLM Demo

## Overview

This demo provides a complete offline speech processing pipeline that runs entirely without internet connectivity. The system supports Text-to-Speech (TTS), Speech-to-Speech (STS) with echo and translation capabilities, and includes Automatic Speech Recognition (ASR) functionality across multiple languages.

**✅ OFFLINE CONFIRMATION: All models run locally with pre-downloaded weights. No internet connection required during execution.**

## System Architecture (STS)

```
Audio Input  → ASR (Faster-Whisper) → Text Processing → TTS Transcripted Audio
                                           ↓
                                      Translation (Gemma-3 1B) → TTS Translated Audio
```

## Models & Technology Stack

### Text-to-Speech (TTS)

#### Piper TTS via Sherpa-ONNX
Sherpa-ONNX provides efficient offline speech synthesis using optimized ONNX models with real-time or faster generation capabilities on modern devices.

| Language | Model | Voice | Size | Android Support | Dependencies |
|----------|-------|-------|------|----------------|-------------|
| English | Piper (Sherpa-ONNX) | Amy-medium | ~75 MB | ✅ Yes | None |
| Spanish | Piper (Sherpa-ONNX) | Claude-high | ~64 MB | ✅ Yes | None |
| French | Piper (Sherpa-ONNX) | Siwis-medium | ~64 MB | ✅ Yes | None |
| Chinese | Piper (Sherpa-ONNX) | Huayan-medium | ~64 MB | ✅ Yes | None |

#### Kokoro TTS v1.0
Kokoro is a lightweight TTS model with 82 million parameters that delivers comparable quality to larger models while being significantly faster and more cost-efficient.

| Language | Model | Voice | Size | Android Support | Dependencies |
|----------|-------|-------|------|----------------|-------------|
| Korean | Kokoro v1.0 | jf_alpha | ~300MB* | ⚠️ Requires optimization | eSpeak-NG |
| Japanese | Kokoro v1.0 + misaki[ja] | jf_alpha | ~300MB* | ⚠️ Requires optimization | eSpeak-NG, VS C++ Build Tools |

*Note: Kokoro model includes multiple languages. For production Android deployment, model should be optimized for size and performance balance.

### Automatic Speech Recognition (ASR)

**Model:** Faster-Whisper CPP
- **Purpose:** Speech-to-text transcription for all input audio
- **Languages:** Multi-language support matching TTS capabilities
- **Performance:** Optimized for real-time processing
- **Offline:** Fully local inference with pre-downloaded weights

### Translation

**Model:** Gemma-3 1B via Ollama
- **Purpose:** Text translation from source languages to English
- **Size:** ~1GB model weights
- **Languages:** Supports all demo target languages → English
- **Framework:** Ollama for efficient local LLM inference
- **Offline:** Complete local processing without API calls

## Features Implemented

### A) TTS Preview
- ✅ Synthesizes speech for all text snippets in `tts_sts_snippets_multilingual.csv`
- ✅ One neutral assistant voice per supported language
- ✅ Output format: WAV, 16 kHz, mono, 16-bit PCM
- ✅ Stored in `/tts/<lang>/<text_id>.wav `

### B) STS Preview
For each audio clip in `demo_clip.zip`:

1. **Echo Mode:** Same-language speech-to-speech
   - Input audio → ASR transcript → TTS output (same language)
   - Preserves original language and content
   - Stored in `/sts_echo/<lang>/<clip_id>.wav`

2. **Translation Mode:** Speech-to-English translation
   - Input audio → ASR transcript → Translation to English → English TTS
   - Target language: English (as specified)
   - Stored in `/sts_translate/<src_lang>-to-EN/<clip_id>.wav`

### C) ASR Transcripts
- ✅ Provides transcription quality verification for all STS inputs
- ✅ Generated during STS processing pipeline
- ✅ Stored in `/transcripts/<lang>/<clip_id>.txt`

## Directory Structure

```
demo_output.zip
├── tts/
│   ├── en/*.wav           # English TTS outputs
│   ├── es/*.wav           # Spanish TTS outputs
│   ├── fr/*.wav           # French TTS outputs
│   ├── zh/*.wav           # Chinese TTS outputs
│   ├── ko/*.wav           # Korean TTS outputs
│   └── ja/*.wav           # Japanese TTS outputs
├── sts_echo/
│   ├── en/*.wav           # English echo outputs
│   ├── es/*.wav           # Spanish echo outputs
│   └── [other languages]/
├── sts_translate/
│   ├── es-to-EN/*.wav     # Spanish to English translations
│   ├── fr-to-EN/*.wav     # French to English translations
│   └── [other]-to-EN/
├── transcripts/
│   ├── en/*.txt           # English transcripts
│   ├── es/*.txt           # Spanish transcripts
│   └── [other languages]/
├── metadata.csv          # Processing metadata
└── README.md             # This file
```

## Performance & Device Compatibility

### Model Sizes Summary
- **Piper Models:** 64-75 MB each (~300 MB total)
- **Kokoro Model:** ~300 MB (shared across Korean/Japanese)
- **Faster-Whisper:** ~150 MB
- **Gemma-3 1B:** ~1 GB
- **Total Storage:** ~1.8 GB

### Platform Support

#### ✅ Ready for Production
- **Desktop/Server:** Full compatibility (Linux, Windows, macOS)
- **Android:** Piper models via Sherpa-ONNX integration
- **Raspberry Pi:** Supported with adequate RAM

#### ⚠️ Requires Optimization
- **Android (Kokoro):** Needs ONNX model optimization and integration work
- **iOS:** Feasible with platform-specific builds
- **Embedded Systems:** Suitable for devices with 2GB+ RAM

### Runtime Performance
- **TTS Generation:** Near real-time or faster on modern hardware
- **ASR Processing:** Near real-time for audio clips on modern hardware
- **Translation:** <2-5 seconds per sentence on modern CPU
- **Memory Usage:** ~2-3 GB during peak processing

## Dependencies

### Core Requirements
- Python 3.8+
- ONNX Runtime
- Sherpa-ONNX
- Ollama
- Faster-Whisper

### Language-Specific Requirements
- **Korean/Japanese TTS:** eSpeak-NG installation
- **Japanese TTS:** Microsoft Visual C++ Build Tools (for misaki[ja] package)

### Installation Notes
All models are pre-downloaded and included in the demo package. No additional downloads required during execution.

## Offline Verification

**Network Independence Confirmed:**
- ✅ All models run with local weights only
- ✅ No API calls to external services
- ✅ Tested with airplane mode enabled
- ✅ No internet connectivity required post-setup

## Technical Highlights

1. **Multi-Model Integration:** Seamless pipeline combining ASR, TTS, and translation
2. **Language Coverage:** 7 languages supported (EN, ES, FR, ZH, KO, JA)
3. **Quality Optimization:** Voice selection balanced for naturalness and clarity
4. **Resource Efficiency:** Models selected for optimal size/quality trade-off
5. **Extensibility:** Architecture supports additional languages and models

## Special Features

- **Noise Robustness:** Faster-Whisper provides strong performance on varied audio quality
- **Voice Quality:** Natural-sounding synthesis across all supported languages
- **Compact Footprint:** Efficient model selection for mobile deployment
- **Cross-Platform:** Compatible with major operating systems and architectures

## Metadata Schema

Each output includes comprehensive metadata in `metadata.csv`:

```csv
id,task,src_lang,tgt_lang,asr_model,tts_model,translation_or_llm_model,runtime_ms,ran_offline,notes
example_001,tts,en,en,N/A,piper-amy-medium,N/A,1250,true,Clear synthesis
clip_001,sts_echo,es,es,faster-whisper,piper-claude-high,N/A,3400,true,High quality echo
clip_002,sts_translate,fr,en,faster-whisper,piper-amy-medium,gemma-3-1b,5600,true,Accurate translation
```

---

**Demo Status:** ✅ Fully Offline | ✅ Multi-Language
import gradio as gr
import os
import soundfile as sf
import numpy as np
from faster_whisper import WhisperModel 
import time
import tempfile
import zipfile
import sherpa_onnx
from kokoro_onnx import Kokoro
from misaki import ja
from pydub import AudioSegment
import tempfile
from openai import OpenAI
import concurrent.futures
import pandas as pd

# Load STT model
stt_model = WhisperModel("base", device="cpu", compute_type="int8")

# Load TTS models
en_vits_config = sherpa_onnx.OfflineTtsConfig(
    model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(
            model="./models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx",
            lexicon="",
            data_dir="./models/vits-piper-en_US-amy-medium/espeak-ng-data",
            dict_dir="",
            tokens="./models/vits-piper-en_US-amy-medium/tokens.txt",
        ),
        provider="cpu",
        debug=False,
        num_threads=4,
    ),
    rule_fsts="",
    max_num_sentences=1,
)

es_vits_config = sherpa_onnx.OfflineTtsConfig(
    model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(
            model="./models/vits-piper-es_MX-claude-high/es_MX-claude-high.onnx",
            lexicon="",
            data_dir="./models/vits-piper-es_MX-claude-high/espeak-ng-data",
            dict_dir="",
            tokens="./models/vits-piper-es_MX-claude-high/tokens.txt",
        ),
        provider="cpu",
        debug=False,
        num_threads=4,
    ),
    rule_fsts="",
    max_num_sentences=1,
)

zh_cn_vits_config = sherpa_onnx.OfflineTtsConfig(
    model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(
            model="./models/vits-piper-zh_CN-huayan-medium/zh_CN-huayan-medium.onnx",
            lexicon="",
            data_dir="./models/vits-piper-zh_CN-huayan-medium/espeak-ng-data",
            dict_dir="",
            tokens="./models/vits-piper-zh_CN-huayan-medium/tokens.txt",
        ),
        provider="cpu",
        debug=False,
        num_threads=4,
    ),
    rule_fsts="",
    max_num_sentences=1,
)

fr_vits_config = sherpa_onnx.OfflineTtsConfig(
    model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(
            model="./models/vits-piper-fr_FR-siwis-medium/fr_FR-siwis-medium.onnx",
            lexicon="",
            data_dir="./models/vits-piper-fr_FR-siwis-medium/espeak-ng-data",
            dict_dir="",
            tokens="./models/vits-piper-fr_FR-siwis-medium/tokens.txt",
        ),
        provider="cpu",
        debug=False,
        num_threads=4,
    ),
    rule_fsts="",
    max_num_sentences=1,
)

ko_tts = Kokoro("./models/kokoro-v1.0.onnx", "./models/voices-v1.0.bin")
ja_tts = Kokoro("./models/kokoro-v1.0.onnx", "./models/voices-v1.0.bin", vocab_config="./models/config.json")
en_tts = sherpa_onnx.OfflineTts(en_vits_config)
es_tts = sherpa_onnx.OfflineTts(es_vits_config)
fr_tts = sherpa_onnx.OfflineTts(fr_vits_config)
zh_cn_tts = sherpa_onnx.OfflineTts(zh_cn_vits_config)

def merge_wav_files(file_list, output_file=None):
    """Merge multiple wav files into one AudioSegment and return file path."""
    if not file_list:
        return None
    combined = AudioSegment.from_wav(file_list[0])
    for f in file_list[1:]:
        combined += AudioSegment.from_wav(f)
    if output_file:
        combined.export(output_file, format="wav")
        return output_file
    return combined
    

def translate_to_english(texts_for_translation):
    """Uses Ollama and translates transcription"""
    translated_texts = []
   
    client = OpenAI(
        base_url = 'http://localhost:11434/v1',
        api_key='ollama', # required, but unused
    )
   
    for text in texts_for_translation:
        response = client.chat.completions.create(
            model="gemma3:1b",
            messages=[
                {"role": "user", "content": f"Translate '{text}' into English. Respond only with translated text nothing else."}
            ]
        )
        translated_texts.append(response.choices[0].message.content)
    return translated_texts

def clean_translated_text(translated_texts):
    cleaned_texts = []
    for text in translated_texts:
        cleaned = text.strip().strip('"').strip("'").strip('‘’“”')
        cleaned_texts.append(cleaned)
    return cleaned_texts

def run_translation(transcribed_texts, lang):
    if lang != "en" and lang in ["es", "ko", "fr", "ja", "zh"]:
        translation_start_time = time.time()
        translated_texts = translate_to_english(transcribed_texts)
        translated_texts = clean_translated_text(translated_texts)
        translation_end_time = time.time()
        print(f"Translation time: {(translation_end_time-translation_start_time):.2f} seconds")
        print("Translated Text")
        print("-"*50)
        for text in translated_texts:
            print(text)
        print("-"*50)
        return translated_texts
    return []

def preprocess_audio(audio_file):
    """Preprocess audio to 16kHz mono in-memory to avoid disk I/O."""
    try:
        audio_data, sample_rate = sf.read(audio_file)
        if len(audio_data.shape) > 1:
            audio_data = np.mean(audio_data, axis=1)
        if sample_rate != 16000:
            from scipy import signal
            audio_data = signal.resample(audio_data, int(len(audio_data) * 16000 / sample_rate))
        return audio_data
    except Exception as e:
        print("-"*50, "\n", f"Audio preprocessing error: {e}")
        return None

def get_tts_model_name(lang):
    """Get TTS model name based on language"""
    model_map = {
        'en': 'vits-piper-en_US-amy-medium',
        'es': 'vits-piper-es_MX-claude-high',
        'fr': 'vits-piper-fr_FR-siwis-medium',
        'zh': 'vits-piper-zh_CN-huayan-medium',
        'ko': 'kokoro-v1.0',
        'ja': 'kokoro-v1.0'
    }
    return model_map.get(lang, 'unknown')



def create_metadata_csv(metadata_records, task_type, src_lang, output_dir="."):
    """Create or append to metadata.csv file with incremental IDs in the format id-src_lang"""
    if not metadata_records:
        print("No metadata records to save.")
        return None

    # Define the CSV path
    csv_path = os.path.join(output_dir, "metadata.csv")

    try:
        # Prepare DataFrame for new records
        new_df = pd.DataFrame(metadata_records)

        # Check if the CSV file already exists and is non-empty
        start_id = 1
        if os.path.exists(csv_path) and os.path.getsize(csv_path) > 0:
            try:
                # Read existing CSV to get the last ID
                existing_df = pd.read_csv(csv_path)
                if not existing_df.empty and 'id' in existing_df.columns:
                    # Extract the numeric part of the last ID (e.g., '5-en' -> 5)
                    last_id = existing_df['id'].iloc[-1]
                    if isinstance(last_id, str) and '-' in last_id:
                        last_id_num = int(last_id.split('-')[0])
                        start_id = last_id_num + 1
            except pd.errors.EmptyDataError:
                print(f"Warning: {csv_path} is empty or corrupted. Starting IDs from 1.")
            except Exception as e:
                print(f"Warning: Could not read {csv_path}: {e}. Starting IDs from 1.")
        
        # Generate IDs in the format id-src_lang (e.g., 1-en, 2-en)
        new_ids = [f"{i}-{src_lang}" for i in range(start_id, start_id + len(new_df))]
        new_df.insert(0, 'id', new_ids)

        # Append to existing CSV or create new one
        mode = 'a' if os.path.exists(csv_path) and os.path.getsize(csv_path) > 0 else 'w'
        new_df.to_csv(csv_path, mode=mode, index=False, header=not os.path.exists(csv_path) or os.path.getsize(csv_path) == 0)

        print(f"Metadata {'appended to' if mode == 'a' else 'saved to'}: {csv_path}")
        return csv_path

    except Exception as e:
        print(f"Error creating/appending metadata CSV: {e}")
        return None

def transcribe_audio(audio_file):
    """returns array of transcribed texts, transcription, audio language and its probability"""
    print("-"*50, "\n", "Audio file path:", audio_file)
    if not audio_file:
        return "Error: No audio file provided.", None, None, None
    if not os.path.exists(audio_file):
        return f"Error: Audio file {audio_file} does not exist.", None, None, None

    try:
        start_time = time.time()
        transcribed_texts = []
        if audio_file.endswith('.ogg'):
            audio_data = preprocess_audio(audio_file)
            if audio_data is None:
                return "Error: Audio preprocessing failed.", None, None, None
            segments, info = stt_model.transcribe(audio_data, beam_size=5)
        else:
            segments, info = stt_model.transcribe(audio_file, beam_size=5)
        
        top_lang = info.all_language_probs[0][0]
        top_prob = info.all_language_probs[0][1]
        print("-"*50, "\n", f"identified language: {top_lang} with probability {top_prob:.2f}")
        
        transcription = ""
        for segment in segments:
            txt = segment.text.strip()
            if txt:  # Skip empty segments
                transcribed_texts.append(txt)
                print("[%.2fs -> %.2fs] %s" % (segment.start, segment.end, txt))
                transcription += txt + " "
        
        elapsed_time = time.time() - start_time
        print("-"*50, "\n", f"Transcription time: {elapsed_time:.2f} seconds")
        
        return transcription.strip(), transcribed_texts, top_lang, top_prob
    except Exception as e:
        return f"Transcription error: {str(e)}", None, None, None

def text_to_speech(transcribed_texts, lang, src_lang, task_type):
    if not transcribed_texts or not lang:
        return "No text or language provided for TTS.", None
    
    results_text = f"Processed {len(transcribed_texts)} segments in language '{lang}':\n\n"
    all_audio_files = []
    metadata_records = []
    
    try:
        # Map lang to supported codes (normalize if needed)
        start_time_tts = time.time()
        if lang.startswith('zh'):
            lang = 'zh'
        elif lang not in ['en', 'es', 'fr', 'zh', 'ko', 'ja']:
            return f"Unsupported language detected: {lang}. Supported: en, es, fr, zh, ko, ja.", None
        
        for i, text in enumerate(transcribed_texts):
            if not text.strip():
                continue
            
            file_id = f"segment_{i+1}"
            
            start_time = time.time()
            
            if lang == "ko":
                samples, sample_rate = ko_tts.create(text, voice="jf_alpha", speed=1.0, lang="ko")
                out_wav = tempfile.mktemp(suffix=f"_{file_id}.wav")
                sf.write(out_wav, samples, sample_rate)
                all_audio_files.append((file_id, out_wav))
            
            elif lang == "ja":
                g2p = ja.JAG2P()
                result = g2p(text)
                if isinstance(result, tuple):
                    phonemes, _ = result
                else:
                    phonemes = result
                samples, sample_rate = ja_tts.create(phonemes, voice="jf_alpha", speed=1.0, is_phonemes=True)
                out_wav = tempfile.mktemp(suffix=f"_{file_id}.wav")
                sf.write(out_wav, samples, sample_rate)
                all_audio_files.append((file_id, out_wav))
            
            else :
                if lang == "en":
                    tts = en_tts
                elif lang == "es":
                    tts = es_tts
                elif lang == "fr":
                    tts = fr_tts
                elif lang == "zh":
                    tts = zh_cn_tts
                else:
                    results_text += f"{i+1}. Skipped \"{text}\" (unsupported language: {lang})\n"
                
                audio = tts.generate(text, speed=0.8)
                out_wav = tempfile.mktemp(suffix=f"_{file_id}.wav")
                sf.write(out_wav, audio.samples, audio.sample_rate)
                all_audio_files.append((file_id, out_wav))
            
            end_time = time.time()
            print(f"Audio for {text[:50]} is generated in {end_time - start_time}")
            

            metadata_records.append({
                'task': task_type,
                'src_lang': src_lang,
                'tgt_lang': 'en' if task_type == 'sts_translate' else lang,
                'asr_model': 'whisper-base',
                'tts_model': get_tts_model_name(lang),
                'translation_or_llm_model': 'gemma3:1b' if task_type == 'sts_translate' else '',
                'runtime_ms': int((end_time - start_time) * 1000),
                'ran_offline': True,
                'notes': f'Generated from: {text[:50]}...'
            })
            results_text += f"{i+1}. \"{text}\" [{lang}] → {file_id}.wav ({end_time - start_time:.2f}s)\n"
           
        # create_metadata_csv(metadata_records, task_type, src_lang)    
        
        
        elapsed_time_tts = time.time() - start_time_tts
        print("-"*50, "\n", f"\nTotal TTS processing time: {elapsed_time_tts:.2f} seconds")
        # Create ZIP if any audios generated
        zip_path = None
        merged_path = None
        if all_audio_files:
            zip_path = tempfile.mktemp(prefix="tts_segments_", suffix=".zip")
            with zipfile.ZipFile(zip_path, "w") as zipf:
                for file_id, file_path in all_audio_files:
                    zipf.write(file_path, f"{file_id}.wav")
            merged_path = tempfile.mktemp(prefix="tts_merged_", suffix=".wav")
            merge_wav_files([f for _, f in all_audio_files], output_file=merged_path)
        return results_text, merged_path
    
    except Exception as e:
        return f"Error in TTS processing: {e}", None

def handle_microphone_input(sample_rate, audio_data):
    """Handle microphone input and convert to temporary file."""
    try:
        # Ensure audio_data is numpy array with proper dtype
        if isinstance(audio_data, list):
            audio_data = np.array(audio_data)
        
        # Normalize audio data if it's in int format
        if audio_data.dtype == np.int16:
            audio_data = audio_data.astype(np.float32) / 32768.0
        elif audio_data.dtype == np.int32:
            audio_data = audio_data.astype(np.float32) / 2147483648.0
        
        # Create temporary file
        temp_audio_file = tempfile.mktemp(suffix=".wav")
        
        # Write audio data to file
        sf.write(temp_audio_file, audio_data, sample_rate)
        
        return temp_audio_file
    except Exception as e:
        print(f"Error handling microphone input: {e}")
        return None

def process_pipeline(audio_input):
    start_time = time.time()
    temp_audio_file = None
    cleanup_temp = False

    try:
        # Handle different audio input types
        if audio_input is None:
            return "Error: No audio input provided.", "N/A", "N/A", "No audio to process.", None, "Error: No audio to translate", "No audio to process.", None
        
        # Check if it's microphone input (tuple format)
        if isinstance(audio_input, tuple) and len(audio_input) == 2:
            sample_rate, audio_data = audio_input
            print(f"Processing microphone input: sample_rate={sample_rate}, data_shape={audio_data.shape if hasattr(audio_data, 'shape') else 'unknown'}")
            
            temp_audio_file = handle_microphone_input(sample_rate, audio_data)
            if temp_audio_file is None:
                return "Error: Failed to process microphone input.", "N/A", "N/A", "Microphone processing failed.", None, "Error: No audio to translate", "No audio to process.", None
            cleanup_temp = True
        else:
            # File upload input
            temp_audio_file = audio_input
            print(f"Processing uploaded file: {temp_audio_file}")
        
        # Verify file exists
        if not temp_audio_file or not os.path.exists(temp_audio_file):
            return "Error: Audio file not found.", "N/A", "N/A", "File not accessible.", None, "Error: No audio to translate", "No audio to process.", None
        
        # Process transcription
        transcription, transcribed_texts, lang, prob = transcribe_audio(temp_audio_file)

        if not transcribed_texts:
            return "No Transcription found", lang.upper() if lang else "N/A", f"{prob:.2f}" if prob else "N/A", "No TTS available for transcription", None, "No translation found", "No TTS available for translation", None
        
        
        with concurrent.futures.ThreadPoolExecutor() as executor:
            translation_future = executor.submit(run_translation, transcribed_texts, lang)
            tts_future = executor.submit(text_to_speech, transcribed_texts, lang, lang, "sts_echo")
        
            tts_results_transcription, merge_path_transcription = tts_future.result()
            translated_texts = translation_future.result()  # Wait for translation to complete

        # echo audio
        # if lang == 'en':
        #     return transcription, lang.upper() if lang else "N/A", f"{prob:.2f}" if prob else "N/A", tts_results_transcription, merge_path_transcription, "No traslation required", "No translation required", None
        
        
        if not translated_texts:
            return transcription, lang.upper() if lang else "N/A", f"{prob:.2f}" if prob else "N/A", tts_results_transcription, merge_path_transcription, "No translation found", "No TTS available for translation", None
        
        # translated english audio
        tts_results_translation, merge_path_translation = text_to_speech(translated_texts, 'en', lang, "sts_translate")
        
        elapsed_time = time.time() - start_time
        print("-"*50, "\n", f"Total pipeline time: {elapsed_time:.2f} seconds")
        
        return transcription, lang.upper() if lang else "N/A", f"{prob:.2f}" if prob else "N/A", tts_results_transcription, merge_path_transcription, "".join(translated_texts).strip(), tts_results_translation, merge_path_translation
    
    except Exception as e:
        print(f"Pipeline error: {e}")
        return f"Pipeline error: {str(e)}", "ERROR", "0.00", "Processing failed.", None, f"Pipeline error: {str(e)}", "Processing failed.", None
    
    finally:
        # Clean up temporary file if created for microphone input
        if cleanup_temp and temp_audio_file and os.path.exists(temp_audio_file):
            try:
                os.remove(temp_audio_file)
            except Exception as e:
                print(f"Warning: Could not remove temporary file {temp_audio_file}: {e}")

def main():
    custom_css = """
    body {
        background-color: #1a1a1a;
        color: #e0e0e0;
    }
    .container {
        max-width: 900px;
        margin: 20px auto;
        padding: 20px;
        background: #2a2a2a;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.5);
    }
    .input-section, .output-section {
        margin: 10px 0;
        padding: 15px;
        background: #333;
        border-radius: 5px;
        text-align: center;
    }
    .gr-button {
        background: #ff4444;
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 5px;
        font-size: 16px;
        cursor: pointer;
    }
    .gr-button:hover {
        background: #cc0000;
    }
    .gr-textbox {
        background: #444;
        color: #e0e0e0;
        border: 1px solid #555;
        border-radius: 5px;
    }
    .language-label {
        color: #ffffff;
        font-size: 16px;
        font-weight: 500;
        margin-bottom: 10px;
    }
    footer {
        display: none !important;
    }
    """
    
    with gr.Blocks(css=custom_css, title="STT to TTS Pipeline") as demo:
        gr.Markdown("# 🗣️ Audio Transcription to Speech Pipeline")
        gr.Markdown("Record or upload audio, transcribe it to text (with auto-detected language), translate to English if needed, and generate speech.")
        
        # with gr.Accordion("Instructions", open=True):
        gr.Markdown("""
        **How to use:**
        1. Record or upload audio.
        2. Click 'Process Pipeline' to transcribe, translate to english and generate speech.
        
        **Supported audio formats:** MP3, WAV, M4A, FLAC, OGG
        **Supported languages (auto-detected):** English (en), Spanish (es), French (fr), Chinese (zh), Korean (ko), Japanese (ja)
        """)
        
        with gr.Column():
            audio_input = gr.Audio(
                label="Record or Upload Audio",
                elem_classes="input-section"
            )
            
            process_btn = gr.Button("Process Pipeline", elem_classes="gr-button")
        
        #detected language and its probability
        with gr.Row():
            detected_lang = gr.Textbox(
                label="Detected Language",
                placeholder="Detected language...",
                lines = 1,
                interactive=False
            )
            lang_prob = gr.Textbox(
                label="Language Probability",
                placeholder="Probability...",
                lines = 1,
                interactive=False
            )
        
        # STT Outputs
        with gr.Row():
            transcription_output = gr.Textbox(
                label="Transcribed Text",
                placeholder="Transcribed text will appear here...",
                lines=5,
                elem_classes="output-section"
            )
           
            translation_output = gr.Textbox(
                label="Translated Text",
                placeholder="Translated text will appear here...",
                lines=5,
                elem_classes="output-section"
            )

        
        # TTS Outputs
        tts_results_transcription = gr.Textbox(
            label="TTS Processing Results for transcription",
            interactive=False,
            lines=6,
            elem_classes="output-section"
        )

        merged_audio_transcription = gr.Audio(label="STS echo audio", type="filepath")
        
        tts_results_translation = gr.Textbox(
            label="TTS Processing Results for translation",
            interactive=False,
            lines=6,
            elem_classes="output-section"
        )

        merge_path_translation = gr.Audio(label="STS translated Audio", type="filepath")

        process_btn.click(
            fn=process_pipeline,
            inputs=[audio_input],
            outputs=[
                transcription_output, detected_lang, lang_prob, tts_results_transcription, merged_audio_transcription, translation_output, tts_results_translation, merge_path_translation
            ]
        )
    
    demo.launch(share=True)

if __name__ == "__main__":
    main()
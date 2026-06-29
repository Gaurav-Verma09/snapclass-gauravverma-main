from resemblyzer import VoiceEncoder, preprocess_wav
import json
import numpy as np
import io
import librosa
import streamlit as st


@st.cache_resource
def load_voice_encoder():
    return VoiceEncoder()

def get_voice_embedding(audio_bytes):
    try:
        encoder=load_voice_encoder()

        audio,sr=librosa.load(io.BytesIO(audio_bytes),sr=16000)
        wav=preprocess_wav(audio)
        embedding=encoder.embed_utterance(wav)
        return embedding.tolist()
    except Exception as e:
        st.error(f'Voice recognition error: {e}')
        return None


def _as_embedding_array(embedding):
    if embedding is None:
        return None
    if isinstance(embedding, str):
        try:
            embedding=json.loads(embedding)
        except json.JSONDecodeError:
            return None
    try:
        vector=np.asarray(embedding, dtype=np.float32)
    except (TypeError, ValueError):
        return None
    if vector.ndim != 1 or vector.size == 0:
        return None
    norm=np.linalg.norm(vector)
    if norm == 0:
        return None
    return vector / norm
    
def identify_speaker(new_embedding, candidates_dict, threshold=0.65):
    new_embedding=_as_embedding_array(new_embedding)
    if new_embedding is None or not candidates_dict:
        return None, 0.0
    
    best_sid=None
    best_score=-1.0

    for sid, stored_embedding in candidates_dict.items():
        stored_embedding=_as_embedding_array(stored_embedding)
        if stored_embedding is not None:
            similarity = float(np.dot(new_embedding, stored_embedding))
            if similarity>best_score:
                best_score=similarity
                best_sid=sid
    if best_score>=threshold:
        return best_sid, best_score
    return None, 0.0
    


def process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65):

    try:
        encoder=load_voice_encoder()

        audio, sr=librosa.load(io.BytesIO(audio_bytes), sr=16000, mono=True)
        if audio.size == 0:
            st.warning('Recorded audio was empty.')
            return {}

        segments = librosa.effects.split(audio, top_db=30)
        usable_segments=[
            (start, end)
            for start, end in segments
            if (end-start) >= sr*0.5
        ]
        if not usable_segments and audio.size >= sr*0.5:
            usable_segments=[(0, len(audio))]

        identified_results={}

        for start, end in usable_segments:
            segment_audio = audio[start:end]
            wav = preprocess_wav(segment_audio)
            embedding= encoder.embed_utterance(wav)


            sid,score=identify_speaker(embedding, candidates_dict, threshold)

            if sid:
                if sid not in identified_results or score > identified_results[sid]:
                    identified_results[sid]=score

        return identified_results
    except Exception as e:
        st.error(f'Bulk audio processing error: {e}')
        return {}
    

    

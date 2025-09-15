import os
import logging
from elevenlabs import save
from elevenlabs.client import ElevenLabs
from config import (
    ELEVENLABS_API_KEY,
    ELEVENLABS_VOICE_SARAH,
    ELEVENLABS_VOICE_TONY,
    ELEVENLABS_VOICE_BRIAN
)

logger = logging.getLogger(__name__)

class VoiceGenerator:
    def __init__(self):
        """Initialize ElevenLabs client and voice mapping"""
        self.client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
        self.voice_mapping = {
            'Sarah': ELEVENLABS_VOICE_SARAH,
            'Tony': ELEVENLABS_VOICE_TONY,
            'Brian': ELEVENLABS_VOICE_BRIAN
        }
        logger.info("VoiceGenerator initialized")
    
    def generate_audio(self, text, speaker, output_path):
        """Generate audio file for a single speaker"""
        try:
            # Get voice ID for speaker
            voice_id = self.voice_mapping.get(speaker)
            if not voice_id:
                raise ValueError(f"Unknown speaker: {speaker}")
            
            # Clean text - remove stage directions and brackets
            clean_text = self._clean_text(text)
            if not clean_text.strip():
                logger.warning(f"No speakable text found for {speaker}: {text}")
                return None
            
            logger.info(f"Generating audio for {speaker}: {clean_text[:50]}...")
            
            # Generate audio
            audio_iterator = self.client.text_to_speech.convert(
                voice_id=voice_id,
                text=clean_text,
                model_id="eleven_multilingual_v2",
                output_format="mp3_44100_128"
            )
            
            # Convert iterator to bytes
            audio = b''.join(audio_iterator)
            
            # Save audio file
            save(audio, output_path)
            logger.info(f"Audio saved to: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to generate audio for {speaker}: {str(e)}")
            return None
    
    def _clean_text(self, text):
        """Remove stage directions and clean text for TTS"""
        import re
        
        # Remove stage directions in brackets [like this]
        clean_text = re.sub(r'\[.*?\]', '', text)
        
        # Remove extra whitespace and normalize
        clean_text = ' '.join(clean_text.split())
        
        return clean_text.strip()
    
    def generate_full_podcast(self, script_data, output_dir):
        """Generate audio files for entire podcast script"""
        logger.info("Starting full podcast audio generation")
        
        # Create audio output directory
        audio_dir = os.path.join(output_dir, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        
        # Get script info
        script = script_data.get('script', [])
        if not script:
            logger.error("No script found in script_data")
            return []
        
        # Generate individual audio segments
        audio_files = []
        for i, line in enumerate(script):
            speaker = line.get('speaker', 'Unknown')
            text = line.get('line', '')
            
            if not text.strip():
                continue
            
            # Generate filename
            timestamp = line.get('t', f'{i:03d}')
            filename = f"{speaker.lower()}_{timestamp.replace(':', '')}.mp3"
            output_path = os.path.join(audio_dir, filename)
            
            # Generate audio
            audio_file = self.generate_audio(text, speaker, output_path)
            if audio_file:
                audio_files.append({
                    'speaker': speaker,
                    'timestamp': timestamp,
                    'file_path': audio_file,
                    'original_text': text
                })
        
        logger.info(f"Generated {len(audio_files)} audio segments")
        return audio_files
    
    def merge_podcast_audio(self, audio_files, output_dir, add_silence=True):
        """
        Merge all generated audio segments into a single podcast file
        
        Args:
            audio_files: List of audio file dictionaries from generate_full_podcast
            output_dir: Directory to save the merged audio
            add_silence: Whether to add silence between segments (default: True)
        
        Returns:
            Path to merged podcast file or None if failed
        """
        if not audio_files:
            logger.error("No audio files provided for merging")
            return None
        
        logger.info(f"Merging {len(audio_files)} audio segments into single podcast")
        
        try:
            from audio_merger import merge_audio_files_ffmpeg, validate_merged_audio
            
            # Generate output filename with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"podcast_full_{timestamp}.mp3"
            output_path = os.path.join(output_dir, output_filename)
            
            # Choose silence duration based on setting
            silence_ms = 500 if add_silence else 0
            
            # Merge audio files
            merged_file = merge_audio_files_ffmpeg(audio_files, output_path, silence_ms)
            
            # Validate the merged file
            if validate_merged_audio(merged_file, len(audio_files)):
                logger.info(f"Successfully merged podcast: {merged_file}")
                return merged_file
            else:
                logger.error("Merged audio validation failed")
                return None
                
        except Exception as e:
            logger.error(f"Failed to merge podcast audio: {str(e)}")
            return None
    
    def get_podcast_stats(self, audio_files):
        """
        Get statistics about the generated podcast
        
        Args:
            audio_files: List of audio file dictionaries
        
        Returns:
            Dictionary with podcast statistics
        """
        if not audio_files:
            return {}
        
        try:
            from audio_merger import get_audio_duration
            
            total_duration = 0
            speaker_stats = {}
            
            for audio_file in audio_files:
                # Get duration
                duration = get_audio_duration(audio_file['file_path'])
                total_duration += duration
                
                # Count by speaker
                speaker = audio_file['speaker']
                if speaker not in speaker_stats:
                    speaker_stats[speaker] = {'count': 0, 'duration': 0}
                
                speaker_stats[speaker]['count'] += 1
                speaker_stats[speaker]['duration'] += duration
            
            return {
                'total_segments': len(audio_files),
                'total_duration': total_duration,
                'speaker_breakdown': speaker_stats,
                'average_segment_duration': total_duration / len(audio_files) if audio_files else 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get podcast stats: {str(e)}")
            return {}

# Create instance for easy import
voice_generator = VoiceGenerator()
import subprocess
import os
import logging
from pathlib import Path
from typing import List, Dict

logger = logging.getLogger(__name__)

def merge_audio_files_ffmpeg(audio_files: List[Dict], output_path: str, add_silence_ms: int = 500) -> str:
    """
    Merge audio files using FFmpeg with optional silence between segments
    
    Args:
        audio_files: List of dictionaries with 'file_path', 'speaker', 'timestamp' keys
        output_path: Path where merged audio will be saved
        add_silence_ms: Milliseconds of silence to add between segments (default: 500ms)
    
    Returns:
        Path to merged audio file
    """
    logger.info(f"Starting audio merge of {len(audio_files)} segments")
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Sort audio files by timestamp to ensure correct order
    sorted_audio = sorted(audio_files, key=lambda x: x.get('timestamp', '00:00'))
    
    # Create temporary concat file for FFmpeg
    concat_file = os.path.join(os.path.dirname(output_path), 'concat_list.txt')
    
    try:
        # Write concat file with audio paths and silence
        with open(concat_file, 'w') as f:
            for i, audio_file in enumerate(sorted_audio):
                file_path = audio_file['file_path']
                
                # Verify file exists
                if not os.path.exists(file_path):
                    logger.warning(f"Audio file not found: {file_path}")
                    continue
                
                # Add audio file
                f.write(f"file '{file_path}'\n")
                
                # Add silence between segments (except after the last one)
                if i < len(sorted_audio) - 1 and add_silence_ms > 0:
                    # Create a temporary silent audio segment
                    silence_duration = add_silence_ms / 1000.0  # Convert to seconds
                    f.write(f"file 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEARKwAAIhYAQACABAAZGF0YQAAAAA='\n")
                    # Alternative: use FFmpeg's silence generator
                    # We'll use the filter method instead
        
        # FFmpeg command to concatenate and process audio
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', concat_file,
            '-af', f'loudnorm=I=-16:LRA=11:TP=-1.5,apad=pad_dur={add_silence_ms/1000}',  # Normalize and add padding
            '-codec:a', 'libmp3lame',
            '-b:a', '128k',
            '-ar', '44100',  # Set sample rate
            '-y',  # Overwrite output file
            output_path
        ]
        
        logger.info(f"Executing FFmpeg command: {' '.join(cmd)}")
        
        # Run FFmpeg
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            check=False
        )
        
        if result.returncode != 0:
            logger.error(f"FFmpeg failed with return code {result.returncode}")
            logger.error(f"FFmpeg stderr: {result.stderr}")
            raise subprocess.CalledProcessError(result.returncode, cmd, result.stderr)
        
        # Check if output file was created
        if not os.path.exists(output_path):
            raise FileNotFoundError(f"Merged audio file was not created: {output_path}")
        
        # Get file size for confirmation
        file_size = os.path.getsize(output_path)
        logger.info(f"Successfully merged audio: {output_path} ({file_size} bytes)")
        
        return output_path
        
    except Exception as e:
        logger.error(f"Audio merging failed: {str(e)}")
        raise
    
    finally:
        # Clean up temporary files
        cleanup_temp_files(os.path.dirname(output_path))
        if os.path.exists(concat_file):
            os.remove(concat_file)
            logger.debug(f"Cleaned up temporary file: {concat_file}")

def merge_audio_files_simple(audio_files: List[Dict], output_path: str) -> str:
    """
    Simple merge without silence gaps - faster processing
    
    Args:
        audio_files: List of audio file dictionaries
        output_path: Output file path
    
    Returns:
        Path to merged audio file
    """
    logger.info(f"Starting simple audio merge of {len(audio_files)} segments")
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Sort by timestamp
    sorted_audio = sorted(audio_files, key=lambda x: x.get('timestamp', '00:00'))
    
    # Create concat file
    concat_file = os.path.join(os.path.dirname(output_path), 'concat_list.txt')
    
    try:
        with open(concat_file, 'w') as f:
            for audio_file in sorted_audio:
                if os.path.exists(audio_file['file_path']):
                    f.write(f"file '{audio_file['file_path']}'\n")
        
        # Simple FFmpeg concat
        cmd = [
            'ffmpeg', '-f', 'concat', '-safe', '0',
            '-i', concat_file,
            '-c', 'copy',  # No re-encoding for speed
            '-y', output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        logger.info(f"Simple merge completed: {output_path}")
        return output_path
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Simple merge failed: {e.stderr}")
        raise
    
    finally:
        cleanup_temp_files(os.path.dirname(output_path))
        if os.path.exists(concat_file):
            os.remove(concat_file)

def get_audio_duration(file_path: str) -> float:
    """
    Get audio duration in seconds using FFprobe
    
    Args:
        file_path: Path to audio file
    
    Returns:
        Duration in seconds
    """
    try:
        cmd = [
            'ffprobe', '-v', 'quiet', '-show_entries', 
            'format=duration', '-of', 'csv=p=0', file_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        duration = float(result.stdout.strip())
        
        return duration
        
    except (subprocess.CalledProcessError, ValueError) as e:
        logger.warning(f"Could not get duration for {file_path}: {e}")
        return 0.0

def validate_merged_audio(output_path: str, expected_segments: int) -> bool:
    """
    Validate that merged audio file is valid
    
    Args:
        output_path: Path to merged audio file
        expected_segments: Number of segments that were merged
    
    Returns:
        True if validation passes
    """
    if not os.path.exists(output_path):
        logger.error(f"Merged audio file not found: {output_path}")
        return False
    
    # Check file size (should be > 1KB)
    file_size = os.path.getsize(output_path)
    if file_size < 1024:
        logger.error(f"Merged audio file too small: {file_size} bytes")
        return False
    
    # Check duration
    duration = get_audio_duration(output_path)
    if duration < 1.0:  # Should be at least 1 second
        logger.error(f"Merged audio duration too short: {duration} seconds")
        return False
    
    logger.info(f"Audio validation passed: {duration:.1f}s, {file_size} bytes")
    return True

def cleanup_temp_files(directory: str):
    """
    Clean up temporary files in the given directory
    
    Args:
        directory: Directory to clean up
    """
    temp_patterns = ['concat_list.txt', '*.tmp', '*.temp']
    
    try:
        for pattern in temp_patterns:
            if '*' in pattern:
                import glob
                for file_path in glob.glob(os.path.join(directory, pattern)):
                    if os.path.exists(file_path):
                        os.remove(file_path)
                        logger.debug(f"Cleaned up temporary file: {file_path}")
            else:
                file_path = os.path.join(directory, pattern)
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.debug(f"Cleaned up temporary file: {file_path}")
                    
    except Exception as e:
        logger.warning(f"Could not clean up temporary files in {directory}: {e}")

def cleanup_audio_segments(audio_dir: str, keep_merged: bool = True):
    """
    Clean up individual audio segments after merging
    
    Args:
        audio_dir: Directory containing audio segments
        keep_merged: Whether to keep individual segments (default: True)
    """
    if not keep_merged:
        try:
            import shutil
            if os.path.exists(audio_dir):
                shutil.rmtree(audio_dir)
                logger.info(f"Cleaned up audio segments directory: {audio_dir}")
        except Exception as e:
            logger.warning(f"Could not clean up audio directory {audio_dir}: {e}")
    else:
        logger.debug(f"Keeping audio segments in: {audio_dir}")
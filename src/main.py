#!/usr/bin/env python3

import sys
import os
import logging
import click
from datetime import datetime

# Add src directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import validate_config, validate_audio_config
from researcher import researcher
from scriptwriter import scriptwriter
from voice_generator import voice_generator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def print_banner():
    """Print application banner"""
    print("\n" + "="*60)
    print("🎙️  AUDORAPOD")
    print("="*60)
    print("Generate podcast scripts from any topic using AI research")
    print("="*60 + "\n")

def get_topic_input():
    """Get topic input from user"""
    print("📝 Enter your podcast topic (1-2 sentences):")
    print("   Example: 'Latest developments in artificial intelligence'")
    print("   Example: 'Impact of remote work on productivity'\n")
    
    topic = input("Topic: ").strip()
    
    if not topic:
        print("❌ Topic cannot be empty!")
        return None
    
    if len(topic) < 10:
        print("❌ Please provide a more detailed topic (at least 10 characters)")
        return None
    
    return topic

def confirm_topic(topic):
    """Confirm topic with user"""
    print(f"\n📋 Topic: {topic}")
    confirm = input("\nProceed with this topic? (y/n): ").strip().lower()
    return confirm in ['y', 'yes']

@click.command()
@click.option('--topic', '-t', help='Podcast topic (optional, will prompt if not provided)')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--audio', '-a', is_flag=True, help='Generate audio using ElevenLabs TTS')
@click.option('--cleanup', '-c', is_flag=True, help='Clean up audio segments after merging')
@click.option('--duration', '-d', default=5, type=int, help='Podcast duration in minutes (default: 5)')
def main(topic, verbose, audio, cleanup, duration):
    """Audorapod - Create podcast scripts from any topic"""
    
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Validate configuration
        print("🔧 Validating configuration...")
        validate_config()
        print("✅ Configuration validated successfully")
        
        print_banner()
        
        # Get topic from user if not provided
        if not topic:
            topic = get_topic_input()
            if not topic:
                return
        
        # Validate duration
        if duration < 1 or duration > 60:
            print("❌ Duration must be between 1 and 60 minutes")
            return
        
        print(f"\n🚀 Starting podcast generation for: {topic}")
        print(f"⏱️  Target duration: {duration} minutes")
        print("⏱️  This may take a few minutes...\n")
        
        # Step 1: Research
        print("🔍 Step 1: Researching topic...")
        print("   • Searching multiple sources with Exa.AI")
        print("   • Analyzing and synthesizing information")
        print("   • Generating research dossier")
        
        research_data = researcher.perform_research(topic)
        research_file = researcher.save_research(research_data, topic)
        
        print(f"✅ Research completed! Saved to: {research_file}")
        
        # Show research summary
        raw_research = research_data.get('raw_research', research_data)
        if 'executive_summary' in raw_research:
            print(f"\n📊 Research Summary: {raw_research['executive_summary']}")
        
        # Show synthesis summary
        synthesized = research_data.get('synthesized', {})
        if synthesized.get('key_themes'):
            theme_count = len(synthesized['key_themes'])
            insight_count = len(synthesized.get('critical_insights', []))
            print(f"🔍 Synthesis: {theme_count} key themes, {insight_count} critical insights identified")
        
        # Step 2: Script Generation
        print(f"\n✍️  Step 2: Generating podcast script...")
        print("   • Processing research findings")
        print("   • Creating conversational script")
        print("   • Formatting for podcast production")
        
        script_data = scriptwriter.generate_script(topic, research_data, duration)
        script_json_file = scriptwriter.save_script(script_data, topic)
        script_text_file = scriptwriter.export_script_text(script_data, topic)
        
        print(f"✅ Script generated successfully!")
        
        # Show results
        print(f"\n🎉 PODCAST GENERATION COMPLETE!")
        print(f"📄 Files created:")
        print(f"   • Research Data: {research_file}")
        print(f"   • Script (JSON):  {script_json_file}")
        print(f"   • Script (Text):  {script_text_file}")
        
        # Show script summary
        if script_data.get('title'):
            print(f"\n🎙️  Podcast Title: {script_data['title']}")
        if script_data.get('logline'):
            print(f"📝 Description: {script_data['logline']}")
        
        script_length = len(script_data.get('script', []))
        print(f"⏱️  Script Length: {script_length} dialogue segments")
        
        # Step 3: Audio Generation (if requested)
        if audio:
            print(f"\n🎙️  Step 3: Generating audio...")
            print("   • Processing script dialogue")
            print("   • Generating voice segments")
            print("   • Creating audio files")
            
            try:
                # Validate audio configuration
                validate_audio_config()
                
                # Generate audio files
                audio_files = voice_generator.generate_full_podcast(script_data, os.path.dirname(script_text_file))
                
                if audio_files:
                    print(f"✅ Audio generation completed!")
                    print(f"📁 Audio files created: {len(audio_files)} segments")
                    
                    # Show audio file locations
                    audio_dir = os.path.join(os.path.dirname(script_text_file), "audio")
                    print(f"📂 Audio directory: {audio_dir}")
                    
                    # List first few audio files
                    for i, audio_file in enumerate(audio_files[:3]):
                        print(f"   • {audio_file['speaker']}: {os.path.basename(audio_file['file_path'])}")
                    
                    if len(audio_files) > 3:
                        print(f"   • ... and {len(audio_files) - 3} more segments")
                    
                    # Get podcast statistics
                    stats = voice_generator.get_podcast_stats(audio_files)
                    if stats:
                        print(f"\n📊 Podcast Statistics:")
                        print(f"   • Total Duration: {stats['total_duration']:.1f} seconds")
                        print(f"   • Average Segment: {stats['average_segment_duration']:.1f} seconds")
                        for speaker, data in stats['speaker_breakdown'].items():
                            print(f"   • {speaker}: {data['count']} segments, {data['duration']:.1f}s")
                    
                    # Step 4: Merge Audio Files
                    print(f"\n🎵 Step 4: Merging audio segments...")
                    print("   • Combining all segments into single file")
                    print("   • Adding silence between segments")
                    print("   • Normalizing audio levels")
                    
                    merged_file = voice_generator.merge_podcast_audio(
                        audio_files, 
                        os.path.dirname(script_text_file)
                    )
                    
                    if merged_file:
                        print(f"✅ Audio merging completed!")
                        print(f"🎧 Complete podcast: {os.path.basename(merged_file)}")
                        print(f"📂 Location: {merged_file}")
                        
                        # Optional cleanup of audio segments
                        if cleanup:
                            print(f"\n🧹 Cleaning up audio segments...")
                            from audio_merger import cleanup_audio_segments
                            cleanup_audio_segments(audio_dir, keep_merged=False)
                            print(f"✅ Cleanup completed!")
                        
                        print(f"\n🎉 READY TO LISTEN!")
                    else:
                        print("❌ Audio merging failed")
                        print(f"🎧 Individual segments available in: {audio_dir}")
                else:
                    print("❌ No audio files were generated")
                    
            except Exception as e:
                logger.error(f"Audio generation failed: {str(e)}")
                print(f"❌ Audio generation failed: {str(e)}")
                if verbose:
                    import traceback
                    traceback.print_exc()
        
        print(f"\n📖 Open {script_text_file} to review your podcast script!")
        print("🎬 Ready for podcast production!\n")
        
    except KeyboardInterrupt:
        print("\n❌ Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        print(f"\n❌ Error: {str(e)}")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
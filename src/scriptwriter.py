import json
import logging
from datetime import datetime
from azure_llm import get_llm_client

logger = logging.getLogger(__name__)

class PodcastScriptWriter:
    def __init__(self):
        pass
    
    def generate_script(self, topic, research_data, duration=5):
        """Generate podcast script from research data"""
        logger.info(f"Generating podcast script for topic: {topic} (duration: {duration} minutes)")
        
        # Load the scriptwriter prompt template
        try:
            import os
            prompt_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                'prompts', 
                'scriptwriter.md'
            )
            with open(prompt_path, 'r') as f:
                prompt_template = f.read()
        except FileNotFoundError:
            logger.error("scriptwriter.md not found in prompts/ directory")
            raise
        
        # Prepare current date/time
        now_long = datetime.now().strftime("%B %d, %Y")
        
        # Extract synthesized data for script generation
        synthesized_data = research_data.get('synthesized', {})
        raw_research = research_data.get('raw_research', research_data)
        
        # Replace placeholders in the prompt
        prompt = prompt_template.replace('{{TOPIC}}', topic)
        prompt = prompt.replace('{{NOW_LONG}}', now_long)
        prompt = prompt.replace('{{DURATION}}', str(duration))
        prompt = prompt.replace('{{RESEARCH_JSON}}', json.dumps(synthesized_data, indent=2))
        
        logger.info("Sending script generation request to Azure LLM")
        
        try:
            llm_client = get_llm_client()
            script_data = llm_client.generate_json_response(prompt, max_tokens=20000)
            logger.info("Successfully generated podcast script")
            
            # Validate script structure
            self._validate_script(script_data)
            
            return script_data
            
        except Exception as e:
            logger.error(f"Failed to generate podcast script: {str(e)}")
            raise
    
    def _validate_script(self, script_data):
        """Validate that the script contains required fields"""
        required_fields = ['title', 'logline', 'rundown', 'script']
        
        for field in required_fields:
            if field not in script_data:
                raise ValueError(f"Generated script missing required field: {field}")
        
        if not isinstance(script_data.get('script'), list):
            raise ValueError("Script field must be a list of dialogue entries")
        
        logger.info("Script validation passed")
    
    def save_script(self, script_data, topic):
        """Save script data to output directory"""
        import os
        output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_topic = safe_topic.replace(' ', '_')
        
        filename = os.path.join(output_dir, f"script_{safe_topic}_{timestamp}.json")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(script_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Script saved to {filename}")
        return filename
    
    def export_script_text(self, script_data, topic):
        """Export script as readable text format"""
        import os
        output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_topic = safe_topic.replace(' ', '_')
        
        filename = os.path.join(output_dir, f"script_{safe_topic}_{timestamp}.txt")
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"PODCAST SCRIPT: {script_data.get('title', topic)}\n")
            f.write(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}\n")
            f.write("=" * 60 + "\n\n")
            
            f.write(f"LOGLINE: {script_data.get('logline', '')}\n\n")
            
            # Write rundown
            f.write("RUNDOWN:\n")
            for segment in script_data.get('rundown', []):
                f.write(f"  {segment.get('segment', '')}: {segment.get('approx', '')}\n")
            f.write("\n" + "-" * 40 + "\n\n")
            
            # Write script dialogue
            f.write("SCRIPT:\n\n")
            for line in script_data.get('script', []):
                time_marker = line.get('t', '00:00')
                speaker = line.get('speaker', 'Unknown')
                dialogue = line.get('line', '')
                f.write(f"[{time_marker}] {speaker}: {dialogue}\n\n")
        
        logger.info(f"Readable script exported to {filename}")
        return filename

# Create instance for easy import
scriptwriter = PodcastScriptWriter()
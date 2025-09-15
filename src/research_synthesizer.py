import json
import logging
from azure_llm import get_llm_client
from prompt_loader import load_prompt

logger = logging.getLogger(__name__)

class ResearchSynthesizer:
    def __init__(self):
        pass
    
    def synthesize_for_script(self, research_data, topic):
        """Convert raw research data into script-ready insights"""
        logger.info(f"Synthesizing research for topic: {topic}")
        
        # Build synthesis prompt
        synthesis_prompt = self._build_synthesis_prompt(research_data, topic)
        
        try:
            llm_client = get_llm_client()
            synthesized_data = llm_client.generate_json_response(synthesis_prompt, max_tokens=10000)
            logger.info("Successfully synthesized research data")
            
            # Validate synthesis structure
            self._validate_synthesis(synthesized_data)
            
            return synthesized_data
            
        except Exception as e:
            logger.error(f"Failed to synthesize research: {str(e)}")
            raise
    
    def _build_synthesis_prompt(self, research_data, topic):
        """Build the synthesis prompt for the LLM"""
        
        prompt = load_prompt(
            'synthesis', 
            topic=topic,
            research_json=json.dumps(research_data, indent=2)
        )
        
        return prompt
    
    def _validate_synthesis(self, synthesis_data):
        """Validate that synthesis contains required fields"""
        required_fields = [
            'topic', 'key_themes', 'critical_insights', 
            'consensus_vs_debate', 'narrative_threads', 
            'conversation_hooks', 'script_priorities'
        ]
        
        for field in required_fields:
            if field not in synthesis_data:
                raise ValueError(f"Synthesis missing required field: {field}")
        
        # Validate themes have required structure
        if not isinstance(synthesis_data.get('key_themes'), list):
            raise ValueError("key_themes must be a list")
            
        for theme in synthesis_data.get('key_themes', []):
            if not all(k in theme for k in ['theme', 'description', 'evidence_ids']):
                raise ValueError("Each theme must have theme, description, and evidence_ids")
        
        logger.info("Synthesis validation passed")

# Create instance for easy import
synthesizer = ResearchSynthesizer()
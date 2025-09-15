import json
import logging
from openai import AzureOpenAI
from config import (
    AZURE_API_KEY, 
    AZURE_ENDPOINT, 
    AZURE_API_VERSION,
    MAX_RETRIES
)
from prompt_loader import load_prompt

logger = logging.getLogger(__name__)

class AzureLLMClient:
    def __init__(self):
        self.client = AzureOpenAI(
            api_version=AZURE_API_VERSION,
            azure_endpoint=AZURE_ENDPOINT,
            api_key=AZURE_API_KEY
        )
    
    def generate_response(self, prompt, max_tokens=15000):
        """Generate response from Azure OpenAI"""
        try:
            # Load system prompt from file
            system_prompt = load_prompt('system_prompt')
            
            # Note: gpt-5-mini doesn't support max_completion_tokens properly, so we omit it
            response = self.client.chat.completions.create(
                model="gpt-5-mini",  # Azure deployment name
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            
            content = response.choices[0].message.content
            logger.info(f"Generated response with {len(content) if content else 0} characters")
            logger.debug(f"Full response object: {response}")
            return content
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise
    
    def generate_json_response(self, prompt, max_tokens=15000):
        """Generate JSON response and parse it"""
        response = self.generate_response(prompt, max_tokens)
        
        try:
            # Try to extract JSON if it's wrapped in markdown
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.rfind("```")
                if json_end > json_start:
                    response = response[json_start:json_end].strip()
            
            # Clean up common JSON issues
            response = response.strip()
            
            # Find the main JSON object (from first { to last })
            first_brace = response.find('{')
            last_brace = response.rfind('}')
            if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
                response = response[first_brace:last_brace+1]
            
            
            parsed_json = json.loads(response)
            logger.info("Successfully parsed JSON response")
            return parsed_json
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {str(e)}")
            logger.error(f"Raw response (first 1000 chars): {response[:1000]}")
            logger.error(f"JSON error location: {response[max(0, e.pos-100):e.pos+100]}")
            raise ValueError(f"Invalid JSON response: {str(e)}")

# Global client instance (lazy-loaded to avoid import-time initialization)
_llm_client = None

def get_llm_client():
    global _llm_client
    if _llm_client is None:
        _llm_client = AzureLLMClient()
    return _llm_client
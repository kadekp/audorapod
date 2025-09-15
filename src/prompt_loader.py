import os
import logging

logger = logging.getLogger(__name__)

def load_prompt(prompt_name, **replacements):
    """
    Load a prompt from the prompts/ directory and replace placeholders.
    
    Args:
        prompt_name: Name of the prompt file (without .md extension)
        **replacements: Key-value pairs for placeholder replacement
    
    Returns:
        str: The loaded prompt with placeholders replaced
    """
    try:
        # Get the prompts directory path
        prompts_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
            'prompts'
        )
        
        # Build full file path
        prompt_path = os.path.join(prompts_dir, f"{prompt_name}.md")
        
        # Load the prompt file
        with open(prompt_path, 'r', encoding='utf-8') as f:
            prompt_template = f.read()
        
        # Replace all placeholders
        prompt = prompt_template
        for key, value in replacements.items():
            placeholder = f"{{{{{key.upper()}}}}}"
            prompt = prompt.replace(placeholder, str(value))
        
        logger.debug(f"Loaded prompt '{prompt_name}' with {len(replacements)} replacements")
        return prompt
        
    except FileNotFoundError:
        logger.error(f"Prompt file not found: {prompt_path}")
        raise FileNotFoundError(f"Prompt file '{prompt_name}.md' not found in prompts/ directory")
    except Exception as e:
        logger.error(f"Failed to load prompt '{prompt_name}': {str(e)}")
        raise

def get_prompts_dir():
    """Get the absolute path to the prompts directory"""
    return os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
        'prompts'
    )
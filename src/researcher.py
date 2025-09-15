import json
import requests
import logging
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from azure_llm import get_llm_client
from config import EXA_API_KEY, EXA_SEARCH_URL, REQUEST_TIMEOUT
from research_synthesizer import synthesizer
from prompt_loader import load_prompt

logger = logging.getLogger(__name__)

class PodcastResearcher:
    def __init__(self):
        self.exa_headers = {
            'x-api-key': EXA_API_KEY,
            'Content-Type': 'application/json'
        }
    
    def search_exa(self, query, num_results=10, include_text=True):
        """Perform a search using Exa.AI API"""
        payload = {
            "query": query,
            "text": include_text,
            "numResults": num_results,
            "includeDomains": [],
            "excludeDomains": []
        }
        
        try:
            response = requests.post(
                EXA_SEARCH_URL, 
                headers=self.exa_headers, 
                json=payload, 
                timeout=REQUEST_TIMEOUT
            )
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Exa search for '{query}' returned {len(data.get('results', []))} results")
            return data.get('results', [])
            
        except requests.RequestException as e:
            logger.error(f"Exa API request failed for query '{query}': {str(e)}")
            return []
    
    def generate_search_queries(self, topic):
        """Generate targeted search queries using LLM for better research coverage"""
        logger.info(f"Generating search queries for topic: {topic}")
        
        prompt = load_prompt('query_generator', topic=topic)

        try:
            llm_client = get_llm_client()
            response = llm_client.generate_response(prompt, max_tokens=500)
            
            # Parse the response into individual queries
            queries = [q.strip() for q in response.split('\n') if q.strip()]
            
            # Remove any numbering or bullets
            clean_queries = []
            for q in queries:
                # Remove leading numbers, bullets, dashes
                clean_q = q.lstrip('0123456789.-• ').strip()
                if clean_q and len(clean_q) > 10:  # Only keep substantial queries
                    clean_queries.append(clean_q)
            
            if len(clean_queries) >= 6:  # Ensure we have enough queries
                logger.info(f"Generated {len(clean_queries)} search queries")
                return clean_queries[:8]  # Limit to 8 queries max
            else:
                logger.warning(f"Only generated {len(clean_queries)} queries, using fallback")
                raise ValueError("Insufficient queries generated")
                
        except Exception as e:
            logger.error(f"Failed to generate search queries: {str(e)}")
            # Fallback to static queries with 2025 focus
            return [
                f"{topic} latest news 2025",
                f"{topic} recent developments 2025", 
                f"{topic} current trends analysis 2025",
                f"{topic} new industry report 2025",
                f"{topic} latest statistics data September 2025",
                f"{topic} expert opinion 2025",
                f"{topic} case studies 2025",
                f"{topic} market research September 2025"
            ]
    
    def perform_research(self, topic):
        """Perform comprehensive research on the given topic"""
        logger.info(f"Starting research for topic: {topic}")
        
        # Generate targeted search queries using LLM
        search_queries = self.generate_search_queries(topic)
        
        # Parallel execution of search queries
        all_results = []
        with ThreadPoolExecutor(max_workers=8) as executor:
            # Submit all search tasks
            future_to_query = {
                executor.submit(self.search_exa, query, num_results=4, include_text=True): query 
                for query in search_queries
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_query):
                query = future_to_query[future]
                try:
                    results = future.result(timeout=REQUEST_TIMEOUT)
                    all_results.extend(results)
                except Exception as e:
                    logger.error(f"Search failed for query '{query}': {str(e)}")
                    # Continue with other queries if one fails
                    
        logger.info(f"Collected {len(all_results)} total search results from {len(search_queries)} parallel queries")
        
        # Load and prepare the researcher prompt
        now_iso = datetime.now().isoformat()
        
        try:
            import os
            prompt_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                'prompts', 
                'researcher_prompt.md'
            )
            with open(prompt_path, 'r') as f:
                prompt_template = f.read()
        except FileNotFoundError:
            logger.error("researcher_prompt.md not found in prompts/ directory")
            raise
        
        # Replace placeholders in prompt
        prompt = prompt_template.replace('{{TOPIC}}', topic)
        prompt = prompt.replace('{{NOW_ISO}}', now_iso)
        
        # Add the search results to the prompt
        search_results_text = "\n\nSEARCH RESULTS:\n"
        for i, result in enumerate(all_results[:32]):  # Use all results (max 32)
            search_results_text += f"\n--- Result {i+1} ---\n"
            search_results_text += f"Title: {result.get('title', 'N/A')}\n"
            search_results_text += f"URL: {result.get('url', 'N/A')}\n"
            search_results_text += f"Published: {result.get('publishedDate', 'N/A')}\n"
            if result.get('text'):
                # Truncate very long texts
                text = result['text'][:2000] + "..." if len(result['text']) > 2000 else result['text']
                search_results_text += f"Content: {text}\n"
        
        final_prompt = prompt + search_results_text
        
        logger.info("Sending research data to Azure LLM for analysis")
        
        # Generate research dossier using Azure OpenAI
        try:
            llm_client = get_llm_client()
            research_dossier = llm_client.generate_json_response(final_prompt, max_tokens=10000)
            logger.info("Successfully generated research dossier")
            
            # Synthesize research for script generation
            logger.info("Synthesizing research data for script generation")
            synthesized_data = synthesizer.synthesize_for_script(research_dossier, topic)
            
            # Return both raw research and synthesized version
            return {
                'raw_research': research_dossier,
                'synthesized': synthesized_data
            }
            
        except Exception as e:
            logger.error(f"Failed to generate research dossier: {str(e)}")
            raise
    
    def save_research(self, research_data, topic):
        """Save research data to output directory"""
        import os
        output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_topic = safe_topic.replace(' ', '_')
        
        # Save the complete research data (includes raw + synthesized)
        filename = os.path.join(output_dir, f"research_{safe_topic}_{timestamp}.json")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(research_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Research saved to {filename}")
        return filename

# Create instance for easy import
researcher = PodcastResearcher()
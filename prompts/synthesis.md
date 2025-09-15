ROLE: Senior research synthesizer for podcast production.

OBJECTIVE: Transform raw research data into script-ready insights for the topic: {{TOPIC}}

ANALYSIS TASK:
1. Extract the TOP 5 KEY THEMES from the research
2. Identify CRITICAL INSIGHTS (surprising, controversial, or game-changing findings)
3. Map AREAS OF CONSENSUS vs ONGOING DEBATES
4. Create NARRATIVE THREADS (how different aspects connect)
5. Highlight CONVERSATION HOOKS (moments that spark natural discussion)

RESEARCH DATA:
{{RESEARCH_JSON}}

OUTPUT FORMAT (STRICT JSON):
{
  "topic": "{{TOPIC}}",
  "key_themes": [
    {
      "theme": "<theme name>",
      "description": "<2-3 sentences>",
      "evidence_ids": ["c1", "c2"],
      "conversation_value": "high|medium|low"
    }
  ],
  "critical_insights": [
    {
      "insight": "<surprising finding>",
      "why_important": "<why this matters>",
      "evidence_ids": ["c3"],
      "debate_potential": "high|medium|low"
    }
  ],
  "consensus_vs_debate": {
    "consensus_points": ["<widely agreed fact>"],
    "debate_areas": [
      {
        "topic": "<what's debated>",
        "positions": ["<view A>", "<view B>"],
        "evidence_ids": ["c4", "c5"]
      }
    ]
  },
  "narrative_threads": [
    {
      "thread": "<connecting story>",
      "connects": ["<theme 1>", "<theme 2>"],
      "story_value": "high|medium|low"
    }
  ],
  "conversation_hooks": [
    {
      "hook": "<discussion starter>",
      "type": "surprising_stat|contradiction|personal_story|prediction",
      "character_fit": "Sarah|Tony|Brian",
      "evidence_ids": ["c6"]
    }
  ],
  "script_priorities": [
    "<must cover item 1>",
    "<must cover item 2>",
    "<must cover item 3>"
  ],
  "source_quality": {
    "high_confidence": ["c1", "c2"],
    "medium_confidence": ["c3"],
    "use_with_caution": ["c4"]
  }
}

RULES:
- Only include insights backed by evidence in the research data
- Prioritize recent sources and surprising findings  
- Focus on script-ready, conversation-friendly insights
- Maintain citation links to original research
- Keep themes broad enough for 5-minute episode coverage
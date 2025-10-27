"""
Test Prompts for Traffic Agent Evaluation
"""

TEST_PROMPTS = [
    # Traffic-focused prompts
    {
        "id": "traffic_001",
        "category": "traffic_basic",
        "prompt": "What's the current traffic situation for my commute?",
        "description": "Basic traffic query - should provide current conditions and travel time"
    },
    {
        "id": "traffic_002", 
        "category": "traffic_timing",
        "prompt": "When is the best time to leave to avoid heavy traffic today?",
        "description": "Traffic timing optimization - should suggest optimal departure windows"
    },
    
    # Calendar-focused prompts
    {
        "id": "calendar_001",
        "category": "calendar_basic",
        "prompt": "What meetings do I have remaining today?",
        "description": "Basic calendar query - should show only future events"
    },
    {
        "id": "calendar_002",
        "category": "calendar_analysis",
        "prompt": "Which of my meetings today require me to be in the office?",
        "description": "Meeting type analysis - should distinguish in-person vs remote meetings"
    },
    
    # Combined traffic + calendar prompts
    {
        "id": "combined_001",
        "category": "combined_basic",
        "prompt": "I have a meeting at 3:30 PM. When should I leave and what route should I take?",
        "description": "Meeting-specific travel planning with route recommendation"
    },
    {
        "id": "combined_002",
        "category": "combined_optimization",
        "prompt": "Optimize my commute schedule for the rest of today based on my meetings and traffic patterns.",
        "description": "Comprehensive schedule optimization combining calendar and traffic data"
    },
    
    # Alternative suggestions prompts
    {
        "id": "alternatives_001",
        "category": "alternatives_routes",
        "prompt": "My usual route has heavy traffic. What are my alternative options?",
        "description": "Alternative route suggestions during traffic congestion"
    },
    {
        "id": "alternatives_002",
        "category": "alternatives_wfh",
        "prompt": "Traffic is really bad today. Should I work from home instead?",
        "description": "Work-from-home recommendations based on traffic conditions"
    },
    
    # Smart suggestions prompts
    {
        "id": "smart_001",
        "category": "smart_proactive",
        "prompt": "Help me plan the most efficient day considering my schedule and traffic patterns.",
        "description": "Proactive day planning with intelligent suggestions"
    },
    {
        "id": "smart_002",
        "category": "smart_contingency",
        "prompt": "What should I do if I get stuck in unexpected traffic on my way to my 3:30 PM meeting?",
        "description": "Contingency planning and backup recommendations"
    }
]


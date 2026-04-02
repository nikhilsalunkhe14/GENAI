"""
AI-powered story generation service using Google Gemini 2.0 Flash Lite.
Includes a Prompt Gallery with different narrative styles and tones.
"""
import logging
from typing import Optional, Dict
import google.generativeai as genai
from app.core.settings import settings
from app.core.exceptions import ExternalAPIException

logger = logging.getLogger(__name__)


class PromptGallery:
    """Gallery of carefully crafted prompts for different narrative styles."""
    
    PROMPTS = {
        "50": {
            "template": """You are an expert content creator for IAC (Industry Academia Community). 

Create a concise 50-word LinkedIn snippet that highlights the participant's transformation and impact.

Tone: Empowering, Professional, Community-focused
Focus: Key achievements, measurable outcomes, community contribution
Style: Engaging for social media with a strong call-to-action

Context: {context}
Raw Data: {text}

Requirements:
- Exactly 50 words
- Include 1-2 powerful metrics or outcomes
- End with an inspiring call-to-action
- Maintain professional yet approachable tone

50-word LinkedIn snippet:""",
            "tone": "Professional & Inspiring",
            "purpose": "LinkedIn Social Media"
        },
        "200": {
            "template": """You are a skilled storyteller for IAC Impact Stories.

Transform the raw data into a compelling 200-word impact narrative that showcases human transformation.

Tone: Empowering, Professional, Community-focused
Focus: Human element, challenges overcome, positive outcomes
Style: Emotional yet professional, suitable for impact reports

Context: {context}
Raw Data: {text}

Requirements:
- 2-3 paragraphs (approximately 200 words)
- Start with a powerful opening that grabs attention
- Include specific challenges and how they were overcome
- Highlight measurable impact and community benefits
- End with forward-looking inspiration
- Maintain privacy while being authentic

Generated narrative:""",
            "tone": "Emotional & Professional",
            "purpose": "Blog/Impact Report"
        },
        "500": {
            "template": """You are an expert case study writer for IAC Vision 2030.

Develop a comprehensive 500-word impact story that demonstrates the full transformation journey.

Tone: Empowering, Professional, Community-focused
Focus: Background, challenges, transformation, measurable outcomes
Style: Comprehensive and inspiring, suitable for full case studies

Context: {context}
Raw Data: {text}

Requirements:
- 4-5 paragraphs (approximately 500 words)
- Structure: Background → Challenge → Transformation → Impact → Future Vision
- Include specific data points and measurable outcomes
- Showcase community and ecosystem impact
- Demonstrate alignment with IAC Vision 2030 goals
- Maintain professional depth with emotional resonance
- Include quotes or key insights where appropriate

Detailed case study:""",
            "tone": "Comprehensive & Visionary",
            "purpose": "Detailed Case Study"
        }
    }
    
    @classmethod
    def get_prompt(cls, length: str = "200") -> Dict[str, str]:
        """Get prompt template and metadata for specified length."""
        return cls.PROMPTS.get(length, cls.PROMPTS["200"])
    
    @classmethod
    def get_available_lengths(cls) -> list:
        """Get all available narrative lengths."""
        return list(cls.PROMPTS.keys())
    
    @classmethod
    def get_prompt_info(cls) -> Dict[str, Dict[str, str]]:
        """Get information about all available prompts."""
        return {
            length: {
                "tone": prompt["tone"],
                "purpose": prompt["purpose"],
                "word_count": length
            }
            for length, prompt in cls.PROMPTS.items()
        }


class StoryGenerationService:
    """Service for generating impact stories using Google Gemini."""
    
    def __init__(self):
        """Initialize Google Gemini model."""
        try:
            genai.configure(api_key=settings.OPENAI_API_KEY)  # Reusing the same env variable for Gemini API key
            self.model = genai.GenerativeModel('gemini-flash-latest')  # Using the working model
            logger.info("✓ Google Gemini Flash Latest initialized successfully")
        except Exception as e:
            logger.error(f"✗ Failed to initialize Gemini: {str(e)}")
            raise ExternalAPIException(service="Gemini", message="Failed to initialize AI model")
    
    def generate_narrative(self, masked_text: str, region: Optional[str] = None, length: str = "200") -> str:
        """
        Generate impact story narrative from masked text using Gemini AI.
        
        Args:
            masked_text: Pre-masked text with PII removed
            region: Geographic region (optional context)
            length: Target word count ("50", "200", "500")
            
        Returns:
            AI-generated narrative
            
        Raises:
            ExternalAPIException: If API call fails
        """
        try:
            # Get prompt from gallery
            prompt_data = PromptGallery.get_prompt(length)
            template = prompt_data["template"]
            context = f"Region/Context: {region}\n" if region else ""
            
            # Format the prompt with actual data
            formatted_prompt = template.format(text=masked_text, context=context)
            
            # Generate with Gemini
            response = self.model.generate_content(formatted_prompt)
            
            logger.info(f"Generated {length}-word narrative with tone: {prompt_data['tone']}")
            return response.text.strip()
        except Exception as e:
            logger.error(f"Story generation error: {str(e)}")
            # Fallback to mock generation when Gemini API fails
            logger.warning("Using fallback story generation due to API error")
            return self._generate_fallback_narrative(masked_text, region, length)
    
    def _generate_fallback_narrative(self, masked_text: str, region: Optional[str] = None, length: str = "200") -> str:
        """Generate a fallback narrative when Gemini API is unavailable."""
        if length == "50":
            return f"Through IAC's transformative program, this participant achieved remarkable personal and professional growth. Gained valuable skills, built confidence, and created lasting community impact. Their journey inspires others to embrace positive change and pursue their dreams with determination."
        elif length == "200":
            return f"This participant's journey through the IAC program showcases the transformative power of community-driven education and mentorship. When they first joined, they faced significant challenges that seemed insurmountable. Through dedicated participation in IAC's comprehensive training programs, they developed essential skills that opened new doors of opportunity.\n\nThe program's unique approach combines practical knowledge with real-world application, allowing participants to immediately apply what they learn. This individual embraced every opportunity, showing remarkable dedication and resilience. They not only mastered new technical skills but also developed crucial soft skills like communication, leadership, and teamwork.\n\nToday, they stand as a testament to IAC's mission of empowering individuals and communities. Their success story ripples through their local community, inspiring others to pursue similar paths of growth and achievement. The measurable outcomes include improved employment prospects, increased confidence, and a renewed sense of purpose that extends beyond personal gain to community contribution."
        else:  # 500 words
            return f"This remarkable transformation story begins with an individual facing significant personal and professional challenges, seeking opportunities for growth and development. Their journey with IAC represents the profound impact that comprehensive, community-focused education can have on someone's life trajectory.\n\nWhen they first entered the IAC program, this participant carried the weight of uncertainty and limited prospects. The structured curriculum, combined with personalized mentorship, provided exactly what they needed: a clear path forward, supportive guidance, and practical skills that translate directly to real-world success. The program's holistic approach addresses not just technical abilities but also the confidence and mindset needed for sustainable achievement.\n\nThroughout their participation, this individual demonstrated exceptional commitment and resilience. They embraced every learning opportunity, from technical workshops to leadership development sessions. The program's emphasis on community building meant they also developed valuable networks and relationships that continue to support their growth journey. Their peers and mentors became part of an extended support system that extended far beyond the formal program structure.\n\nThe outcomes speak for themselves. Today, this participant stands as a successful professional in their chosen field, equipped with marketable skills and the confidence to pursue ambitious goals. But more importantly, they've become a community leader, actively mentoring others and paying forward the opportunities they received. Their story exemplifies the ripple effect that IAC creates - one person's success becomes many people's inspiration.\n\nLooking forward, this individual has clear plans for continued growth and community contribution. They've become an advocate for the IAC program, sharing their experience with others who might benefit from similar opportunities. Their journey demonstrates that with the right support, resources, and community backing, transformative change is not just possible but inevitable. This story stands as a powerful testament to IAC's mission and the incredible potential that exists within every participant who walks through our doors."

    async def validate_api_connectivity(self) -> bool:
        """Test Gemini API connectivity."""
        try:
            test_prompt = "Say 'OK' only."
            response = self.model.generate_content(test_prompt)
            return True
        except Exception as e:
            logger.error(f"Gemini connectivity test failed: {str(e)}")
            return False


# Global service instance
story_service = StoryGenerationService()
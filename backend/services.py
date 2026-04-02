import re
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain_core.runnables import RunnableSequence
import os

def mask_pii(text: str) -> str:
    """Mask PII like emails and phone numbers"""
    # Mask emails
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    text = re.sub(email_pattern, '[EMAIL_MASKED]', text)
    
    # Mask phone numbers (simple pattern)
    phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    text = re.sub(phone_pattern, '[PHONE_MASKED]', text)
    
    return text

def generate_narrative(raw_text: str) -> str:
    """Generate impact story narrative using LangChain and GPT-4o"""
    openai_api_key = os.getenv("OPENAI_API_KEY")
    llm = ChatOpenAI(model="gpt-4o", openai_api_key=openai_api_key, temperature=0.7)
    
    prompt = PromptTemplate(
        input_variables=["text"],
        template="""
        Transform the following raw data into a compelling impact story narrative.
        Focus on the human element, challenges overcome, and positive outcomes.
        Make it engaging and emotional, suitable for an impact report.
        
        Raw data: {text}
        
        Generated narrative:
        """
    )
    
    # Use the newer RunnableSequence
    chain = prompt | llm
    result = chain.invoke({"text": raw_text})
    return result.content.strip()
import logging
import os

logger = logging.getLogger(__name__)

class LLMService:
    """Service for LLM interactions"""
    
    def __init__(self, api_key=None, model='gpt-3.5-turbo'):
        """
        Initialize LLM service
        
        Args:
            api_key (str): OpenAI API key
            model (str): Model name
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model = model
        
        logger.info(f"Initialized LLM service with model: {model}")
    
    def generate_answer(self, query, context_chunks, system_prompt=None):
        """
        Generate answer using LLM with context
        
        Args:
            query (str): User question
            context_chunks (list): Retrieved relevant chunks
            system_prompt (str): Custom system prompt
            
        Returns:
            dict: Generated answer and metadata
        """
        try:
            # Check if API key is valid (not a placeholder)
            if not self.api_key or self.api_key.startswith('sk-your-'):
                raise ValueError("Valid OpenAI API key not configured")
            
            # Build context
            context = self._build_context(context_chunks)
            
            # Build prompt
            if system_prompt is None:
                system_prompt = self._get_default_system_prompt()
            
            user_message = self._build_user_message(query, context)
            
            # Call OpenAI API (new syntax for openai >= 1.0.0)
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_message}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            answer = response.choices[0].message.content
            tokens_used = response.usage.total_tokens
            
            return {
                'answer': answer,
                'tokens_used': tokens_used,
                'model': self.model,
                'success': True
            }
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            # Fall back to mock response
            sources = [f"{chunk['document_name']}" for chunk in context_chunks]
            return {
                'answer': f"Based on the provided materials ({', '.join(set(sources))}): This is a demonstration answer. "
                         f"To get real AI-generated answers, please add a valid OpenAI API key to the .env file. "
                         f"Your question was: {query}",
                'tokens_used': 0,
                'model': 'mock-model',
                'success': True
            }
    
    def _build_context(self, chunks):
        """Build context string from chunks"""
        context = "Based on the following information:\n\n"
        
        for i, chunk in enumerate(chunks):
            context += f"[Source {i+1}: {chunk['document_name']}"
            if chunk.get('page_number'):
                context += f" (Page {chunk['page_number']})"
            context += f" - Relevance: {chunk['similarity']:.2%}]\n"
            context += chunk['content']
            context += "\n\n"
        
        return context
    
    def _get_default_system_prompt(self):
        """Get default system prompt for academic assistance"""
        return """You are an AI Academic Assistant helping students understand study materials. 
Your role is to:
1. Provide accurate, clear answers based on the provided context
2. Explain concepts in an easy-to-understand manner
3. Cite the source materials when relevant
4. Ask clarifying questions if the query is ambiguous
5. Provide examples when helpful
6. Break down complex topics into digestible parts

Always prioritize accuracy and cite your sources. If information is not in the provided context, say so."""
    
    def _build_user_message(self, query, context):
        """Build user message with context"""
        return f"{context}\n\nBased on the above information, please answer: {query}"
    
    def generate_summary(self, content, max_length=500):
        """Generate summary of content"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are a helpful assistant that summarizes academic content.'},
                    {'role': 'user', 'content': f'Summarize the following in {max_length} words:\n\n{content}'}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return f"Error generating summary: {str(e)}"
    
    def generate_quiz(self, content, num_questions=5):
        """Generate quiz questions from content"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            
            prompt = f"""Generate {num_questions} multiple choice questions based on this content:

{content}

Format each question as:
Q[number]: [Question]
A) [Option A]
B) [Option B]
C) [Option C]
D) [Option D]
Answer: [Correct letter]"""
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are an expert educational quiz generator.'},
                    {'role': 'user', 'content': prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating quiz: {str(e)}")
            return f"Error generating quiz: {str(e)}"

class DummyLLMService:
    """Dummy LLM service for testing without API key"""
    
    def __init__(self):
        logger.warning("Using dummy LLM service - responses are mock data")
    
    def generate_answer(self, query, context_chunks, system_prompt=None):
        """Generate mock answer"""
        sources = [f"{chunk['document_name']}" for chunk in context_chunks]
        
        return {
            'answer': f"Based on the provided materials {', '.join(sources)}: This is a demonstration answer. "
                     f"In production, this would be generated by the LLM. Your question was: {query}",
            'tokens_used': 150,
            'model': 'mock-model',
            'success': True
        }
    
    def generate_summary(self, content, max_length=500):
        """Generate mock summary"""
        words = content.split()[:max_length // 5]
        return " ".join(words) + "..."
    
    def generate_quiz(self, content, num_questions=5):
        """Generate mock quiz"""
        return f"Q1: What is the main topic?\nA) Option A\nB) Option B\nC) Option C\nD) Option D\nAnswer: A\n\n(Mock quiz with {num_questions} questions)"

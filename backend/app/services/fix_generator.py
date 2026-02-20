from openai import OpenAI
from ..config import settings
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

class FixGenerator:
    def __init__(self):
        # Support both Gemini and OpenAI
        if settings.GEMINI_API_KEY:
            logger.info("Using Gemini API for fix generation")
            try:
                import google.generativeai as genai
                genai.configure(api_key=settings.GEMINI_API_KEY)
                self.model = genai.GenerativeModel('gemini-pro')
                self.use_gemini = True
            except ImportError:
                logger.warning("google-generativeai not installed, falling back to OpenAI")
                self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
                self.use_gemini = False
        else:
            logger.info("Using OpenAI API for fix generation")
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self.use_gemini = False
    
    def generate_fix(self, error: Dict, file_content: str) -> Dict:
        """Generate fix for a specific error using Gemini or GPT-4"""
        try:
            prompt = self._build_prompt(error, file_content)
            
            if self.use_gemini:
                response = self.model.generate_content(prompt)
                fix_content = response.text
            else:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are an expert code fixer. Generate minimal, targeted fixes for code errors. Return only the fixed code without explanations."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=1000
                )
                fix_content = response.choices[0].message.content
            
            return {
                'success': True,
                'fix': fix_content,
                'description': f"Fixed {error['type']} error in {error['file']}"
            }
            
        except Exception as e:
            logger.error(f"Fix generation failed: {e}")
            return {
                'success': False,
                'fix': None,
                'description': f"Failed to generate fix: {str(e)}"
            }
    
    def _build_prompt(self, error: Dict, file_content: str) -> str:
        """Build prompt for GPT-4"""
        return f"""Fix the following error:

Error Type: {error['type']}
File: {error['file']}
Line: {error['line']}
Error Message: {error['message']}

Current Code:
```
{file_content}
```

Provide ONLY the fixed code without any explanations or markdown formatting."""
    
    def generate_batch_fixes(self, errors: List[Dict], repo_path: str) -> List[Dict]:
        """Generate fixes for multiple errors"""
        fixes = []
        
        for error in errors:
            try:
                file_path = f"{repo_path}/{error['file']}"
                with open(file_path, 'r') as f:
                    file_content = f.read()
                
                fix = self.generate_fix(error, file_content)
                fixes.append({
                    'error': error,
                    'fix': fix
                })
            except Exception as e:
                logger.error(f"Failed to process error: {e}")
                fixes.append({
                    'error': error,
                    'fix': {'success': False, 'fix': None, 'description': str(e)}
                })
        
        return fixes

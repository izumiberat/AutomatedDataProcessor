import os
import openai
from dotenv import load_dotenv
import streamlit as st
import json

# Load environment variables from .env file
load_dotenv()

class OpenAIClient:
    def __init__(self):
        """Initialize the OpenAI client with API key."""
        self.api_key = st.secrets["OPENAI_API_KEY"]
        # self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            st.error("❌ OpenAI API key not found. Please check your .env file.")
            return
        
        self.client = openai.OpenAI(api_key=self.api_key)
    
    def extract_invoice_data(self, pdf_text):
        """
        Use GPT-4 to extract structured data from invoice text.
        
        Args:
            pdf_text (str): Raw text extracted from PDF
            
        Returns:
            dict: Structured invoice data
        """
        if not self.api_key:
            return None
            
        try:
            # System prompt to guide the AI's behavior
            system_prompt = """
            You are an expert at extracting information from invoices. 
            Extract the following fields from the invoice text:
            - vendor_name: The company/business that issued the invoice
            - invoice_number: The unique invoice identifier
            - total_amount: The total amount due (extract as a number)
            - date: The invoice date
            
            Return ONLY a JSON object with these fields. If a field cannot be found, 
            set its value to null. Do not include any other text or explanation.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-5-nano-2025-08-07",
                reasoning_effort="low",  # Or "minimal" for simple tasks
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Extract invoice data from this text:\n\n{pdf_text}"}
                ],
            )
            
            # Parse the JSON response
            result_text = response.choices[0].message.content.strip()
            invoice_data = json.loads(result_text)
            
            return invoice_data
            
        except json.JSONDecodeError:
            st.error("❌ Failed to parse AI response. The model returned invalid JSON.")
            return None
        except Exception as e:
            st.error(f"❌ Error calling OpenAI API: {str(e)}")
            return None
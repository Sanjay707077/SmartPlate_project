# smartplate/groq_client.py
from groq import Groq, APIConnectionError, AuthenticationError, RateLimitError, BadRequestError, NotFoundError
from .ui.theme_manager import ThemeManager
import traceback

class GroqClient:
    """Handles communication with the Groq API (Llama models)."""

    def __init__(self):
        self.api_key = None
        self.client = None
        self.configure_client()

    def configure_client(self):
        """Configures the Groq client with the API key from settings."""
        self.api_key = ThemeManager.get_groq_api_key()
        if self.api_key:
            try:
                self.client = Groq(api_key=self.api_key)
                print("[GroqClient] Configured successfully.")
                return True
            except Exception as e:
                print(f"[GroqClient] ERROR configuring Groq: {e}")
                self.client = None
                return False
        else:
            print("[GroqClient] API Key not found in settings.")
            self.client = None
            return False

    def get_active_model(self):
        """Dynamically fetches active, available models for the API key."""
        try:
            models_page = self.client.models.list()
            available_ids = [m.id for m in models_page.data]
            print(f"[GroqClient] Available models on your API key: {available_ids}")

            # Filter for text chat models (exclude audio/whisper or guard models)
            text_models = [m_id for m_id in available_ids if not any(x in m_id for x in ['whisper', 'guard', 'vision', 'safeguard'])]
            
            if text_models:
                print(f"[GroqClient] Auto-selected model: {text_models[0]}")
                return text_models[0]
        except Exception as e:
            print(f"[GroqClient] Could not fetch models list dynamically: {e}")

        # Default fallback
        return "llama-3.1-8b-instant"

    def generate_response(self, prompt):
        """Sends a prompt to Groq and returns the response."""
        if not self.client:
            if not self.configure_client(): # Try to configure again
                return "Error: Groq API Key not configured or invalid. Please save it in Settings."

        print(f"[GroqClient] Sending prompt: '{prompt[:50]}...'")
        
        # Determine model dynamically
        model_to_use = self.get_active_model()
        print(f"[GroqClient] Using model: {model_to_use}")

        try:
            response = self.client.chat.completions.create(
                model=model_to_use, 
                messages=[
                    {"role": "system", "content": "You are a helpful assistant knowledgeable about health, food, and nutrition. Provide concise and informative answers."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000
            )

            response_text = response.choices[0].message.content
            print(f"[GroqClient] Received response: '{response_text[:100]}...'")
            return response_text.strip()

        except AuthenticationError:
            print("[GroqClient] ERROR: Invalid Groq API Key.")
            self.client = None 
            return "Error: Invalid Groq API Key. Please check and save it in Settings."
        except RateLimitError:
            print("[GroqClient] ERROR: Groq rate limit or quota exceeded.")
            return "Error: Groq API rate limit or quota exceeded. Please check your account usage."
        except APIConnectionError as e:
            print(f"[GroqClient] ERROR: Could not connect to Groq API: {e}")
            return "Error: Could not connect to Groq. Check your internet connection."
        except NotFoundError as e:
            print(f"[GroqClient] NOT FOUND ERROR (404): {e}")
            return "Error: Selected AI model is not accessible. Please check your Groq API key permissions at console.groq.com."
        except BadRequestError as e:
            print(f"[GroqClient] BAD REQUEST ERROR: {e}\n{traceback.format_exc()}")
            return f"Error: Groq Bad Request. API responded with: {str(e)}"
        except Exception as e:
            print(f"[GroqClient] ERROR generating response: {e}\n{traceback.format_exc()}")
            return f"Error: An unexpected error occurred while contacting Groq ({type(e).__name__})."
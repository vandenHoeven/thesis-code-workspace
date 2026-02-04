"""
Deltares LLM Selection and Prompt Interface

This script allows you to:
1. Select a Deltares LLM from available models
2. Write custom prompts
3. Send prompts to the LLM and get responses
"""

import sys
import os

# Add the DLLMForge directory to the path so we can import it
sys.path.insert(0, r"c:\Users\hoeven\OneDrive - Stichting Deltares\Desktop\Code folder Thesis\DLLMForge")

from dllmforge.LLMs.Deltares_LLMs import DeltaresOllamaLLM, get_deltares_models


class DeltaresLLMInterface:
    """Interface for interacting with Deltares LLMs"""
    
    def __init__(self, base_url: str = "https://chat-api.deltares.nl"):
        """
        Initialize the interface.
        
        Args:
            base_url: The base URL of the Deltares API
        """
        self.base_url = base_url
        self.llm = None
        self.available_models = []
        self.selected_model = None
        
    def fetch_available_models(self) -> bool:
        """
        Fetch available models from the Deltares API.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            print("Fetching available models from Deltares API...")
            self.available_models = get_deltares_models(self.base_url)
            if self.available_models:
                print(f"✓ Successfully fetched {len(self.available_models)} models")
                return True
            else:
                print("✗ No models found")
                return False
        except Exception as e:
            print(f"✗ Error fetching models: {e}")
            return False
    
    def display_available_models(self):
        """Display all available models with numbering"""
        if not self.available_models:
            print("No models available. Please fetch models first.")
            return
        
        print("\n" + "="*60)
        print("AVAILABLE DELTARES LLMs")
        print("="*60)
        for i, model in enumerate(self.available_models, 1):
            print(f"{i:2d}. {model}")
        print("="*60 + "\n")
    
    def select_model(self, model_index: int = None) -> bool:
        """
        Select a model from the available options.
        
        Args:
            model_index: Index of the model to select (1-based). If None, prompts user.
        
        Returns:
            True if selection successful, False otherwise
        """
        if not self.available_models:
            print("No models available. Please fetch models first.")
            return False
        
        self.display_available_models()
        
        # Get user input if not provided
        if model_index is None:
            while True:
                try:
                    user_input = input("Select a model by number: ").strip()
                    model_index = int(user_input)
                    
                    if 1 <= model_index <= len(self.available_models):
                        break
                    else:
                        print(f"Please enter a number between 1 and {len(self.available_models)}")
                except ValueError:
                    print("Please enter a valid number")
        
        # Validate index
        if not (1 <= model_index <= len(self.available_models)):
            print(f"Invalid index. Please select between 1 and {len(self.available_models)}")
            return False
        
        # Select the model
        self.selected_model = self.available_models[model_index - 1]
        
        # Initialize the LLM
        try:
            self.llm = DeltaresOllamaLLM(
                base_url=self.base_url,
                model_name=self.selected_model
            )
            print(f"\n✓ Selected model: {self.selected_model}\n")
            return True
        except Exception as e:
            print(f"✗ Error initializing model: {e}")
            return False
    
    def send_prompt(self, prompt: str, temperature: float = 0.2, max_tokens: int = 1024) -> str:
        """
        Send a prompt to the selected LLM.
        
        Args:
            prompt: The prompt text
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
        
        Returns:
            The response from the LLM, or empty string if error
        """
        if not self.llm:
            print("No model selected. Please select a model first.")
            return ""
        
        try:
            print("Processing your prompt...")
            
            # Create message format for the LLM
            messages = [
                {"role": "user", "content": prompt}
            ]
            
            # Get response from LLM
            response = self.llm.chat_completion(
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Extract the content from the response
            content = response.get("choices", [{}])[0].get("message", {}).get("content", "")
            return content
        
        except Exception as e:
            print(f"✗ Error sending prompt: {e}")
            return ""
    
    def interactive_chat(self):
        """Start an interactive chat session with the selected LLM"""
        if not self.llm:
            print("No model selected. Please select a model first.")
            return
        
        print(f"\n{'='*60}")
        print(f"Starting chat with: {self.selected_model}")
        print(f"{'='*60}")
        print("Type 'quit' or 'exit' to end the conversation")
        print(f"{'='*60}\n")
        
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\nGoodbye!")
                    break
                
                if not user_input:
                    continue
                
                # Send prompt and get response
                response = self.send_prompt(user_input)
                
                if response:
                    print(f"\nAssistant: {response}\n")
                else:
                    print("No response received.\n")
            
            except KeyboardInterrupt:
                print("\n\nChat interrupted by user. Goodbye!")
                break
            except Exception as e:
                print(f"Error: {e}\n")


def main():
    """Main function to run the Deltares LLM interface"""
    
    print("\n" + "="*60)
    print("DELTARES LLM SELECTION AND PROMPT INTERFACE")
    print("="*60 + "\n")
    
    # Create interface
    interface = DeltaresLLMInterface()
    
    # Fetch available models
    if not interface.fetch_available_models():
        print("Failed to fetch models. Exiting.")
        return
    
    # Select a model
    if not interface.select_model():
        print("Failed to select model. Exiting.")
        return
    
    # Show menu
    while True:
        print("\n" + "="*60)
        print("MENU")
        print("="*60)
        print("1. Send a single prompt")
        print("2. Start interactive chat")
        print("3. Select a different model")
        print("4. Exit")
        print("="*60)
        
        choice = input("\nSelect an option (1-4): ").strip()
        
        if choice == "1":
            # Single prompt
            print("\n" + "-"*60)
            print("Enter your prompt (press Enter twice to send):")
            print("-"*60)
            
            lines = []
            while True:
                line = input()
                if line == "":
                    if lines and lines[-1] == "":
                        lines.pop()  # Remove the last empty line
                        break
                    lines.append(line)
                else:
                    lines.append(line)
            
            prompt = "\n".join(lines).strip()
            
            if prompt:
                response = interface.send_prompt(prompt)
                if response:
                    print("\n" + "="*60)
                    print("RESPONSE:")
                    print("="*60)
                    print(response)
                    print("="*60 + "\n")
        
        elif choice == "2":
            # Interactive chat
            interface.interactive_chat()
        
        elif choice == "3":
            # Select different model
            if interface.select_model():
                pass
            else:
                print("Failed to select model")
        
        elif choice == "4":
            print("\nGoodbye!")
            break
        
        else:
            print("Invalid option. Please select 1-4.")


if __name__ == "__main__":
    main()

"""
LLM Factory for Fine-Tuned Mistral Model with LoRA Adapters
"""
import os
import json
from typing import Dict, Any, Optional
from loguru import logger
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

class FineTunedMistralLLM:
    """Fine-tuned Mistral model with LoRA adapters"""
    
    def __init__(self, base_model: str = "mistralai/Mistral-7B-Instruct-v0.3", 
                 adapter_path: str = None):
        """
        Initialize fine-tuned Mistral model
        
        Args:
            base_model: Base Mistral model name
            adapter_path: Path to LoRA adapter weights
        """
        self.base_model = base_model
        self.adapter_path = adapter_path or os.path.join(
            os.path.dirname(__file__), 
            "../../../data/models/mistral-7b-defect-lora"
        )
        
        logger.info(f"Loading fine-tuned Mistral model from {self.adapter_path}")
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(base_model)
        self.tokenizer.pad_token = self.tokenizer.eos_token
        self.tokenizer.padding_side = "right"
        
        # Load base model
        logger.info("Loading base model...")
        self.model = AutoModelForCausalLM.from_pretrained(
            base_model,
            torch_dtype=torch.float16,
            device_map="auto",
            low_cpu_mem_usage=True,
        )
        
        # Load LoRA adapters
        logger.info("Loading LoRA adapters...")
        self.model = PeftModel.from_pretrained(
            self.model,
            self.adapter_path,
            torch_dtype=torch.float16,
        )
        
        # Merge adapters for faster inference (optional)
        logger.info("Merging adapters...")
        self.model = self.model.merge_and_unload()
        
        self.model.eval()
        logger.info("✓ Fine-tuned Mistral model loaded successfully!")
    
    def generate(self, prompt: str, max_tokens: int = 512, 
                 temperature: float = 0.7, top_p: float = 0.9) -> str:
        """
        Generate response from fine-tuned model
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            
        Returns:
            Generated text
        """
        # Format prompt in Mistral instruction format
        formatted_prompt = f"""<s>[INST] You are an expert defect diagnostic engineer specializing in semiconductor manufacturing. Analyze defect symptoms and provide detailed root cause analysis with remediation steps.

{prompt} [/INST]
"""
        
        # Tokenize
        inputs = self.tokenizer(formatted_prompt, return_tensors="pt").to(self.model.device)
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        
        # Decode
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract assistant response
        if "[/INST]" in response:
            response = response.split("[/INST]")[-1].strip()
        
        return response
    
    def chat(self, messages: list, max_tokens: int = 512, 
             temperature: float = 0.7) -> str:
        """
        Chat interface compatible with existing code
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Returns:
            Generated response
        """
        # Convert messages to prompt
        prompt = ""
        for msg in messages:
            if msg["role"] == "system":
                prompt = msg["content"] + "\n\n"
            elif msg["role"] == "user":
                prompt += msg["content"]
        
        return self.generate(prompt, max_tokens, temperature)


def get_finetuned_llm() -> FineTunedMistralLLM:
    """Get fine-tuned Mistral LLM instance"""
    return FineTunedMistralLLM()


# Test function
if __name__ == "__main__":
    logger.info("Testing fine-tuned Mistral model...")
    
    llm = get_finetuned_llm()
    
    test_prompt = """Analyze the following wafer map defect pattern and identify the root cause.

Defect Symptoms: Wafer map shows center defect with 50 defects detected. Pattern: Defects concentrated in the center of the wafer. Defect type: particle. Wafer diameter: 300mm. Process step: Chemical Mechanical Planarization (CMP). Defects appear as particle on inspection."""
    
    response = llm.generate(test_prompt)
    
    logger.info("Response:")
    logger.info(response)

#!/usr/bin/env python3
"""Check if Ollama is running and ready for chatbot"""

import requests
import time

def check_ollama():
    print("=" * 60)
    print("OLLAMA READY CHECK")
    print("=" * 60)
    
    # Check if service is running
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=3)
        print("[OK] Ollama service is running")
        
        data = response.json()
        models = data.get('models', [])
        
        if not models:
            print("[NO] No models found. Run: ollama pull llama3")
            return False
        
        print(f"[OK] Found {len(models)} model(s):")
        for model in models:
            name = model.get('name', 'Unknown')
            print(f"     - {name}")
        
        # Check for compatible models
        model_names = [m.get('name', '').split(':')[0] for m in models]
        compatible_models = ['llama3', 'llama2', 'mistral', 'deepseek-r1', 'qwen2.5', 'gemma2', 'tinyllama']
        
        found_compatible = any(model in model_names for model in compatible_models)
        
        if found_compatible:
            print("[OK] Compatible model available")
            print()
            print("Your chatbot is ready to go!")
            return True
        else:
            print("[NO] No compatible model found.")
            print("Compatible models: llama3, mistral, deepseek-r1, qwen2.5, gemma2, tinyllama")
            return False
            
    except requests.ConnectionError:
        print("[NO] Cannot connect to Ollama on localhost:11434")
        print()
        print("Make sure Ollama is running:")
        print("  1. Ollama was installed as a Windows service")
        print("  2. It should start automatically")
        print("  3. If not running, check Services (services.msc)")
        return False
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

if __name__ == '__main__':
    check_ollama()

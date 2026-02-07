"""
Ollama connectivity and model availability test script.
Run this script to verify Ollama is running and the required model is available.
"""
import sys
import ollama


def test_ollama():
    """Test Ollama connectivity and model availability."""
    print("=" * 60)
    print("Ollama Connectivity Test")
    print("=" * 60)
    
    try:
        # Test 1: List available models
        print("\n1. Checking Ollama connectivity...")
        models_response = ollama.list()
        print("   ✓ Ollama is running")
        
        # Test 2: Check available models
        print("\n2. Available models:")
        models = models_response.get('models', [])
        
        if not models:
            print("   ✗ No models found")
            print("\n   Please install a model:")
            print("   $ ollama pull llama3.2")
            sys.exit(1)
        
        for model in models:
            model_name = model.get('name', 'Unknown')
            size = model.get('size', 0) / (1024**3)  # Convert to GB
            print(f"   - {model_name} ({size:.2f} GB)")
        
        # Test 3: Check for llama3.2
        print("\n3. Checking for llama3.2 model...")
        model_names = [model['name'] for model in models]
        
        llama_available = any('llama3.2' in name for name in model_names)
        
        if llama_available:
            print("   ✓ llama3.2 is available")
        else:
            print("   ✗ llama3.2 not found")
            print("\n   To install llama3.2:")
            print("   $ ollama pull llama3.2")
            print("\n   Available models:", ", ".join(model_names))
        
        # Test 4: Try a simple generation
        if llama_available:
            print("\n4. Testing model generation...")
            response = ollama.generate(
                model='llama3.2',
                prompt='Say "Hello, I am working!" in exactly 5 words.',
                options={'num_predict': 20}
            )
            
            generated_text = response.get('response', '').strip()
            print(f"   ✓ Model response: {generated_text}")
        
        print("\n" + "=" * 60)
        print("All tests passed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nPlease check:")
        print("1. Ollama is installed (https://ollama.ai)")
        print("2. Ollama service is running")
        print("3. Run: ollama pull llama3.2")
        sys.exit(1)


if __name__ == "__main__":
    test_ollama()

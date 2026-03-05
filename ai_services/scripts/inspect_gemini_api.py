#!/usr/bin/env python3
"""
Test Gemini Function Calling - Check correct format
"""
import google.generativeai as genai
import os

GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)

# Try to inspect what Tool format expects
import inspect

print("="*70)
print("Gemini SDK Tool Format Investigation")
print("="*70)

# Check genai.protos
if hasattr(genai, 'protos'):
    print("\n✅ genai.protos available")
    if hasattr(genai.protos, 'Tool'):
        print("✅ genai.protos.Tool available")
        print(f"\nTool class: {genai.protos.Tool}")
        print(f"\nTool fields:")
        if hasattr(genai.protos.Tool, 'DESCRIPTOR'):
            for field in genai.protos.Tool.DESCRIPTOR.fields:
                print(f"  - {field.name}: {field.type}")
    
    if hasattr(genai.protos, 'FunctionDeclaration'):
        print("\n✅ genai.protos.FunctionDeclaration available")

# Check if there's a types module
if hasattr(genai, 'types'):
    print("\n✅ genai.types available")
    print(f"   Contents: {dir(genai.types)}")

print("\n" + "="*70)

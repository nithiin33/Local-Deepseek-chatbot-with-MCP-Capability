#!/usr/bin/env python
"""
Test script to validate examples.py functions load correctly
"""
import sys

try:
    # Import all example functions
    from examples import (
        example_basic_chat,
        example_database_storage,
        example_mcp_tools,
        example_voice,
        example_custom_prompt,
        example_history_management,
        example_multi_turn_tools,
        example_conversation_templates,
        run_all_examples
    )
    
    print("✅ All example functions imported successfully!")
    print("\nAvailable examples:")
    print("  1. example_basic_chat")
    print("  2. example_database_storage")
    print("  3. example_mcp_tools")
    print("  4. example_voice")
    print("  5. example_custom_prompt")
    print("  6. example_history_management")
    print("  7. example_multi_turn_tools")
    print("  8. example_conversation_templates")
    print("\nNo syntax errors detected in examples.py")
    print("To run examples.py interactively, execute: python examples.py")
    
except Exception as e:
    print(f"❌ Error loading examples.py: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

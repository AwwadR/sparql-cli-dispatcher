import pytest
import subprocess
import sys
from query import get_query_definition, INTENTS

def test_valid_intents_mapping():
    """Verify that every defined intent returns the expected SPARQL structure."""
    for intent, definition in INTENTS.items():
        result = get_query_definition(intent)
        
        assert "type" in result, f"Intent '{intent}' missing 'type'"
        assert "query" in result, f"Intent '{intent}' missing 'query'"
        assert result["type"] in ["SELECT", "ASK", "CONSTRUCT"], f"Invalid query type for '{intent}'"
        assert "PREFIX" in result["query"]

def test_invalid_intent_mapping():
    """Verify that an unknown intent raises a KeyError."""
    with pytest.raises(KeyError):
        get_query_definition("tell me a joke")

def test_cli_unknown_intent_exit_code():
    """Verify that invoking the CLI with an unknown intent exits non-zero and shows usage banner."""
    result = subprocess.run(
        [sys.executable, "query.py", "invalid intent"],
        capture_output=True,
        text=True
    )
    
    assert result.returncode == 1
    assert "Error: Unknown intent" in result.stderr
    assert "Supported intents:" in result.stderr
    assert "- 'list authors at NeurIPS'" in result.stderr

def test_cli_help_flag():
    """Verify the help flag works correctly without error."""
    result = subprocess.run(
        [sys.executable, "query.py", "--help"],
        capture_output=True,
        text=True
    )
    assert result.returncode == 0
    assert "SPARQL CLI Dispatcher" in result.stdout
#!/usr/bin/env python3
"""Test script for find_cycle.py"""

import subprocess
import tempfile
import os

def test_simple_cycle():
    """Test with a simple 3-node cycle"""
    test_data = """Epic|Availity|claim1|200
Availity|Optum|claim1|200
Optum|Epic|claim1|200"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(test_data)
        temp_file = f.name
    
    try:
        result = subprocess.run(
            ['python3', 'find_cycle.py', temp_file],
            capture_output=True,
            text=True
        )
        # Read output from file
        with open('cycles_found.txt', 'r') as f:
            output = f.read().strip()
        assert output == "claim1,200,3", f"Expected 'claim1,200,3', got '{output}'"
        print("✓ Test 1 passed: Simple 3-node cycle")
    finally:
        os.unlink(temp_file)

def test_longer_cycle():
    """Test with a longer 5-node cycle"""
    test_data = """A|B|claim2|300
B|C|claim2|300
C|D|claim2|300
D|E|claim2|300
E|A|claim2|300"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(test_data)
        temp_file = f.name
    
    try:
        result = subprocess.run(
            ['python3', 'find_cycle.py', temp_file],
            capture_output=True,
            text=True
        )
        # Read output from file
        with open('cycles_found.txt', 'r') as f:
            output = f.read().strip()
        assert output == "claim2,300,5", f"Expected 'claim2,300,5', got '{output}'"
        print("✓ Test 2 passed: 5-node cycle")
    finally:
        os.unlink(temp_file)

def test_multiple_claims():
    """Test with multiple claims, finding the longest"""
    test_data = """A|B|claim1|200
B|A|claim1|200
X|Y|claim2|300
Y|Z|claim2|300
Z|W|claim2|300
W|X|claim2|300"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(test_data)
        temp_file = f.name
    
    try:
        result = subprocess.run(
            ['python3', 'find_cycle.py', temp_file],
            capture_output=True,
            text=True
        )
        # Read output from file
        with open('cycles_found.txt', 'r') as f:
            output = f.read().strip()
        assert output == "claim2,300,4", f"Expected 'claim2,300,4', got '{output}'"
        print("✓ Test 3 passed: Multiple claims, longest cycle")
    finally:
        os.unlink(temp_file)

def test_no_cycle():
    """Test with no cycles"""
    test_data = """A|B|claim1|200
B|C|claim1|200
C|D|claim1|200"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(test_data)
        temp_file = f.name
    
    try:
        result = subprocess.run(
            ['python3', 'find_cycle.py', temp_file],
            capture_output=True,
            text=True
        )
        # Read output from file
        with open('cycles_found.txt', 'r') as f:
            output = f.read().strip()
        assert output == ",,0", f"Expected ',,0', got '{output}'"
        print("✓ Test 4 passed: No cycles")
    finally:
        os.unlink(temp_file)

def test_self_loop():
    """Test with self-loop (cycle length 1)"""
    test_data = """A|A|claim1|200
B|C|claim2|300
C|B|claim2|300"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write(test_data)
        temp_file = f.name
    
    try:
        result = subprocess.run(
            ['python3', 'find_cycle.py', temp_file],
            capture_output=True,
            text=True
        )
        # Read output from file
        with open('cycles_found.txt', 'r') as f:
            output = f.read().strip()
        # Self-loop is length 1, but cycle B->C->B is length 2, so should win
        assert output == "claim2,300,2", f"Expected 'claim2,300,2', got '{output}'"
        print("✓ Test 5 passed: Self-loop vs 2-node cycle")
    finally:
        os.unlink(temp_file)

if __name__ == '__main__':
    print("Running tests...")
    test_simple_cycle()
    test_longer_cycle()
    test_multiple_claims()
    test_no_cycle()
    test_self_loop()
    print("\nAll tests passed!")

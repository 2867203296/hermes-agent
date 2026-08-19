#!/usr/bin/env python3
"""直接测试 kicad_generate_from_template"""
import sys, os, json

# Set up the environment like server.py does
os.chdir("D:/Hermes/kicad-mcp-bridge")

# Load the server module
import importlib.util
spec = importlib.util.spec_from_file_location("server", "D:/Hermes/kicad-mcp-bridge/server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)

# Run the template generator
print("Generating STM32F103 minimal system...")
result = server.tool_generate_from_template({
    "template": "stm32f103_minimal",
    "output_dir": "D:/Hermes/kicad_projects/stm32_board"
})
print(json.dumps(result, indent=2, ensure_ascii=False))

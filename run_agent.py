"""
MechServe Agent Runner
Usage: python run_agent.py dev
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from livekit import agents
from backend.agent.agent import entrypoint

if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))

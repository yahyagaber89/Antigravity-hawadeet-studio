import os
import json
from antigravity.workflow import StateGraph, HITLCheckpoint, ParallelNode
from antigravity.validation import SpecKitValidator

# Import the agents we've built
from ideation_agent import IdeationAgent
from research_agent import ResearchAgent
from thumbnail_designer import GraphicDesignAgent
from filmora_whisper_bridge import StudioAssetEngine
from youtube_publisher import YouTubePublishingAgent
from scriptwriter_agent import ScriptwriterAgent # (Assumed LLM script generation)
from director_agent import VirtualDirectorAgent # (Assumed LLM setup generation)

# ---------------- WORKFLOW STATE DEFINITION ---------------- #
class StudioState(dict):
    """The shared memory object passed between agents."""
    approved_pitch_id: str
    dossier_path: str
    script_path: str
    raw_video_path: str
    final_render_path: str

# ---------------- NODE DEFINITIONS (The Agents) ---------------- #
def node_ideation(state: StudioState):
    print("\n[PHASE 1] Triggering Ideation Agent...")
    agent = IdeationAgent()
    agent.execute()
    
    # SpecKit validates the output against our episode_pitch.json schema
    SpecKitValidator.validate_file("generated_pitches.json", "episode_pitch.json")
    return state

def node_research(state: StudioState):
    print("\n[PHASE 2] Triggering Research Agent...")
    agent = ResearchAgent()
    # It reads the pitch you approved in the HITL checkpoint
    agent.execute()
    
    SpecKitValidator.validate_file("case_dossier.md", "case_dossier.md")
    state["dossier_path"] = "./case_dossier.md"
    return state

def node_scriptwriting(state: StudioState):
    print("\n[PHASE 3A] Triggering Scriptwriter Agent...")
    agent = ScriptwriterAgent()
    agent.generate_script(state["dossier_path"])
    
    SpecKitValidator.validate_file("production_script.json", "production_script.json")
    state["script_path"] = "./production_script.json"
    return state

def node_virtual_director(state: StudioState):
    print("\n[PHASE 3B] Triggering Virtual Director...")
    agent = VirtualDirectorAgent()
    agent.generate_call_sheet(state["script_path"])
    return state

def node_graphic_design(state: StudioState):
    print("\n[PHASE 3C] Triggering Graphic Designer...")
    agent = GraphicDesignAgent()
    agent.execute()
    return state

def node_asset_engine(state: StudioState):
    print("\n[PHASE 4] Triggering Asset Engine (Whisper -> XML)...")
    # This node waits until it detects the raw video file
    agent = StudioAssetEngine()
    # Assume it returns the path to the XML once processing is done
    agent.process_video(state["raw_video_path"])
    return state

def node_publishing(state: StudioState):
    print("\n[PHASE 5] Triggering Publishing Agent...")
    agent = YouTubePublishingAgent()
    agent.execute_publishing_pipeline()
    return state

# ---------------- BUILD THE DAG (Directed Acyclic Graph) ---------------- #
def build_studio_pipeline():
    workflow = StateGraph(StudioState)

    # 1. Add Nodes
    workflow.add_node("ideation", node_ideation)
    workflow.add_node("research", node_research)
    workflow.add_node("post_production", node_asset_engine)
    workflow.add_node("publishing", node_publishing)
    
    # Create a Parallel execution block for Phase 3 (saves massive time)
    phase_3_parallel = ParallelNode(
        "production_prep", 
        [node_scriptwriting, node_virtual_director, node_graphic_design]
    )
    workflow.add_node("production_prep", phase_3_parallel)

    # 2. Define Human-in-the-Loop Checkpoints
    # The graph will physically pause execution until you click "Approve" in the UI
    approve_pitch_checkpoint = HITLCheckpoint(
        name="approve_pitch",
        prompt="Review generated_pitches.json. Approve a Pitch ID to continue to Research."
    )
    
    shoot_video_checkpoint = HITLCheckpoint(
        name="shoot_video",
        prompt="Setup lighting, read script, record video. Drop .mp4 in /raw_footage to continue."
    )
    
    filmora_export_checkpoint = HITLCheckpoint(
        name="filmora_export",
        prompt="Import XML to Filmora, apply edits, and export to /final_exports to trigger publishing."
    )

    # 3. Wire the Edges (The Flow)
    workflow.set_entry_point("ideation")
    workflow.add_edge("ideation", approve_pitch_checkpoint)
    
    workflow.add_edge(approve_pitch_checkpoint, "research")
    workflow.add_edge("research", "production_prep")
    
    workflow.add_edge("production_prep", shoot_video_checkpoint)
    
    workflow.add_edge(shoot_video_checkpoint, "post_production")
    workflow.add_edge("post_production", filmora_export_checkpoint)
    
    workflow.add_edge(filmora_export_checkpoint, "publishing")
    workflow.set_finish_point("publishing")

    return workflow.compile()

if __name__ == "__main__":
    print("=== Booting Hawadeet Business Studio Manager ===")
    studio_app = build_studio_pipeline()
    
    # Execute the graph
    # This will run continuously, pausing only at the defined HITL checkpoints
    studio_app.invoke({"approved_pitch_id": None})
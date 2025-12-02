"""
Euler Angles Visual Vocabulary MCP Server

Three-layer architecture:
- Layer 1 (Deterministic): Intent extraction and image analysis
- Layer 2 (Deterministic): Taxonomy mapping
- Layer 3 (External LLM): Creative synthesis from JSON structure

Deployment: FastMCP Cloud + Claude Desktop
"""

from fastmcp import FastMCP
import yaml
from pathlib import Path
from typing import Optional, Dict, Any, List
import json
import re

# Initialize FastMCP
mcp = FastMCP("Euler Angles Visual Vocabulary")

# Load taxonomy
TAXONOMY_PATH = Path(__file__).parent / "taxonomy.yaml"

def load_taxonomy() -> Dict[str, Any]:
    """Load the Euler angles taxonomy from YAML file."""
    with open(TAXONOMY_PATH, 'r') as f:
        return yaml.safe_load(f)

TAXONOMY = load_taxonomy()


# ============================================================================
# LAYER 1: Intent Extraction (Deterministic)
# ============================================================================

def extract_domain_from_prompt(prompt: str, image_provided: bool) -> str:
    """
    Deterministically extract domain from prompt keywords.
    
    Returns best-match domain or 'abstract_geometric' as default.
    """
    prompt_lower = prompt.lower()
    
    # Domain keyword mapping
    domain_keywords = {
        'aircraft_fixed_wing': [
            'airplane', 'aircraft', 'jet', 'plane', 'airliner', 'fighter',
            'wing', 'fuselage', 'bomber', 'cessna', 'boeing', 'f-16', 'f-22'
        ],
        'aircraft_rotorcraft': [
            'helicopter', 'heli', 'chopper', 'rotorcraft', 'rotor',
            'apache', 'chinook', 'blackhawk', 'bell', 'sikorsky'
        ],
        'spacecraft': [
            'spacecraft', 'satellite', 'space station', 'orbital', 'capsule',
            'iss', 'shuttle', 'rocket', 'apollo', 'soyuz', 'dragon'
        ],
        'drone_racing': [
            'racing drone', 'fpv', 'quadcopter race', 'acro', 'freestyle',
            'power loop', 'split-s', 'matty flip'
        ],
        'drone_photography': [
            'camera drone', 'photography drone', 'cinematic drone', 'aerial photography',
            'dji', 'mavic', 'phantom', 'inspire', 'gimbal'
        ],
        'missile_projectile': [
            'missile', 'rocket', 'projectile', 'torpedo', 'guided weapon',
            'ballistic', 'cruise missile', 'icbm'
        ],
        'camera_perspective': [
            'camera', 'shot', 'perspective', 'viewpoint', 'cinematography',
            'pan', 'tilt', 'dutch angle', 'dolly', 'tracking shot'
        ],
        'abstract_geometric': [
            'gimbal', 'frame', 'axes', 'coordinate', 'euler',
            'rotation', 'mathematical', 'visualization', 'educational',
            'demonstration', 'mechanism', 'geometric'
        ]
    }
    
    # Score each domain
    domain_scores = {}
    for domain, keywords in domain_keywords.items():
        score = sum(1 for keyword in keywords if keyword in prompt_lower)
        if score > 0:
            domain_scores[domain] = score
    
    # Return highest scoring domain or default
    if domain_scores:
        return max(domain_scores, key=domain_scores.get)
    else:
        return 'abstract_geometric'


def extract_intensity_from_prompt(prompt: str) -> str:
    """
    Extract intensity level from prompt keywords.
    
    Returns: 'subtle', 'moderate', 'aggressive', or 'extreme'
    """
    prompt_lower = prompt.lower()
    
    # Intensity keywords
    intensity_keywords = {
        'subtle': ['subtle', 'gentle', 'slight', 'minimal', 'soft', 'barely'],
        'moderate': ['moderate', 'normal', 'standard', 'typical', 'controlled', 'steady'],
        'aggressive': ['aggressive', 'steep', 'sharp', 'dramatic', 'forceful', 'dynamic'],
        'extreme': ['extreme', 'vertical', 'inverted', 'knife-edge', 'perpendicular', 'maximum']
    }
    
    # Score each intensity
    for intensity in ['extreme', 'aggressive', 'moderate', 'subtle']:
        if any(keyword in prompt_lower for keyword in intensity_keywords[intensity]):
            return intensity
    
    # Default based on angle mentions
    angle_pattern = r'(\d+)\s*[°degrees]'
    angles = re.findall(angle_pattern, prompt_lower)
    if angles:
        max_angle = max(int(a) for a in angles)
        if max_angle >= 90:
            return 'extreme'
        elif max_angle >= 45:
            return 'aggressive'
        elif max_angle >= 15:
            return 'moderate'
        else:
            return 'subtle'
    
    return 'moderate'


def extract_angles_from_prompt(prompt: str) -> Dict[str, Optional[float]]:
    """
    Extract explicit angle values from prompt.
    
    Returns dict with pitch, roll, yaw (None if not specified).
    """
    prompt_lower = prompt.lower()
    angles = {'pitch': None, 'roll': None, 'yaw': None}
    
    # Angle type synonyms
    angle_synonyms = {
        'pitch': ['pitch'],
        'roll': ['roll', 'bank'],  # bank is aerospace term for roll
        'yaw': ['yaw', 'heading']
    }
    
    # Pattern: "pitch 30°" or "30 degree pitch"
    for angle_type, synonyms in angle_synonyms.items():
        for synonym in synonyms:
            # Pattern 1: "pitch 30" or "pitch 30°"
            pattern1 = rf'{synonym}\s*[:\s]*(-?\d+\.?\d*)\s*[°degrees]?'
            match = re.search(pattern1, prompt_lower)
            if match:
                angles[angle_type] = float(match.group(1))
                break
            
            # Pattern 2: "30 degree pitch"
            pattern2 = rf'(-?\d+\.?\d*)\s*[°degrees]*\s+{synonym}'
            match = re.search(pattern2, prompt_lower)
            if match:
                angles[angle_type] = float(match.group(1))
                break
        
        if angles[angle_type] is not None:
            continue
    
    return angles


def detect_static_vs_dynamic(prompt: str) -> str:
    """
    Detect if prompt describes static orientation or dynamic maneuver.
    
    Returns: 'static' or 'dynamic'
    """
    prompt_lower = prompt.lower()
    
    # Dynamic keywords
    dynamic_keywords = [
        'executing', 'performing', 'during', 'transitioning', 'rotating',
        'turning', 'rolling', 'looping', 'diving', 'climbing',
        'maneuver', 'movement', 'motion', 'spiral', 'barrel roll'
    ]
    
    if any(keyword in prompt_lower for keyword in dynamic_keywords):
        return 'dynamic'
    else:
        return 'static'


def extract_image_analysis_mode(prompt: str, image_provided: bool) -> Optional[str]:
    """
    Determine image analysis mode from prompt when image is provided.
    
    Returns: image analysis mode key or None
    """
    if not image_provided:
        return None
    
    prompt_lower = prompt.lower()
    
    # Mode detection keywords
    if any(kw in prompt_lower for kw in ['maintain', 'preserve', 'keep', 'same']):
        return 'maintain_orientation'
    elif any(kw in prompt_lower for kw in ['modify', 'change', 'adjust', 'increase', 'decrease']):
        return 'modify_specific_angle'
    elif any(kw in prompt_lower for kw in ['transition', 'interpolate', 'blend', 'morph']):
        return 'interpolate_to_target'
    elif any(kw in prompt_lower for kw in ['mirror', 'flip', 'reflect']):
        return 'mirror_transformation'
    elif any(kw in prompt_lower for kw in ['analyze', 'describe', 'extract', 'what angle']):
        return 'extract_and_describe'
    else:
        return 'maintain_orientation'  # Default for image input


def extract_rotation_convention(prompt: str) -> Dict[str, str]:
    """
    Extract rotation convention preferences from prompt.
    
    Returns dict with convention type and sequence.
    """
    prompt_lower = prompt.lower()
    
    # Check for explicit convention mentions
    if 'proper euler' in prompt_lower or 'classic euler' in prompt_lower:
        convention_type = 'proper_euler'
        # Check for specific sequence
        for seq in ['zxz', 'zyz', 'xyx', 'xzx', 'yxy', 'yzy']:
            if seq in prompt_lower:
                return {'type': convention_type, 'sequence': seq.upper()}
        return {'type': convention_type, 'sequence': 'ZXZ'}  # Default
    
    else:  # Default to Tait-Bryan
        convention_type = 'tait_bryan'
        # Check for specific sequence
        for seq in ['xyz', 'xzy', 'yxz', 'yzx', 'zxy', 'zyx']:
            if seq in prompt_lower:
                return {'type': convention_type, 'sequence': seq.upper()}
        return {'type': convention_type, 'sequence': 'ZYX'}  # Aerospace standard


# ============================================================================
# LAYER 2: Taxonomy Mapping (Deterministic)
# ============================================================================

def map_domain_parameters(domain: str) -> Dict[str, Any]:
    """Map domain to its taxonomy parameters."""
    domain_data = TAXONOMY['domains'].get(domain, TAXONOMY['domains']['abstract_geometric'])
    return {
        'domain': domain,
        'description': domain_data['description'],
        'reference_axes': domain_data['reference_axes'],
        'convention': domain_data.get('convention', 'ZYX Tait-Bryan'),
        'typical_maneuvers': domain_data.get('typical_maneuvers', {}),
        'visual_cues': domain_data.get('visual_cues', [])
    }


def map_intensity_parameters(intensity: str) -> Dict[str, Any]:
    """Map intensity to its taxonomy parameters."""
    intensity_data = TAXONOMY['intensity_levels'][intensity]
    return {
        'intensity': intensity,
        'range_degrees': intensity_data['range_degrees'],
        'visual_cues': intensity_data['visual_cues'],
        'motion_quality': intensity_data['motion_quality'],
        'rotation_rate': intensity_data['rotation_rate'],
        'visual_language': intensity_data['visual_language']
    }


def map_orientation_state(state_type: str, state_name: str) -> Dict[str, Any]:
    """Map orientation state to its taxonomy parameters."""
    state_data = TAXONOMY['orientation_states'][state_type].get(state_name, {})
    return {
        'state_type': state_type,
        'state_name': state_name,
        **state_data
    }


def map_convention_parameters(convention_type: str, sequence: str) -> Dict[str, Any]:
    """Map rotation convention to its taxonomy parameters."""
    convention_data = TAXONOMY['rotation_conventions'][convention_type]
    sequence_data = convention_data['sequences'].get(sequence, {})
    
    return {
        'convention_type': convention_type,
        'sequence': sequence,
        'description': convention_data['description'],
        'sequence_details': sequence_data,
        'singularities': convention_data['singularities']
    }


def map_visual_parameters(show_reference_frames: bool = False,
                          show_gimbal: bool = False,
                          show_indicators: bool = False) -> Dict[str, Any]:
    """Map visual parameter requirements to taxonomy specifications."""
    visual_params = {}
    
    if show_reference_frames:
        visual_params['reference_frames'] = TAXONOMY['visual_parameters']['reference_frame_visibility']
    
    if show_gimbal:
        visual_params['gimbal_rings'] = TAXONOMY['visual_parameters']['reference_frame_visibility']['gimbal_rings']
    
    if show_indicators:
        visual_params['angular_indicators'] = TAXONOMY['visual_parameters']['angular_indicators']
    
    # Always include motion blur specs
    visual_params['motion_blur'] = TAXONOMY['visual_parameters']['motion_blur']
    
    return visual_params


def map_image_analysis_mode(mode: str) -> Dict[str, Any]:
    """Map image analysis mode to its taxonomy parameters."""
    if mode is None:
        return {}
    
    mode_data = TAXONOMY['image_analysis_modes'].get(mode, {})
    return {
        'mode': mode,
        **mode_data
    }


# ============================================================================
# LAYER 3: Synthesis Preparation (Structure for LLM)
# ============================================================================

def build_synthesis_structure(
    domain_params: Dict[str, Any],
    intensity_params: Dict[str, Any],
    orientation_params: Dict[str, Any],
    convention_params: Dict[str, Any],
    visual_params: Dict[str, Any],
    image_analysis_params: Dict[str, Any],
    extracted_angles: Dict[str, Optional[float]],
    original_prompt: str
) -> Dict[str, Any]:
    """
    Build complete JSON structure for LLM synthesis.
    
    This is the bridge between deterministic taxonomy mapping and
    creative LLM synthesis.
    """
    
    return {
        'original_prompt': original_prompt,
        'taxonomy_mapping': {
            'domain': domain_params,
            'intensity': intensity_params,
            'orientation': orientation_params,
            'rotation_convention': convention_params,
            'visual_parameters': visual_params,
            'image_analysis': image_analysis_params
        },
        'extracted_values': {
            'explicit_angles': extracted_angles,
            'has_image': bool(image_analysis_params)
        },
        'synthesis_guidance': {
            'approach': 'Weave Euler angle vocabulary naturally into prompt enhancement',
            'priorities': [
                'Maintain original prompt intent',
                'Add precise angular specifications from taxonomy',
                'Include relevant visual cues from domain',
                'Apply intensity-appropriate language',
                'Reference rotation convention when relevant',
                'Incorporate visual indicators if beneficial'
            ],
            'output_format': 'Enhanced image generation prompt (60-120 words)',
            'avoid': [
                'Over-technical jargon that obscures creative intent',
                'Redundant angle specifications',
                'Convention details unless specifically needed',
                'Mathematical notation in artistic prompts'
            ]
        },
        'prompt_templates': TAXONOMY['prompt_synthesis_templates']
    }


# ============================================================================
# MCP TOOL: Main Enhancement Function
# ============================================================================

@mcp.tool()
def enhance_with_euler_angles(
    prompt: str,
    image_context: str = None,
    domain: str = None,
    intensity: str = None,
    show_reference_frames: bool = False,
    show_gimbal: bool = False,
    show_angular_indicators: bool = False
) -> str:
    """
    Enhance an image generation prompt with Euler angles visual vocabulary.
    
    Three-layer architecture:
    1. Extract intent from prompt and optional image context
    2. Map intent to taxonomy (deterministic, zero LLM cost)
    3. Return JSON structure for LLM synthesis
    
    Args:
        prompt: Original image generation prompt
        image_context: Optional description of provided image for analysis
        domain: Optional domain override (auto-detected if not provided)
        intensity: Optional intensity override (auto-detected if not provided)
        show_reference_frames: Include world-fixed and body-fixed axes
        show_gimbal: Include gimbal ring visualization
        show_angular_indicators: Include angle readouts and rotation arrows
    
    Returns:
        JSON structure for Claude to synthesize enhanced prompt
        
    Examples:
        Basic: enhance_with_euler_angles("A fighter jet in flight")
        With image: enhance_with_euler_angles("Modify this orientation", image_context="Aircraft banking left")
        Detailed: enhance_with_euler_angles("Spacecraft", domain="spacecraft", intensity="extreme", show_reference_frames=True)
    """
    
    # LAYER 1: Intent Extraction
    image_provided = image_context is not None
    
    detected_domain = domain if domain else extract_domain_from_prompt(prompt, image_provided)
    detected_intensity = intensity if intensity else extract_intensity_from_prompt(prompt)
    extracted_angles = extract_angles_from_prompt(prompt)
    state_type = detect_static_vs_dynamic(prompt)
    image_mode = extract_image_analysis_mode(prompt, image_provided)
    rotation_convention = extract_rotation_convention(prompt)
    
    # LAYER 2: Taxonomy Mapping
    domain_params = map_domain_parameters(detected_domain)
    intensity_params = map_intensity_parameters(detected_intensity)
    
    # Determine specific orientation state
    # (In full implementation, this would be more sophisticated)
    orientation_state = 'level_flight' if state_type == 'static' else 'climbing_turn'
    orientation_params = map_orientation_state(state_type, orientation_state)
    
    convention_params = map_convention_parameters(
        rotation_convention['type'],
        rotation_convention['sequence']
    )
    
    visual_params = map_visual_parameters(
        show_reference_frames,
        show_gimbal,
        show_angular_indicators
    )
    
    image_analysis_params = map_image_analysis_mode(image_mode) if image_provided else {}
    
    # LAYER 3: Build Synthesis Structure
    synthesis_structure = build_synthesis_structure(
        domain_params,
        intensity_params,
        orientation_params,
        convention_params,
        visual_params,
        image_analysis_params,
        extracted_angles,
        prompt
    )
    
    # Add image context if provided
    if image_provided:
        synthesis_structure['image_context'] = image_context
    
    return json.dumps(synthesis_structure, indent=2)


# ============================================================================
# UTILITY TOOLS: Taxonomy Exploration
# ============================================================================

@mcp.tool()
def list_available_domains() -> str:
    """
    List all available domains with descriptions.
    
    Returns:
        Formatted list of domains and their characteristics
    """
    domains = TAXONOMY['domains']
    
    result = "Available Euler Angle Domains:\n\n"
    for domain_key, domain_data in domains.items():
        result += f"**{domain_key}**\n"
        result += f"  Description: {domain_data['description']}\n"
        result += f"  Convention: {domain_data.get('convention', 'N/A')}\n"
        result += f"  Typical maneuvers: {', '.join(list(domain_data.get('typical_maneuvers', {}).keys())[:3])}\n\n"
    
    return result


@mcp.tool()
def list_intensity_levels() -> str:
    """
    List all intensity levels with ranges and characteristics.
    
    Returns:
        Formatted list of intensity levels
    """
    intensities = TAXONOMY['intensity_levels']
    
    result = "Euler Angle Intensity Levels:\n\n"
    for intensity_key, intensity_data in intensities.items():
        result += f"**{intensity_key}** ({intensity_data['range_degrees']})\n"
        result += f"  Motion: {intensity_data['motion_quality']}\n"
        result += f"  Visual: {intensity_data['visual_cues']}\n\n"
    
    return result


@mcp.tool()
def list_rotation_conventions() -> str:
    """
    List all rotation conventions with sequences.
    
    Returns:
        Formatted list of rotation conventions
    """
    conventions = TAXONOMY['rotation_conventions']
    
    result = "Euler Angle Rotation Conventions:\n\n"
    for conv_type, conv_data in conventions.items():
        result += f"**{conv_type}**\n"
        result += f"  Description: {conv_data['description']}\n"
        result += f"  Sequences: {', '.join(conv_data['sequences'].keys())}\n"
        result += f"  Singularity: {conv_data['singularities']['condition']}\n\n"
    
    return result


@mcp.tool()
def get_domain_details(domain: str) -> str:
    """
    Get complete details for a specific domain.
    
    Args:
        domain: Domain key (e.g., 'aircraft_fixed_wing', 'drone_racing')
    
    Returns:
        Complete domain specification from taxonomy
    """
    if domain not in TAXONOMY['domains']:
        return f"Domain '{domain}' not found. Use list_available_domains() to see options."
    
    domain_data = TAXONOMY['domains'][domain]
    return json.dumps(domain_data, indent=2)


@mcp.tool()
def get_orientation_states(state_type: str = None) -> str:
    """
    Get orientation states (static or dynamic).
    
    Args:
        state_type: 'static' or 'dynamic' (returns both if not specified)
    
    Returns:
        Orientation state definitions
    """
    states = TAXONOMY['orientation_states']
    
    if state_type and state_type in states:
        return json.dumps({state_type: states[state_type]}, indent=2)
    else:
        return json.dumps(states, indent=2)


@mcp.tool()
def explain_gimbal_lock() -> str:
    """
    Get explanation of gimbal lock singularity with visual descriptions.
    
    Returns:
        Detailed gimbal lock explanation from taxonomy
    """
    singularity_viz = TAXONOMY['visual_parameters']['singularity_visualization']
    
    result = "**Gimbal Lock Singularity**\n\n"
    result += f"Condition: {singularity_viz['gimbal_lock_warning']['visual']}\n"
    result += f"Visual indicators: {singularity_viz['gimbal_lock_warning']['indicators']}\n\n"
    result += f"Axis alignment: {singularity_viz['axis_alignment']['visual']}\n"
    result += f"Representation: {singularity_viz['axis_alignment']['representation']}\n"
    
    return result


# ============================================================================
# Server Entry Point for FastMCP Cloud
# ============================================================================

def create_server():
    """
    Entry point for FastMCP Cloud deployment.
    Must RETURN server object, not call server.run().
    """
    return mcp


# For local testing
if __name__ == "__main__":
    # Local execution - separate from cloud deployment
    mcp.run()

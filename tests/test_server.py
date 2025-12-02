"""
Test suite for Euler Angles MCP Server

Run with: pytest tests/ -v
Or use: ./tests/run_tests.sh
"""

import pytest
import json
from euler_angles_mcp.server import (
    extract_domain_from_prompt,
    extract_intensity_from_prompt,
    extract_angles_from_prompt,
    detect_static_vs_dynamic,
    extract_rotation_convention,
    map_domain_parameters,
    map_intensity_parameters,
    map_convention_parameters,
    build_synthesis_structure,
    map_orientation_state,
    map_visual_parameters,
    map_image_analysis_mode,
    TAXONOMY
)


class TestLayer1IntentExtraction:
    """Test Layer 1: Deterministic intent extraction."""
    
    def test_basic_domain_detection(self):
        """Test domain detection from prompt keywords."""
        domain = extract_domain_from_prompt("A fighter jet in combat", False)
        assert domain == "aircraft_fixed_wing"
    
    def test_rotorcraft_domain_detection(self):
        """Test helicopter/rotorcraft detection."""
        domain = extract_domain_from_prompt("helicopter in hover", False)
        assert domain == "aircraft_rotorcraft"
    
    def test_racing_drone_detection(self):
        """Test racing drone detection."""
        domain = extract_domain_from_prompt("racing drone fpv", False)
        assert domain == "drone_racing"
    
    def test_spacecraft_detection(self):
        """Test spacecraft detection."""
        domain = extract_domain_from_prompt("spacecraft docking", False)
        assert domain == "spacecraft"
    
    def test_gimbal_detection(self):
        """Test abstract geometric/gimbal detection."""
        domain = extract_domain_from_prompt("gimbal demonstration", False)
        assert domain == "abstract_geometric"
    
    def test_camera_detection(self):
        """Test camera perspective detection."""
        domain = extract_domain_from_prompt("camera pan shot", False)
        assert domain == "camera_perspective"
    
    def test_intensity_from_keywords(self):
        """Test intensity detection from keywords."""
        assert extract_intensity_from_prompt("gentle bank") == "subtle"
        assert extract_intensity_from_prompt("standard turn") == "moderate"
        assert extract_intensity_from_prompt("steep dive") == "aggressive"
        assert extract_intensity_from_prompt("vertical climb") == "extreme"
    
    def test_intensity_from_angles(self):
        """Test intensity detection from angle values."""
        assert extract_intensity_from_prompt("10 degree pitch") == "subtle"
        assert extract_intensity_from_prompt("30 degree bank") == "moderate"
        assert extract_intensity_from_prompt("60 degree roll") == "aggressive"
        assert extract_intensity_from_prompt("95 degree climb") == "extreme"
    
    def test_angle_extraction_single(self):
        """Test extracting single angle value."""
        angles = extract_angles_from_prompt("pitch 30 degrees")
        assert angles['pitch'] == 30.0
        assert angles['roll'] is None
        assert angles['yaw'] is None
    
    def test_angle_extraction_multiple(self):
        """Test extracting multiple angle values."""
        angles = extract_angles_from_prompt("70 degree roll and 45 degree pitch")
        assert angles['roll'] == 70.0
        assert angles['pitch'] == 45.0
        assert angles['yaw'] is None
    
    def test_static_detection(self):
        """Test static orientation detection."""
        assert detect_static_vs_dynamic("aircraft in banked attitude") == "static"
        assert detect_static_vs_dynamic("helicopter hover") == "static"
    
    def test_dynamic_detection(self):
        """Test dynamic maneuver detection."""
        assert detect_static_vs_dynamic("aircraft executing barrel roll") == "dynamic"
        assert detect_static_vs_dynamic("drone performing power loop") == "dynamic"
    
    def test_convention_tait_bryan(self):
        """Test Tait-Bryan convention detection (default)."""
        conv = extract_rotation_convention("aircraft orientation")
        assert conv['type'] == "tait_bryan"
        assert conv['sequence'] == "ZYX"  # Aerospace standard
    
    def test_convention_proper_euler(self):
        """Test Proper Euler convention detection."""
        conv = extract_rotation_convention("use proper euler ZXZ convention")
        assert conv['type'] == "proper_euler"
        assert conv['sequence'] == "ZXZ"


class TestLayer2TaxonomyMapping:
    """Test Layer 2: Deterministic taxonomy mapping."""
    
    def test_domain_mapping(self):
        """Test domain parameter mapping."""
        params = map_domain_parameters("aircraft_fixed_wing")
        assert params['domain'] == "aircraft_fixed_wing"
        assert 'reference_axes' in params
        assert 'typical_maneuvers' in params
        assert 'description' in params
    
    def test_intensity_mapping(self):
        """Test intensity parameter mapping."""
        params = map_intensity_parameters("aggressive")
        assert params['intensity'] == "aggressive"
        assert params['range_degrees'] == "45-90°"
        assert 'visual_language' in params
    
    def test_convention_mapping(self):
        """Test rotation convention mapping."""
        params = map_convention_parameters("tait_bryan", "ZYX")
        assert params['convention_type'] == "tait_bryan"
        assert params['sequence'] == "ZYX"
        assert 'singularities' in params
    
    def test_orientation_state_mapping(self):
        """Test orientation state mapping."""
        params = map_orientation_state("static", "level_flight")
        assert params['state_type'] == "static"
        assert params['state_name'] == "level_flight"
    
    def test_visual_parameters_basic(self):
        """Test visual parameters with no flags."""
        params = map_visual_parameters()
        assert 'motion_blur' in params
        assert 'reference_frames' not in params
    
    def test_visual_parameters_with_frames(self):
        """Test visual parameters with reference frames."""
        params = map_visual_parameters(show_reference_frames=True)
        assert 'reference_frames' in params
        assert 'motion_blur' in params
    
    def test_visual_parameters_with_gimbal(self):
        """Test visual parameters with gimbal rings."""
        params = map_visual_parameters(show_gimbal=True)
        assert 'gimbal_rings' in params
        assert 'motion_blur' in params


class TestLayer3StructureBuilding:
    """Test Layer 3: Synthesis structure building."""
    
    def test_full_structure_building(self):
        """Test complete structure building from all layers."""
        # Layer 1
        domain = extract_domain_from_prompt("F-16 in aggressive turn", False)
        intensity = extract_intensity_from_prompt("F-16 in aggressive turn")
        angles = extract_angles_from_prompt("F-16 in aggressive turn")
        
        # Layer 2
        domain_params = map_domain_parameters(domain)
        intensity_params = map_intensity_parameters(intensity)
        convention_params = map_convention_parameters("tait_bryan", "ZYX")
        orientation_params = map_orientation_state("dynamic", "climbing_turn")
        visual_params = map_visual_parameters()
        image_params = map_image_analysis_mode(None)
        
        # Layer 3
        structure = build_synthesis_structure(
            domain_params,
            intensity_params,
            orientation_params,
            convention_params,
            visual_params,
            image_params,
            angles,
            "F-16 in aggressive turn"
        )
        
        # Validate structure
        assert 'original_prompt' in structure
        assert 'taxonomy_mapping' in structure
        assert 'synthesis_guidance' in structure
        assert 'extracted_values' in structure
        
        assert structure['original_prompt'] == "F-16 in aggressive turn"
        assert 'domain' in structure['taxonomy_mapping']
        assert 'intensity' in structure['taxonomy_mapping']
        assert 'priorities' in structure['synthesis_guidance']


class TestTaxonomyCompleteness:
    """Test taxonomy structure and completeness."""
    
    def test_taxonomy_loaded(self):
        """Test that taxonomy is loaded."""
        assert TAXONOMY is not None
        assert isinstance(TAXONOMY, dict)
    
    def test_required_sections(self):
        """Test that all required taxonomy sections exist."""
        required = [
            'domains',
            'rotation_conventions',
            'intensity_levels',
            'orientation_states',
            'visual_parameters',
            'image_analysis_modes',
            'prompt_synthesis_templates'
        ]
        
        for section in required:
            assert section in TAXONOMY, f"Missing taxonomy section: {section}"
    
    def test_domains_count(self):
        """Test that all domains are present."""
        assert len(TAXONOMY['domains']) == 8
    
    def test_intensity_levels_count(self):
        """Test that all intensity levels are present."""
        assert len(TAXONOMY['intensity_levels']) == 4
    
    def test_static_states_count(self):
        """Test that static orientation states are present."""
        assert len(TAXONOMY['orientation_states']['static']) == 7
    
    def test_dynamic_states_count(self):
        """Test that dynamic orientation states are present."""
        assert len(TAXONOMY['orientation_states']['dynamic']) == 8


class TestEndToEndScenarios:
    """Test complete end-to-end scenarios."""
    
    def test_fighter_jet_scenario(self):
        """Test complete fighter jet enhancement scenario."""
        prompt = "F-16 executing aggressive 60 degree bank turn"
        
        # Extract
        domain = extract_domain_from_prompt(prompt, False)
        intensity = extract_intensity_from_prompt(prompt)
        angles = extract_angles_from_prompt(prompt)
        
        # Validate extraction
        assert domain == "aircraft_fixed_wing"
        assert intensity == "aggressive"
        assert angles['roll'] == 60.0
        
        # Map
        domain_params = map_domain_parameters(domain)
        intensity_params = map_intensity_parameters(intensity)
        
        # Validate mapping
        assert domain_params['domain'] == "aircraft_fixed_wing"
        assert intensity_params['range_degrees'] == "45-90°"
    
    def test_spacecraft_docking_scenario(self):
        """Test spacecraft docking with reference frames."""
        prompt = "Spacecraft docking approach"
        
        domain = extract_domain_from_prompt(prompt, False)
        intensity = extract_intensity_from_prompt(prompt)
        
        assert domain == "spacecraft"
        assert intensity == "moderate"
        
        # With visual parameters
        visual_params = map_visual_parameters(show_reference_frames=True)
        assert 'reference_frames' in visual_params
    
    def test_gimbal_lock_demonstration(self):
        """Test gimbal lock visualization scenario."""
        prompt = "Demonstrate gimbal lock with proper euler angles"
        
        domain = extract_domain_from_prompt(prompt, False)
        convention = extract_rotation_convention(prompt)
        
        assert domain == "abstract_geometric"
        assert convention['type'] == "proper_euler"


# Marker for pytest collection
def test_suite_marker():
    """Marker test to ensure pytest finds this file."""
    assert True

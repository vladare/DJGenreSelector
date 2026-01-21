"""
Test config-driven cluster priority parsing and selection.

Tests the extended mapping file syntax:
- x=y lines → mapping rules
- bare lines → cluster priority
"""

import re
from typing import Dict, List


class GenreClusterMappingConfig:
    """Test version of config structure."""
    def __init__(self, rules: Dict[str, str] = None, cluster_priority: List[str] = None):
        self.rules = rules if rules is not None else {}
        self.cluster_priority = cluster_priority if cluster_priority is not None else []


def parse_mapping_file(mapping_text: str) -> GenreClusterMappingConfig:
    """Test version of parsing logic."""
    rules: Dict[str, str] = {}
    cluster_priority: List[str] = []
    
    lines_split = re.compile(r"\r\n|\n\r|\n").split
    for line in lines_split(mapping_text):
        line = line.strip()
        
        if not line:
            continue
        
        # Skip comment lines
        if (line.startswith('#') or 
            line.startswith('//') or 
            (line.startswith('=') and line.count('=') >= 3)):
            continue
        
        if '=' in line:
            parts = line.split('=', 1)
            if len(parts) == 2:
                pattern = parts[0].strip()
                cluster = parts[1].strip()
                if pattern and cluster:
                    rules[pattern] = cluster
        else:
            cluster_name = line.strip()
            if cluster_name:
                cluster_priority.append(cluster_name)
    
    return GenreClusterMappingConfig(rules=rules, cluster_priority=cluster_priority)


def test_parse_mapping_file():
    """Test parsing of mapping file with rules and priority."""
    print("Test 1: Parse mapping file with rules and priority")
    
    mapping_text = """
# Comment line
// Another comment
===========================================
= PROG-PSY SECTION
===========================================
psytrance=Prog-Psy
psy trance=Prog-Psy
psy-trance=Prog-Psy

chillout=Downtempo
chill out=Downtempo

electronica=Electronica
electronic=Electronica

===========================================
= FINAL CLUSTER PRIORITY
===========================================

Psychill
Psybient
PsyDub
Prog-Psy
Prog-Trance
Downtempo
Organic
Melodic House & Techno
Chillhouse
Techno
Ambient
Electronica
"""
    
    config_data = parse_mapping_file(mapping_text)
    
    # Check rules
    assert "psytrance" in config_data.rules
    assert config_data.rules["psytrance"] == "Prog-Psy"
    assert "chillout" in config_data.rules
    assert config_data.rules["chillout"] == "Downtempo"
    
    # Check priority
    assert len(config_data.cluster_priority) == 12
    assert config_data.cluster_priority[0] == "Psychill"
    assert config_data.cluster_priority[1] == "Psybient"
    assert config_data.cluster_priority[-1] == "Electronica"
    
    print("  [PASS] Parsed rules and priority correctly")


def test_parse_no_priority():
    """Test parsing when no priority lines exist."""
    print("Test 2: Parse mapping file without priority (backward compatibility)")
    
    mapping_text = """
psytrance=Prog-Psy
chillout=Downtempo
electronica=Electronica
"""
    
    config_data = parse_mapping_file(mapping_text)
    
    assert len(config_data.rules) == 3
    assert len(config_data.cluster_priority) == 0
    
    print("  [PASS] No priority lines, backward compatible")


def test_priority_selection():
    """Test cluster selection using config priority."""
    print("Test 3: Cluster selection with config priority")
    
    # Simulate config with priority
    mapping_text = """
chillout=Downtempo
electronic=Electronica

Psychill
Downtempo
Electronica
"""
    
    config_data = parse_mapping_file(mapping_text)
    
    # Simulate candidate clusters
    candidate_clusters = {"Electronica", "Downtempo"}
    
    # Priority order: Psychill, Downtempo, Electronica
    # Downtempo should win (comes before Electronica in priority)
    selected = None
    for priority_cluster in config_data.cluster_priority:
        if priority_cluster in candidate_clusters:
            selected = priority_cluster
            break
    
    assert selected == "Downtempo", f"Expected Downtempo, got {selected}"
    print("  [PASS] Priority selection works: Downtempo selected over Electronica")


def test_shpongle_case():
    """Test Shpongle case with multiple candidates."""
    print("Test 4: Shpongle case (multiple candidates)")
    
    mapping_text = """
chillout=Downtempo
chill out=Downtempo
ambient=Ambient
tribal=Organic
electronic=Electronica
breaks=Electronica

Psychill
Psybient
PsyDub
Prog-Psy
Prog-Trance
Downtempo
Organic
Melodic House & Techno
Chillhouse
Techno
Ambient
Electronica
"""
    
    config_data = parse_mapping_file(mapping_text)
    
    # Simulate Shpongle candidates
    candidate_clusters = {"Electronica", "Ambient", "Downtempo", "Organic"}
    
    # Should select Downtempo (comes first in priority among these 4)
    selected = None
    for priority_cluster in config_data.cluster_priority:
        if priority_cluster in candidate_clusters:
            selected = priority_cluster
            break
    
    assert selected == "Downtempo", f"Expected Downtempo, got {selected}"
    print("  [PASS] Shpongle case: Downtempo selected (highest priority among candidates)")


def test_electronica_fallback():
    """Test Electronica fallback when no priority match."""
    print("Test 5: Electronica fallback")
    
    mapping_text = """
electronic=Electronica

Psychill
Psybient
Downtempo
"""
    
    config_data = parse_mapping_file(mapping_text)
    
    # Only Electronica in candidates, but not in priority list
    candidate_clusters = {"Electronica"}
    
    # Should fallback to Electronica
    selected = None
    for priority_cluster in config_data.cluster_priority:
        if priority_cluster in candidate_clusters:
            selected = priority_cluster
            break
    
    # No match from priority, should use Electronica fallback
    if selected is None:
        electronica_candidates = [c for c in candidate_clusters if c.strip().lower() == "electronica"]
        if electronica_candidates:
            selected = electronica_candidates[0]
    
    assert selected == "Electronica", f"Expected Electronica fallback, got {selected}"
    print("  [PASS] Electronica fallback works")


if __name__ == "__main__":
    test_parse_mapping_file()
    test_parse_no_priority()
    test_priority_selection()
    test_shpongle_case()
    test_electronica_fallback()
    print("\nAll cluster priority tests passed!")

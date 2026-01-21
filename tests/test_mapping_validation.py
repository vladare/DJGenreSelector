"""
Test mapping rules validation.

Tests the extended validation logic that supports:
- Mapping rules: <pattern> = <ClusterName>
- Cluster priority list: <ClusterName>
"""


def _get_valid_clusters():
    """Get the set of valid cluster names.
    
    Valid clusters (exact, case-sensitive):
    Ambient, Psychill, Psybient, PsyDub, Organic, Downtempo,
    Chillhouse, Melodic House & Techno, Prog-Psy, Prog-Trance,
    Techno, Electronica
    """
    return {
        "Ambient", "Psychill", "Psybient", "PsyDub", "Organic",
        "Downtempo", "Chillhouse", "Melodic House & Techno",
        "Prog-Psy", "Prog-Trance", "Techno", "Electronica"
    }


def validate_mapping(mapping_text: str):
    """
    Validate mapping table syntax (test version).
    
    Returns:
        tuple: (errors, warnings, valid_rules, priority_entries, clusters_used)
    """
    errors = []
    warnings = []
    ALLOWED_CLUSTERS = _get_valid_clusters()
    
    # Track patterns to detect duplicates
    pattern_lines = {}  # pattern -> list of line numbers
    valid_rules = 0
    priority_entries = 0
    clusters_used = set()  # Initialize early
    
    for line_num, raw_line in enumerate(mapping_text.splitlines(), 1):
        stripped = raw_line.strip()
        
        # 1) Skip empty lines
        if not stripped:
            continue
        
        # 2) Skip comment/header lines
        # Lines starting with "#" → comment
        if stripped.startswith('#'):
            continue
        # Lines starting with "=" → section documentation
        # Only skip if the line starts with '=' at the very beginning (no leading whitespace)
        # This distinguishes "= SECTION" (documentation) from " = cluster" (malformed rule)
        if raw_line.startswith('='):
            # Skip if it's clearly documentation:
            # - Lines with only '=' characters (like "=====")
            # - Lines starting with "= " followed by text (like "= SECTION TITLE")
            if all(c == '=' for c in stripped) or (len(stripped) > 1 and stripped[1] == ' '):
                continue
        # Lines starting with "//" → comment (legacy support)
        if stripped.startswith('//'):
            continue
        
        # 3) Skip separator lines (lines with only separator characters)
        if all(c in '-_=* ' for c in stripped):
            continue
        
        # 4) Check if line contains '='
        if '=' in stripped:
            # This is a mapping rule line
            parts = stripped.split('=', 1)
            if len(parts) != 2:
                errors.append(f"Line {line_num}: invalid format (expected exactly one '=')")
                continue
            
            pattern = parts[0].strip()
            cluster = parts[1].strip()
            
            # Validate pattern is non-empty
            if not pattern:
                errors.append(f"Line {line_num}: empty pattern")
            
            # Validate cluster is non-empty
            if not cluster:
                errors.append(f"Line {line_num}: empty cluster name")
            elif cluster not in ALLOWED_CLUSTERS:
                errors.append(f"Line {line_num}: invalid cluster '{cluster}' (valid clusters: {', '.join(sorted(ALLOWED_CLUSTERS))})")
            
            # Track patterns for duplicate detection
            if pattern:
                pattern_norm = pattern.lower()  # Case-insensitive duplicate detection
                if pattern_norm not in pattern_lines:
                    pattern_lines[pattern_norm] = []
                pattern_lines[pattern_norm].append(line_num)
            
            # Count valid rules
            if pattern and cluster and cluster in ALLOWED_CLUSTERS:
                valid_rules += 1
        else:
            # This may be a cluster priority entry
            if stripped in ALLOWED_CLUSTERS:
                # Valid priority entry
                priority_entries += 1
            else:
                # Invalid line: not a mapping rule and not a valid cluster name
                errors.append(f"Line {line_num}: missing '=' (not a valid cluster name: '{stripped}')")
    
    # Check for duplicate patterns
    for pattern_norm, line_nums in pattern_lines.items():
        if len(line_nums) > 1:
            warnings.append(f"Duplicate pattern found on lines {', '.join(map(str, line_nums))}")
    
    # Count unique clusters used (from both rules and priority)
    for line in mapping_text.splitlines():
        line = line.strip()
        # Skip empty lines
        if not line:
            continue
        # Skip comment/header lines
        if line.startswith('#') or line.startswith('=') or line.startswith('//'):
            continue
        # Skip separator lines (lines with only separator characters)
        if all(c in '-_=* ' for c in line):
            continue
        if '=' in line:
            parts = line.split('=', 1)
            if len(parts) == 2:
                cluster = parts[1].strip()
                if cluster and cluster in ALLOWED_CLUSTERS:
                    clusters_used.add(cluster)
        else:
            if line in ALLOWED_CLUSTERS:
                clusters_used.add(line)
    
    return errors, warnings, valid_rules, priority_entries, clusters_used


def test_header_lines():
    """Test that header lines starting with '=' are skipped."""
    print("Test 1: Header lines starting with '='")
    
    mapping_text = """===========================================
= FINAL CLUSTER SELECTION (DOC ONLY)
===========================================
psytrance = Prog-Psy
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 0, f"Expected no errors, got: {errors}"
    assert rules == 1, f"Expected 1 rule, got {rules}"
    print("  [PASS] All lines starting with '=' are skipped (section documentation)")


def test_separator_lines():
    """Test that separator lines (only -, _, =, *, space) are skipped."""
    print("Test 2: Separator lines")
    
    mapping_text = """---
___
===
***
   - - -
psytrance = Prog-Psy
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 0, f"Expected no errors, got: {errors}"
    assert rules == 1, f"Expected 1 rule, got {rules}"
    print("  [PASS] Separator lines are skipped")


def test_comment_lines():
    """Test that pure comment lines starting with '#' are skipped."""
    print("Test 3: Comment lines")
    
    mapping_text = """# This is a comment
# Another comment
psytrance = Prog-Psy
// Also a comment
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 0, f"Expected no errors, got: {errors}"
    assert rules == 1, f"Expected 1 rule, got {rules}"
    print("  [PASS] Comment lines are skipped")


def test_mapping_rule_with_whitespace():
    """Test valid mapping rule with leading whitespace."""
    print("Test 4: Mapping rule with leading whitespace")
    
    mapping_text = """   psybient* = Psybient
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 0, f"Expected no errors, got: {errors}"
    assert rules == 1, f"Expected 1 rule, got {rules}"
    print("  [PASS] Mapping rule with leading whitespace is valid")


def test_valid_priority_lines():
    """Test valid priority-only lines."""
    print("Test 5: Valid priority lines")
    
    mapping_text = """Psychill
Psybient
Melodic House & Techno
Electronica
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 0, f"Expected no errors, got: {errors}"
    assert priority == 4, f"Expected 4 priority entries, got {priority}"
    assert len(clusters) == 4, f"Expected 4 clusters, got {len(clusters)}"
    print("  [PASS] Valid priority lines are accepted")


def test_invalid_line_without_equals():
    """Test invalid non-empty line without '=' and not in ALLOWED_CLUSTERS."""
    print("Test 6: Invalid line without '='")
    
    mapping_text = """InvalidClusterName
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 1, f"Expected 1 error, got: {errors}"
    assert "missing '='" in errors[0], f"Expected 'missing =' error, got: {errors[0]}"
    print("  [PASS] Invalid line without '=' triggers error")


def test_mixed_rules_and_priority():
    """Test mixed mapping rules and priority entries."""
    print("Test 7: Mixed rules and priority")
    
    mapping_text = """psytrance = Prog-Psy
chillout = Downtempo

Psychill
Psybient
Electronica
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 0, f"Expected no errors, got: {errors}"
    assert rules == 2, f"Expected 2 rules, got {rules}"
    assert priority == 3, f"Expected 3 priority entries, got {priority}"
    assert len(clusters) == 5, f"Expected 5 clusters, got {len(clusters)}"
    print("  [PASS] Mixed rules and priority work correctly")


def test_duplicate_patterns():
    """Test duplicate pattern detection."""
    print("Test 8: Duplicate patterns")
    
    mapping_text = """psytrance = Prog-Psy
PSYTRANCE = Psybient
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 0, f"Expected no errors, got: {errors}"
    assert len(warnings) == 1, f"Expected 1 warning, got: {warnings}"
    assert "Duplicate pattern" in warnings[0], f"Expected duplicate pattern warning, got: {warnings[0]}"
    print("  [PASS] Duplicate patterns are detected")


def test_empty_pattern():
    """Test empty pattern validation."""
    print("Test 9: Empty pattern")
    
    mapping_text = """ = Prog-Psy
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 1, f"Expected 1 error, got: {errors}"
    assert "empty pattern" in errors[0].lower(), f"Expected empty pattern error, got: {errors[0]}"
    print("  [PASS] Empty pattern triggers error")


def test_invalid_cluster_name():
    """Test invalid cluster name in mapping rule."""
    print("Test 10: Invalid cluster name")
    
    mapping_text = """psytrance = InvalidCluster
"""
    
    errors, warnings, rules, priority, clusters = validate_mapping(mapping_text)
    
    assert len(errors) == 1, f"Expected 1 error, got: {errors}"
    assert "invalid cluster" in errors[0].lower(), f"Expected invalid cluster error, got: {errors[0]}"
    print("  [PASS] Invalid cluster name triggers error")


if __name__ == "__main__":
    test_header_lines()
    test_separator_lines()
    test_comment_lines()
    test_mapping_rule_with_whitespace()
    test_valid_priority_lines()
    test_invalid_line_without_equals()
    test_mixed_rules_and_priority()
    test_duplicate_patterns()
    test_empty_pattern()
    test_invalid_cluster_name()
    print("\nAll mapping validation tests passed!")

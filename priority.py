"""
ai/priority.py
==============
Rule-Based Repair Priority Calculation Module

This module determines the urgency of road repairs by combining:
1. AI-estimated damage severity (High, Medium, Low, No damage detected)
2. Traffic level on the road (High, Medium, Low)
3. Specific damage characteristics (presence of potholes vs cracks)

IMPORTANT DISCLAIMER:
Repair priority is a rule-based decision support recommendation to help
municipal authorities triage road inspections. It is NOT an engineering
structural assessment.
"""


def calculate_priority(severity_level, traffic_level, damage_count=0, detections=None):
    """
    Calculate repair priority based on damage severity and road traffic level.

    Parameters:
    -----------
    severity_level : str
        Severity determined by AI ("High", "Medium", "Low", "No damage detected").
    traffic_level : str
        Traffic volume entered by user ("High", "Medium", "Low").
    damage_count : int, optional
        Number of verified damage instances (cracks + potholes).
    detections : list of dict, optional
        List of detection objects with keys 'name' and 'confidence'.

    Returns:
    --------
    dict:
        {
            "level": "Critical" | "High" | "Medium" | "Low",
            "traffic_level": "High" | "Medium" | "Low",
            "reason": str,
            "badge_class": str
        }
    """
    # Normalize inputs
    sev = str(severity_level).strip()
    traffic = str(traffic_level).strip().capitalize()

    # Default fallback for traffic if invalid
    if traffic not in {"Low", "Medium", "High"}:
        traffic = "Medium"

    # Count potholes specifically (potholes present higher immediate hazard)
    pothole_count = 0
    if detections:
        for d in detections:
            if d.get("name") == "Potholes":
                pothole_count += 1

    # Case 0: No damage detected
    if sev == "No damage detected" or damage_count == 0:
        return {
            "level": "Low",
            "traffic_level": traffic,
            "reason": "No structural cracks or potholes were detected in the photograph. Routine monitoring advised.",
            "badge_class": "priority-low"
        }

    # Case 1: High Severity Damage
    if sev == "High":
        if traffic == "High":
            return {
                "level": "Critical",
                "traffic_level": traffic,
                "reason": "High damage severity on a heavily trafficked road poses immediate safety and congestion hazards. Immediate dispatch required.",
                "badge_class": "priority-critical"
            }
        elif traffic == "Medium":
            # If multiple potholes exist, elevate to Critical
            if pothole_count >= 2:
                return {
                    "level": "Critical",
                    "traffic_level": traffic,
                    "reason": "High severity with multiple active potholes on a medium-traffic corridor requires urgent intervention.",
                    "badge_class": "priority-critical"
                }
            return {
                "level": "High",
                "traffic_level": traffic,
                "reason": "High damage severity on a moderate-traffic corridor requires scheduled urgent inspection within 24-48 hours.",
                "badge_class": "priority-high"
            }
        else:  # traffic == "Low"
            return {
                "level": "High",
                "traffic_level": traffic,
                "reason": "Extensive road damage detected. While traffic volume is low, repair is required before conditions worsen.",
                "badge_class": "priority-high"
            }

    # Case 2: Medium Severity Damage
    elif sev == "Medium":
        if traffic == "High":
            return {
                "level": "High",
                "traffic_level": traffic,
                "reason": "Moderate damage on a high-traffic roadway can deteriorate rapidly under continuous vehicle loads.",
                "badge_class": "priority-high"
            }
        elif traffic == "Medium":
            return {
                "level": "Medium",
                "traffic_level": traffic,
                "reason": "Moderate damage on a standard traffic road. Scheduled repair within the regular maintenance cycle recommended.",
                "badge_class": "priority-medium"
            }
        else:  # traffic == "Low"
            return {
                "level": "Medium",
                "traffic_level": traffic,
                "reason": "Moderate damage detected on a low-traffic street. Safe for normal passage, queue for standard maintenance.",
                "badge_class": "priority-medium"
            }

    # Case 3: Low Severity Damage
    else:
        if traffic == "High":
            return {
                "level": "Medium",
                "traffic_level": traffic,
                "reason": "Minor surface wear on a high-traffic road. Monitor closely to prevent crack expansion under heavy volume.",
                "badge_class": "priority-medium"
            }
        elif traffic == "Medium":
            return {
                "level": "Low",
                "traffic_level": traffic,
                "reason": "Minor visible defects on a medium-traffic road. Regular monitoring and preventive surface treatment advised.",
                "badge_class": "priority-low"
            }
        else:  # traffic == "Low"
            return {
                "level": "Low",
                "traffic_level": traffic,
                "reason": "Minor surface defects with low vehicle usage. Assigned low priority for routine periodic review.",
                "badge_class": "priority-low"
            }

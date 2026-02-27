import numpy as np

def calculate_angle(a, b, c):
    """Calculates the 3D angle between three landmarks."""
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    if angle > 180.0:
        angle = 360 - angle
    return angle

def classify_shot(metrics):
    """Classifies the batting posture based on average elbow angle."""
    frames = metrics.get("total_frames_analyzed", 0)
    avg_elbow = metrics.get("average_elbow_angle", 0)
    
    if frames == 0:
        return "No player detected"

    if avg_elbow > 150:
        return "Full Extension (Lofted Shot / Drive)"
    elif 110 < avg_elbow <= 150:
        return "Balanced Stance (Ideal Defensive/Push)"
    elif 90 < avg_elbow <= 110:
        return "Compact Posture (Forward Defense)"
    else:
        return "Tight Room (Possible Cut/Pull)"
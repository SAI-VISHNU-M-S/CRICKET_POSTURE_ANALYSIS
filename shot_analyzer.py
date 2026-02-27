import cv2
import mediapipe as mp
import numpy as np
import os
import uuid
from utils import calculate_angle, classify_shot

mp_pose = mp.solutions.pose

def analyze_cricket_shot(video_path):
    output_filename = f"processed_{uuid.uuid4().hex}.mp4"
    output_path = os.path.join("outputs", output_filename)
    
    cap = cv2.VideoCapture(video_path)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    angles = []
    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break
                
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(image)
            
            if results.pose_landmarks:
                lm = results.pose_landmarks.landmark
                shoulder = [lm[11].x, lm[11].y]
                elbow = [lm[13].x, lm[13].y]
                wrist = [lm[15].x, lm[15].y]
                
                ang = calculate_angle(shoulder, elbow, wrist)
                angles.append(ang)
                
                cv2.putText(frame, f"Angle: {int(ang)}", (50, 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            out.write(frame)
            
    cap.release()
    out.release()
    
    avg_angle = sum(angles) / len(angles) if angles else 0
    metrics = {"average_elbow_angle": round(avg_angle, 2), "total_frames_analyzed": len(angles)}
    
    return {
        "shot_type": classify_shot(metrics),
        "metrics": metrics,
        "video_url": f"outputs/{output_filename}"
    }
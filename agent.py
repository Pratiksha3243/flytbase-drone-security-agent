import re
from datetime import datetime
from database import save_frame, save_alert

PATTERNS = {
 "person":r"\b(person|people|man|woman|worker|guard)\b",
 "truck":r"\b(truck|pickup|ford f150|f150)\b",
 "van":r"\bvan\b", "car":r"\b(car|sedan|suv)\b"
}

def analyse_frame(raw):
    text = raw["description"].lower()
    objects = [name for name, pattern in PATTERNS.items() if re.search(pattern,text)]
    ts = datetime.fromisoformat(raw["timestamp"])
    night = ts.hour >= 22 or ts.hour < 5
    loiter_words = ("standing","remain","still","loiter")
    loiter = "person" in objects and any(w in text for w in loiter_words)
    severity, event = "Info", "Observation"
    if night and loiter: severity, event = "High", "Night-time loitering"
    elif "person" in objects: event = "Person detected"
    elif "truck" in objects: event = "Truck detected"
    elif "van" in objects: event = "Van detected"
    elif "car" in objects: event = "Car detected"
    return {**raw,"objects":objects,"event_type":event,"severity":severity}

def process_frames(raw_frames):
    processed, alerts = [], []
    for raw in raw_frames:
        f = analyse_frame(raw); save_frame(f); processed.append(f)
        if f["severity"] == "High":
            a = {"timestamp":f["timestamp"],"location":f["location"],"severity":"High",
                 "message":f'Possible night-time loitering: person detected near {f["location"]}. Review frame {f["frame_id"]}.',
                 "frame_id":f["frame_id"]}
            save_alert(a); alerts.append(a)
    return processed, alerts

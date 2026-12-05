import json
from app.analyzer import analyze_file

def test_csv_summary():
    result = analyze_file("metrics.csv", b"name,value\na,2\nb,4\n")
    assert result["rows"] == 2
    assert result["columns"] == 2
    assert result["numeric_summary"]["value"]["mean"] == 3

def test_json_object_preview():
    result = analyze_file("config.json", json.dumps({"enabled": True}).encode())
    assert result["kind"] == "json"

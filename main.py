from datetime import datetime, timezone


# Format 1 → Already close to final

def convertFromFormat1(jsonObject):
    """
    Format 1 is mostly aligned with target structure.
    Ensures correct data types.
    """
    try:
        return {
            "deviceID": jsonObject.get("deviceID"),
            "deviceType": jsonObject.get("deviceType"),
            "timestamp": int(jsonObject.get("timestamp")),  # already in ms
            "location": jsonObject.get("location"),
            "operationStatus": jsonObject.get("operationStatus"),
            "temp": float(jsonObject.get("temp"))
        }

    except Exception as e:
        print(f"Error in Format1: {e}")
        return None



# Format 2 - Needs transformation

def convertFromFormat2(jsonObject):
    """
    Convert nested Format 2 into unified flat structure.

    Key handling:
    - ISO timestamp → milliseconds (UTC fixed)
    - Flatten nested JSON
    - Build location string
    """

    try:
        # Timestamp Handling
        timestamp_str = jsonObject.get("timestamp")

        try:
            dt = datetime.strptime(timestamp_str, "%Y-%m-%dT%H:%M:%S.%fZ")
        except ValueError:
            dt = datetime.strptime(timestamp_str, "%Y-%m-%dT%H:%M:%SZ")

    
        dt = dt.replace(tzinfo=timezone.utc)

        timestamp_ms = int(dt.timestamp() * 1000)

        # -------- Location --------
        location = "/".join([
            jsonObject.get("country"),
            jsonObject.get("city"),
            jsonObject.get("area"),
            jsonObject.get("factory"),
            jsonObject.get("section")
        ])

        # -------- Final Mapping --------
        return {
            "deviceID": jsonObject.get("device", {}).get("id"),
            "deviceType": jsonObject.get("device", {}).get("type"),
            "timestamp": timestamp_ms,
            "location": location,
            "operationStatus": jsonObject.get("data", {}).get("status"),
            "temp": float(jsonObject.get("data", {}).get("temperature"))
        }

    except Exception as e:
        print(f"Error in Format2: {e}")
        return None


# Test Runner (Local Testing)

if __name__ == "__main__":
    import json

    try:
        # 🔥 FIX: UTF-8 encoding (important for special characters)
        with open("data-1.json", encoding="utf-8") as f:
            data1 = json.load(f)

        with open("data-2.json", encoding="utf-8") as f:
            data2 = json.load(f)

        with open("data-result.json", encoding="utf-8") as f:
            expected = json.load(f)

        # Run conversions
        result1 = convertFromFormat1(data1)
        result2 = convertFromFormat2(data2)

        # Validate
        print("Format 1 Correct:", result1 == expected)
        print("Format 2 Correct:", result2 == expected)

        print("\nConverted Output (Format 2):")
        print(result2)

    except Exception as e:
        print(f"Error running test: {e}")
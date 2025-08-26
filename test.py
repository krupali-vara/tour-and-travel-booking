import http.client
import json

conn = http.client.HTTPSConnection("google-map-places-new-v2.p.rapidapi.com")

payload_dict = {
    "input": "Restaurant",
    "locationBias": {
        "circle": {
            "center": {"latitude": 40, "longitude": -110},
            "radius": 10000
        }
    },
    "includedPrimaryTypes": [],
    "includedRegionCodes": [],
    "languageCode": "",
    "regionCode": "",
    "origin": {"latitude": 0, "longitude": 0},
    "inputOffset": 0,
    "includeQueryPredictions": True,
    "sessionToken": ""
}

payload = json.dumps(payload_dict)

headers = {
    'x-rapidapi-key': "68015c2260msh82e038482de7b68p140696jsnf5056445910b",
    'x-rapidapi-host': "google-map-places-new-v2.p.rapidapi.com",
    'Content-Type': "application/json",
    'X-Goog-FieldMask': "*"
}

conn.request("POST", "/v1/places:autocomplete", payload, headers)

res = conn.getresponse()
data = res.read()

print(data.decode("utf-8"))

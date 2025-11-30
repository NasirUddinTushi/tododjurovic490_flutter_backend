import requests

OPENTRIPMAP_API_KEY = "5ae2e3f221c38a28845f05b6a0a2630c3888e651c09d50d762481b07"

latitude = 51.5074456
longitude = -0.1277653
radius = 20000  # 20 km
limit = 50

url = (
    f"https://api.opentripmap.com/0.1/en/places/radius?"
    f"radius={radius}&lon={longitude}&lat={latitude}&limit={limit}&apikey={OPENTRIPMAP_API_KEY}"
)

resp = requests.get(url, timeout=15)
data = resp.json()

features = data.get("features", [])
print(f"Found {len(features)} nearby places.")

for place in features[:10]:  # print top 10 for testing
    props = place["properties"]
    name = props.get("name")
    rate = props.get("rate")
    kinds = props.get("kinds")
    print(f"{name} | Rate: {rate} | Kinds: {kinds}")

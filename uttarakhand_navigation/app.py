import json
import heapq
from flask import Flask, request, render_template
import folium

app = Flask(__name__)
GRAPH_FILE = 'uttarakhand_distances.json'


# -------------------- Utility Functions --------------------
def load_graph(file_path):
    with open(file_path, 'r') as f:
        data = json.load(f)
    graph = {city: {} for city in data["cities"]}
    for edge in data["distances"]:
        graph[edge["from"]][edge["to"]] = edge["distance"]
        graph[edge["to"]][edge["from"]] = edge["distance"]  # undirected
    return graph


def dijkstra(graph, source, destination):
    if source not in graph or destination not in graph:
        return None, None
    if source == destination:
        return 0, [source]

    queue = [(0, source, [source])]
    visited = set()
    while queue:
        dist, city, path = heapq.heappop(queue)
        if city == destination:
            return dist, path
        visited.add(city)
        for neighbor, weight in graph[city].items():
            if neighbor not in visited:
                heapq.heappush(queue, (dist + weight, neighbor, path + [neighbor]))
    return None, None


def draw_route(path, markers):
    m = folium.Map(location=[30.0668, 79.0193], zoom_start=7)
    for idx, city in enumerate(path):
        color = "green" if idx == 0 else "red" if idx == len(path)-1 else "blue"
        folium.Marker(markers[city], popup=city, icon=folium.Icon(color=color)).add_to(m)
    folium.PolyLine([markers[city] for city in path], color="blue").add_to(m)
    m.save("static/uttarakhand_map.html")


# -------------------- Flask Routes --------------------
@app.route("/", methods=["GET", "POST"])
def index():
    graph = load_graph(GRAPH_FILE)
    cities = sorted(graph.keys())
    if request.method == "POST":
        src = request.form["source"]
        dst = request.form["destination"]
        if src == dst:
            return render_template("index.html", cities=cities,
                                   error="Source and destination must be different.")
        dist, path = dijkstra(graph, src, dst)
        if dist is None:
            return render_template("index.html", cities=cities,
                                   error="No route exists between selected cities.")

        # (Optional) markers with sample coordinates
        markers = {
            "Dehradun": [30.3165, 78.0322],
            "Haridwar": [29.9457, 78.1642],
            "Rishikesh": [30.0869, 78.2676],
            "Nainital": [29.3919, 79.4542],
            "Almora": [29.597, 79.6591],
            "Haldwani": [29.2183, 79.5127]
        }
        draw_route(path, markers)

        return render_template("result.html", path=path, distance=dist)

    return render_template("index.html", cities=cities)


if __name__ == "__main__":
    app.run(debug=True)

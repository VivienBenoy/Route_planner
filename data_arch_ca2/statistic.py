from neo4j import GraphDatabase
import matplotlib.pyplot as plt
from scipy.stats import describe

#Connect to the database
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "dataarch") 

driver = GraphDatabase.driver(URI, auth=AUTH)
driver.verify_connectivity()

#Find the total number of nodes, relationships and zones
with driver.session() as session:
    print("Node counts:")
    result = session.run("MATCH (n) RETURN labels(n)[0] AS label, count(*) AS count")
    node_counts = []
    for record in result:
        print(record["label"], ":", record["count"])
        node_counts.append((record["label"], record["count"]))

    print("\nRelationship counts:")
    result = session.run("MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS count")
    rel_counts = []
    for record in result:
        print(record["type"], ":", record["count"])
        rel_counts.append((record["type"], record["count"]))

    print("\nStations by zone:")
    result = session.run("MATCH (s:Station) RETURN s.zone AS zone, count(*) AS count ORDER BY zone")
    zone_counts = []
    for record in result:
        print("Zone", record["zone"], ":", record["count"])
        zone_counts.append((record["zone"], record["count"]))

#Plot bar chart for each counts retrieved above
def plot_bar_chart(title, labels, values, xlabel, ylabel):
    plt.figure(figsize=(6, 4))
    plt.bar(labels, values)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

#Function call to plot the graphs
if node_counts:
    labels, values = zip(*node_counts)
    plot_bar_chart("Node Types", labels, values, "Label", "Count")

if rel_counts:
    labels, values = zip(*rel_counts)
    plot_bar_chart("Relationship Types", labels, values, "Type", "Count")

if zone_counts:
    labels, values = zip(*zone_counts)
    plot_bar_chart("Stations by Zone", labels, values, "Zone", "Count")

#Summary Statistics
if rel_counts:
    values = [count for _, count in rel_counts]
    stats = describe(values)
    print("\nRelationship Stats:")
    print("Min:", stats.minmax[0])
    print("Max:", stats.minmax[1])
    print("Mean:", round(stats.mean, 2))
    print("Variance:", round(stats.variance, 2))

driver.close()

    

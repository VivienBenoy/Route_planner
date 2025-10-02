import argparse
import pandas as pd
from neo4j import GraphDatabase

#Connection to the database
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "dataarch")

driver = GraphDatabase.driver(URI, auth=AUTH)
driver.verify_connectivity()

#Call in the GDS library after having added the plugin
def create_graph_projection():
    #Drop any previous graph projections
    with driver.session() as session:
        session.run("CALL gds.graph.drop('railway', false) YIELD graphName")
        #Create new projection using train and station nodes
        session.run("""
            CALL gds.graph.project(
                'railway',
                'Station',
                {
                    TRAIN: {
                        type: 'TRAIN',
                        properties: 'distance'
                    }
                }
            )
        """)

#Shortest path using Dijkstra algorithm
def find_shortest_path(origin, destination):
    query = """
    MATCH (source:Station {name: $origin}), (target:Station {name: $destination})
    CALL gds.shortestPath.dijkstra.stream('railway', {
        sourceNode: source,
        targetNodes: target,
        relationshipWeightProperty: 'distance'
    })
    YIELD totalCost, nodeIds
    RETURN
        totalCost,
        [nodeId IN nodeIds | gds.util.asNode(nodeId).name] AS nodeNames
    """
    with driver.session() as session:
        result = session.run(query, origin=origin, destination=destination)
        record = result.single()
        if record:
            route = record["nodeNames"]
            cost = record["totalCost"]
            print("Route:")
            for i, name in enumerate(route):
                print(f"  {i+1}. {name}")
            print("Total estimated distance:",cost, "km")
            #Save the route to excel file
            df = pd.DataFrame({
                "Step": list(range(1, len(route) + 1)),
                "Station": route
            })
            df.to_csv("route_output.csv", index=False)
        else:
            print("No route found.")

if __name__ == "__main__":
    #Parsing for command line for origin and destination stations
    parser = argparse.ArgumentParser(description="Indian Railways Route Planner using Neo4j + GDS")
    parser.add_argument("--origin", required=True, help="Origin station name")
    parser.add_argument("--destination", required=True, help="Destination station name")
    args = parser.parse_args()
    create_graph_projection()
    find_shortest_path(args.origin, args.destination)
    driver.close()


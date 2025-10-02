from neo4j import GraphDatabase
import pandas as pd

#Establish connection to Neo4J
URI = "bolt://localhost:7687"
AUTH = ("neo4j", "dataarch")
driver = GraphDatabase.driver(URI, auth=AUTH)
driver.verify_connectivity()

#Import data from dataset and remove missing values
schedule = pd.read_csv("data/train_schedule.csv")
schedule = schedule.dropna(subset=['Train_No', 'Station_Code', 'SN', 'Distance', 'Station_Name'])
schedule = schedule.sort_values(by=['Train_No', 'SN'])

#Delete all previous data available on the databaase
with driver.session() as session:
    session.run("MATCH (n) DETACH DELETE n")

#Create the station nodes for unique stations
station_query = "MERGE (:Station {id: $code, name: $name, zone: '1'})"
unique_stations = schedule[['Station_Code', 'Station_Name']].drop_duplicates()

with driver.session() as session:
    for _, row in unique_stations.iterrows():
        session.run(
            station_query,
            code=row['Station_Code'],
            name=row['Station_Name']
        )

#Create line nodes using train number
line_query = "MERGE (:Line {id: $id, name: $name})"
unique_trains = schedule['Train_No'].unique()

with driver.session() as session:
    for train in unique_trains:
        session.run(
            line_query,
            id=str(train),
            name=f"Train {train}"
        )

#Connect stations having the same train
connection_query = """
MATCH (s1:Station {id: $from_station}), (s2:Station {id: $to_station})
CREATE (s1)-[:TRAIN {
    line: $line,
    distance: $distance
}]->(s2)
"""
with driver.session() as session:
    for train_no, group in schedule.groupby('Train_No'):
        group = group.sort_values('SN')
        prev_row = None
        for _, row in group.iterrows():
            if prev_row is not None:
                try:
                    #Calculate the distance between two stations
                    d1 = float(prev_row['Distance'])
                    d2 = float(row['Distance'])
                    distance_diff = max(d2 - d1, 0.1)

                    #Makes sure that during route planning it doesnt skip the stations in between
                    if distance_diff > 50:
                        distance_diff += 500
                    session.run(
                        connection_query,
                        from_station=prev_row['Station_Code'],
                        to_station=row['Station_Code'],
                        line=str(train_no),
                        distance=round(distance_diff, 2)
                    )
                except:
                    continue
            prev_row = row

driver.close()
print("Data loading complete.")
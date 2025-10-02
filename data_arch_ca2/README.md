Dataset: Indian Railways from kaggle https://www.kaggle.com/datasets/arihantjain09/indian-railways-latest

File used: train_schedule.csv

Project Description: Develops a graph-based route plan of the Indian Railways using Neo4J and Python. It transforms the data from the train schedules file into a graph structure which helps in pathfinding using Dijkstra's shortest path algorithm. It uses command line prompt to ask the user to input the start and end destinations and the application returns the shortest route between them and the estimated travel time for that journey.

Technologies Used
-Neo4j Desktop
-Python 3
-Pandas
-Visual Studio Code for script writing.

Python_Load.py loads the dataset into the database and splits it into nodes.
Statistic.py shows the descriptive statistics of the data and also a visual representation of the number of nodes, zones and routes through a bar chart.
planner.py contains all the code for planning the routes.

Expected Outputs:

A Neo4j graph of all Indian Railways train routes
Shortest path between any two stations (by name or code)
Segment-by-segment statistics using SciPy
A simple matplotlib route visualization

Running the scripts
-python data_load.py
-python statistic.py
-python planner.py --origin "Delhi" --destination "Kanpur"
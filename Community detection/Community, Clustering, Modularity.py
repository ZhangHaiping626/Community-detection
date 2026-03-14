# Calculation of Community detection, Clustering coefficient, and Modularity
# =============================================================================
# Study area: Tibetan Plateau
# Description: This script uses the Louvain method for community detection and calculates two network metrics: (1) Modularity (Q) – measures the strength of the community structure. (2) Clustering coefficient – measures the clustering level of nodes. The results are exported as a CSV file for further analysis.
# Dependencies: networkx, geopandas, python-louvain, numpy
# Usage: Set the input file paths in the "User Settings" section below,then run the script.
# =============================================================================

import networkx as nx
import geopandas as gpd
import community as community_louvain
import numpy as np
import random

# =============================================================================
# User Settings — Please modify the paths below before running
# =============================================================================

# Path to the node shapefile
nodes_file = "your/path/to/nodes.shp"

# Path to the edge shapefile (ecological corridors)
edges_file = "your/path/to/edges.shp"

# Output path for saving community and clustering results as a csv file
output_file = "your/path/to/output/community_clustering.csv"

# Random seed for reproducibility
random_seed = 42 #(The seed value can be set to any integer.)

# =============================================================================
# Initialization
# =============================================================================

random.seed(random_seed)
np.random.seed(random_seed)

# =============================================================================
# Step 1: Load data
# =============================================================================

# Read node and edge shapefiles
nodes_gdf = gpd.read_file(nodes_file)
edges_gdf = gpd.read_file(edges_file)

# Build undirected graph
G = nx.Graph()

# Add nodes (Note: Replace 'id_2' with the actual unique ID field name )
for index, row in nodes_gdf.iterrows():
    G.add_node(row['id_2'], pos=(row.geometry.x, row.geometry.y))
    
# Add edges (From_Core = starting node ID column, To_Core = ending node ID column, CW_Dist = edge weight column)
for index, row in edges_gdf.iterrows():
    G.add_edge(row['From_Core'], row['To_Core'], weight=row['CW_Dist'])
    
# =============================================================================
# Step 2: Community detection using the Louvain method
# =============================================================================

# Detect communities using the Louvain algorithm
partition = community_louvain.best_partition(G, random_state=random_seed)

# Calculate modularity Q
modularity = community_louvain.modularity(partition, G)
print(f"Modularity Q: {modularity:.4f}")

# Map community labels to node GeoDataFrame
nodes_gdf['community'] = nodes_gdf['id_2'].map(partition)
nodes_gdf['community_name'] = nodes_gdf['community'].map(lambda x: f"A{x+1}")

# =============================================================================
# Step 3: Calculate clustering coefficients
# =============================================================================

# Clustering coefficient for each node
clustering_coeffs = nx.clustering(G)

# Average clustering coefficient (clustering coefficient level)
average_clustering = nx.average_clustering(G)
print(f"Average Clustering Coefficient: {average_clustering:.4f}")

# Map clustering coefficients to node GeoDataFrame
nodes_gdf['clustering_coefficient'] = nodes_gdf['id_2'].map(clustering_coeffs)

# =============================================================================
# Step 4: Export results to CSV
# =============================================================================

node_community_df = nodes_gdf[['id_2', 'community', 'community_name', 'clustering_coefficient']]
node_community_df.to_csv(output_file, index=False)
print(f"Community and clustering results have been saved to: {output_file}")
"""Neo4j dependency graph exporter with offline Cypher fallback."""

from __future__ import annotations

from typing import Any, Dict, List


class Neo4jBuilder:
    """Sync a NetworkX dependency graph to Neo4j or generate Cypher statements."""

    def __init__(self, uri: str = "bolt://localhost:7687", user: str = "neo4j", password: str = "test"):
        self.uri = uri
        self.user = user
        self.password = password

    def to_cypher(self, networkx_graph: Any) -> List[str]:
        """Convert a NetworkX graph into MERGE Cypher statements."""
        statements: List[str] = []
        for node_id, attrs in networkx_graph.nodes(data=True):
            label = str(attrs.get("type", "Component")).capitalize()
            name = str(attrs.get("name", node_id)).replace("'", "\\'")
            statements.append(
                f"MERGE (n:{label} {{id: '{node_id}'}}) SET n.name = '{name}';"
            )
        for src, dst, attrs in networkx_graph.edges(data=True):
            rel = str(attrs.get("type", "DEPENDS_ON")).upper()
            statements.append(
                f"MATCH (a {{id: '{src}'}}), (b {{id: '{dst}'}}) MERGE (a)-[:{rel}]->(b);"
            )
        return statements

    def sync_graph(self, networkx_graph: Any) -> Dict[str, Any]:
        """Sync NetworkX graph to Neo4j if driver is available, else return Cypher payload."""
        statements = self.to_cypher(networkx_graph)
        try:
            from neo4j import GraphDatabase  # type: ignore[import-not-found]

            driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            with driver.session() as session:
                for stmt in statements:
                    session.run(stmt)
            driver.close()
            return {"synced": True, "mode": "neo4j", "statements": len(statements)}
        except Exception:
            return {"synced": False, "mode": "offline_cypher", "statements": statements}

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
GRAPHML_PATH = MODULE_DIR / "mahabharata_guna_network.graphml"
HTML_PATH = MODULE_DIR / "mahabharata_causal_explorer.html"
NS = {"g": "http://graphml.graphdrawing.org/xmlns"}


class TestMahabharataNetwork(unittest.TestCase):
    def test_graphml_schema_counts_and_endpoints(self) -> None:
        root = ET.parse(GRAPHML_PATH).getroot()
        declared_keys = {k.attrib["id"] for k in root.findall("g:key", NS)}
        graph = root.find("g:graph", NS)
        self.assertIsNotNone(graph)
        assert graph is not None
        self.assertEqual(graph.attrib.get("edgedefault"), "directed")

        nodes = graph.findall("g:node", NS)
        edges = graph.findall("g:edge", NS)
        self.assertEqual(len(nodes), 20)
        self.assertEqual(len(edges), 26)

        node_ids = [n.attrib["id"] for n in nodes]
        self.assertEqual(len(node_ids), len(set(node_ids)))
        node_set = set(node_ids)

        circuits: dict[str, int] = {"binding": 0, "pivot": 0, "liberating": 0}
        for node in nodes:
            data_map = {}
            for d in node.findall("g:data", NS):
                self.assertIn(d.attrib["key"], declared_keys)
                data_map[d.attrib["key"]] = (d.text or "").strip()
            circuit = data_map.get("d_circuit", "").lower()
            if circuit.startswith("binding"):
                circuits["binding"] += 1
            elif circuit == "pivot":
                circuits["pivot"] += 1
            elif circuit.startswith("liberating"):
                circuits["liberating"] += 1
        self.assertEqual(circuits, {"binding": 12, "pivot": 1, "liberating": 7})

        edge_ids: set[str] = set()
        loops_seen: set[str] = set()
        for edge in edges:
            eid = edge.attrib["id"]
            self.assertNotIn(eid, edge_ids)
            edge_ids.add(eid)
            self.assertIn(edge.attrib["source"], node_set)
            self.assertIn(edge.attrib["target"], node_set)
            for d in edge.findall("g:data", NS):
                self.assertIn(d.attrib["key"], declared_keys)
                if d.attrib["key"] == "e_loop" and d.text:
                    loops_seen.update(part.strip() for part in d.text.split(",") if part.strip())

        self.assertEqual(
            loops_seen,
            {
                "Loop1_BlockedDesire",
                "Loop2_FulfilledDesire",
                "Loop3_ComparisonSpiral",
                "Loop4_SingleSwitchReversal",
            },
        )

    def test_html_explorer_matches_graphml_parity(self) -> None:
        root = ET.parse(GRAPHML_PATH).getroot()
        graph = root.find("g:graph", NS)
        assert graph is not None
        g_nodes = sorted(n.attrib["id"].split("_", 1)[0] for n in graph.findall("g:node", NS))
        g_edges = sorted(
            (e.attrib["source"].split("_", 1)[0], e.attrib["target"].split("_", 1)[0])
            for e in graph.findall("g:edge", NS)
        )

        html = HTML_PATH.read_text(encoding="utf-8")
        h_nodes = sorted(re.findall(r'\{\s*id:"(N\d+)"', html))
        h_edges = sorted(re.findall(r'\{\s*s:"(N\d+)",\s*t:"(N\d+)"', html))
        self.assertEqual(h_nodes, g_nodes)
        self.assertEqual(h_edges, g_edges)
        self.assertIn('id="nodeSearch"', html)
        self.assertIn('class="jump-link"', html)


if __name__ == "__main__":
    unittest.main()

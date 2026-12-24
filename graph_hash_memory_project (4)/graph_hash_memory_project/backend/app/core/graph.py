import networkx as nx
import json
import os
from typing import List, Dict, Any
from app.core.config import config
from app.core.search import search_engine

class GraphManager:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.load_graph()

    def load_graph(self):
        if os.path.exists(config.GRAPH_FILE):
            try:
                with open(config.GRAPH_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for node in data.get("nodes", []):
                        self.graph.add_node(node["id"], **node)
                    for link in data.get("links", []):
                        self.graph.add_edge(link["source"], link["target"], **link)
                # Only use file data if it has real-world nodes
                if self.graph.number_of_nodes() >= 30:
                    print(f"Loaded graph with {self.graph.number_of_nodes()} nodes.")
                else:
                    print("Graph file has too few nodes, reinitializing with real-world data...")
                    self.graph.clear()
                    self.initialize_demo_data()
            except Exception as e:
                print(f"Error loading graph: {e}")
                self.initialize_demo_data()
        else:
            self.initialize_demo_data()
        self._sync_search_engine()

    def initialize_demo_data(self):
        # ── EDUCATION DOMAIN ──
        edu_nodes = [
            {"id": "edu_bloom", "text": "Bloom's Taxonomy is a hierarchical framework for classifying educational learning objectives into levels of complexity: Remember, Understand, Apply, Analyze, Evaluate, Create.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Bloom%27s_taxonomy"},
            {"id": "edu_montessori", "text": "The Montessori method emphasizes self-directed activity, hands-on learning, and collaborative play in child education.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Montessori_education"},
            {"id": "edu_mooc", "text": "Massive Open Online Courses (MOOCs) provide free online education at scale through platforms like Coursera, edX, and Khan Academy.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Massive_open_online_course"},
            {"id": "edu_pedagogy", "text": "Pedagogy is the method and practice of teaching, encompassing instructional strategies, assessment techniques, and curriculum design.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Pedagogy"},
            {"id": "edu_elearning", "text": "E-learning uses electronic technologies to deliver educational content, enabling distance learning and personalized instruction.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/E-learning"},
            {"id": "edu_stem", "text": "STEM education integrates Science, Technology, Engineering, and Mathematics to develop critical thinking and problem-solving skills.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Science,_technology,_engineering,_and_mathematics"},
            {"id": "edu_gamification", "text": "Gamification applies game-design elements like points, badges, and leaderboards to educational contexts to boost engagement.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Gamification_of_learning"},
            {"id": "edu_special", "text": "Special education provides tailored instruction for students with disabilities, including individualized education programs (IEPs).", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Special_education"},
            {"id": "edu_literacy", "text": "Literacy is the ability to read, write, and use language proficiently, forming the foundation of formal education worldwide.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Literacy"},
            {"id": "edu_curriculum", "text": "A curriculum is a structured set of planned learning experiences and intended outcomes that guide educational instruction.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Curriculum"},
            {"id": "edu_assessment", "text": "Educational assessment measures student learning through formative feedback, summative exams, and standardized testing.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Educational_assessment"},
            {"id": "edu_constructivism", "text": "Constructivism in education posits that learners actively construct knowledge through experience rather than passively receiving it.", "type": "education", "wiki_url": "https://en.wikipedia.org/wiki/Constructivism_(philosophy_of_education)"},
        ]

        # ── HEALTHCARE DOMAIN ──
        health_nodes = [
            {"id": "health_epi", "text": "Epidemiology studies the distribution and determinants of diseases in populations to control health problems.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Epidemiology"},
            {"id": "health_telemedicine", "text": "Telemedicine delivers healthcare remotely through telecommunications technology, enabling virtual consultations and remote monitoring.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Telemedicine"},
            {"id": "health_ehr", "text": "Electronic Health Records (EHR) digitize patient medical histories, improving care coordination and reducing medical errors.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Electronic_health_record"},
            {"id": "health_clinical", "text": "Clinical trials are research studies that test new medical treatments, drugs, or devices in human volunteers to evaluate safety and effectiveness.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Clinical_trial"},
            {"id": "health_who", "text": "The World Health Organization (WHO) coordinates international public health efforts, disease surveillance, and health policy.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/World_Health_Organization"},
            {"id": "health_vaccine", "text": "Vaccines stimulate the immune system to develop protection against specific infectious diseases like measles, polio, and COVID-19.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Vaccine"},
            {"id": "health_mental", "text": "Mental health encompasses emotional, psychological, and social well-being, affecting how people think, feel, and behave.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Mental_health"},
            {"id": "health_genomics", "text": "Genomic medicine uses an individual's genetic information to guide clinical decisions, enabling personalized treatment.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Genomic_medicine"},
            {"id": "health_pharma", "text": "Pharmacology studies drug action, interaction and side effects, forming the scientific basis for therapeutic medicine.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Pharmacology"},
            {"id": "health_nutrition", "text": "Nutrition science studies how food components affect growth, metabolism, and disease prevention in the human body.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Nutrition"},
            {"id": "health_surgery", "text": "Surgery is a medical practice involving manual or instrumental techniques to treat diseases, injuries, or deformities.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Surgery"},
            {"id": "health_public", "text": "Public health focuses on protecting and improving community health through disease prevention, education, and policy.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Public_health"},
            {"id": "health_ai_diag", "text": "AI-powered medical diagnosis uses machine learning algorithms to detect diseases from medical images, lab results, and symptoms.", "type": "healthcare", "wiki_url": "https://en.wikipedia.org/wiki/Artificial_intelligence_in_healthcare"},
        ]

        # ── COMPUTER SCIENCE DOMAIN ──
        cs_nodes = [
            {"id": "cs_algo", "text": "Algorithms are step-by-step procedures for calculations and data processing, fundamental to all computer programs.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Algorithm"},
            {"id": "cs_ml", "text": "Machine learning enables computers to learn patterns from data without being explicitly programmed, powering recommendation systems and autonomous vehicles.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Machine_learning"},
            {"id": "cs_dl", "text": "Deep learning uses multi-layered neural networks to learn hierarchical representations of data for tasks like image recognition and NLP.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Deep_learning"},
            {"id": "cs_nlp", "text": "Natural Language Processing (NLP) enables computers to understand, interpret, and generate human language.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Natural_language_processing"},
            {"id": "cs_crypto", "text": "Cryptography secures information through encryption algorithms, protecting data confidentiality and integrity.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Cryptography"},
            {"id": "cs_db", "text": "Database management systems organize, store, and retrieve structured data efficiently using SQL and NoSQL technologies.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Database"},
            {"id": "cs_network", "text": "Computer networking connects devices to share resources through protocols like TCP/IP, enabling the Internet and cloud computing.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Computer_network"},
            {"id": "cs_graph", "text": "Graph theory studies mathematical structures of nodes and edges, applied in social networks, routing, and knowledge representation.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Graph_theory"},
            {"id": "cs_hash", "text": "Hash tables provide O(1) average-time key-value lookups using hash functions, essential for caches, databases, and cryptography.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Hash_table"},
            {"id": "cs_cloud", "text": "Cloud computing delivers on-demand computing resources over the internet, including servers, storage, and AI services.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Cloud_computing"},
            {"id": "cs_cyber", "text": "Cybersecurity protects systems, networks, and programs from digital attacks, unauthorized access, and data breaches.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Computer_security"},
            {"id": "cs_os", "text": "Operating systems manage computer hardware and software resources, providing services like process scheduling and memory management.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Operating_system"},
            {"id": "cs_blockchain", "text": "Blockchain is a distributed ledger technology that records transactions in a secure, transparent, and immutable manner.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Blockchain"},
            {"id": "cs_quantum", "text": "Quantum computing uses quantum-mechanical phenomena like superposition and entanglement to perform computations exponentially faster.", "type": "computer_science", "wiki_url": "https://en.wikipedia.org/wiki/Quantum_computing"},
        ]

        all_nodes = edu_nodes + health_nodes + cs_nodes

        # ── EDGES: Within-domain and Cross-domain ──
        edges = [
            # Education internal
            ("edu_pedagogy", "edu_bloom", "uses_framework"),
            ("edu_pedagogy", "edu_curriculum", "designs"),
            ("edu_pedagogy", "edu_assessment", "uses"),
            ("edu_bloom", "edu_assessment", "guides"),
            ("edu_elearning", "edu_mooc", "enables"),
            ("edu_elearning", "edu_gamification", "incorporates"),
            ("edu_montessori", "edu_constructivism", "aligns_with"),
            ("edu_stem", "edu_curriculum", "shapes"),
            ("edu_special", "edu_assessment", "adapts"),
            ("edu_literacy", "edu_pedagogy", "foundation_of"),
            # Healthcare internal
            ("health_epi", "health_public", "informs"),
            ("health_epi", "health_vaccine", "studies"),
            ("health_clinical", "health_pharma", "tests"),
            ("health_clinical", "health_vaccine", "validates"),
            ("health_ehr", "health_telemedicine", "supports"),
            ("health_genomics", "health_pharma", "personalizes"),
            ("health_who", "health_public", "coordinates"),
            ("health_who", "health_vaccine", "distributes"),
            ("health_mental", "health_public", "part_of"),
            ("health_nutrition", "health_public", "contributes_to"),
            ("health_surgery", "health_ehr", "documented_in"),
            ("health_ai_diag", "health_genomics", "analyzes"),
            # Computer Science internal
            ("cs_ml", "cs_dl", "includes"),
            ("cs_dl", "cs_nlp", "powers"),
            ("cs_algo", "cs_hash", "uses"),
            ("cs_algo", "cs_graph", "applies"),
            ("cs_crypto", "cs_cyber", "enables"),
            ("cs_crypto", "cs_blockchain", "secures"),
            ("cs_db", "cs_cloud", "deployed_on"),
            ("cs_network", "cs_cloud", "enables"),
            ("cs_network", "cs_cyber", "protected_by"),
            ("cs_os", "cs_network", "manages"),
            ("cs_quantum", "cs_crypto", "threatens"),
            # ── CROSS-DOMAIN edges ──
            ("cs_ml", "health_ai_diag", "powers"),
            ("cs_ml", "edu_elearning", "personalizes"),
            ("cs_dl", "health_genomics", "analyzes"),
            ("cs_nlp", "edu_assessment", "automates"),
            ("cs_db", "health_ehr", "stores"),
            ("cs_network", "health_telemedicine", "enables"),
            ("cs_cloud", "edu_mooc", "hosts"),
            ("cs_cyber", "health_ehr", "protects"),
            ("cs_blockchain", "health_clinical", "tracks"),
            ("health_epi", "edu_stem", "studied_in"),
            ("health_public", "edu_literacy", "requires"),
            ("edu_gamification", "health_mental", "improves"),
        ]

        for n in all_nodes:
            self.graph.add_node(n["id"], **n)
        for u, v, rel in edges:
            self.graph.add_edge(u, v, label=rel)
        self.save_graph()

    def save_graph(self):
        data = {
            "nodes": [{"id": n, **self.graph.nodes[n]} for n in self.graph.nodes],
            "links": [{"source": u, "target": v, **self.graph.edges[u, v]} for u, v in self.graph.edges]
        }
        os.makedirs(os.path.dirname(config.GRAPH_FILE), exist_ok=True)
        with open(config.GRAPH_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    def add_node(self, cid: str, text: str, metadata: Dict[str, Any] = {}):
        self.graph.add_node(cid, cid=cid, text=text, **metadata)
        self.save_graph()
        self._sync_search_engine()

    def add_edge(self, source: str, target: str, relation: str):
        if source in self.graph and target in self.graph:
            self.graph.add_edge(source, target, label=relation)
            self.save_graph()

    def get_graph_data(self):
        return {
            "nodes": [{"id": n, **self.graph.nodes[n]} for n in self.graph.nodes],
            "links": [{"source": u, "target": v, **self.graph.edges[u, v]} for u, v in self.graph.edges]
        }

    def _sync_search_engine(self):
        nodes_list = []
        for n in self.graph.nodes:
            data = self.graph.nodes[n]
            nodes_list.append({
                "cid": n,
                "text": data.get("text", ""),
                "wiki_url": data.get("wiki_url", None),
                "type": data.get("type", "concept")
            })
        search_engine.load_nodes(nodes_list)

graph_manager = GraphManager()


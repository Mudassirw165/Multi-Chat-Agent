📄 README.md
# 🧠 Simple Multi-Agent Chat System

This project is a **minimal Python implementation** of a multi-agent system that answers user questions using a **Coordinator** and three specialized agents. It demonstrates **task planning, research, analysis, memory recall, and traceability** using only basic Python concepts.

---

## 🚀 Features
- **Coordinator Agent (Manager)** – Decides whether to run Research, Analysis, or Memory recall.
- **Research Agent** – Retrieves relevant items from a small built-in knowledge base (mock web search).
- **Analysis Agent** – Compares results, explains trade-offs, and calculates simple statistics.
- **Memory Agent** – Stores past answers with topics and allows retrieval in later queries.
- **Traceable Output** – Every step is logged (plan → research → analysis → memory store).

---

## 📂 Project Structure


simpler/
│── simple_multi_agent.py # Main program with Coordinator + Agents
│── README.md # Project documentation
│── outputs/ # Example results (optional)


---

## 📝 Example Scenarios
The system can handle:
1. **Simple Query** – *“What are the main types of neural networks?”*
2. **Complex Query** – *“Research transformer architectures, analyze efficiency, and summarize trade-offs.”*
3. **Memory Recall** – *“What did we discuss about neural networks earlier?”*
4. **Multi-step** – *“Find recent papers on reinforcement learning, analyze methodologies, and identify common challenges.”*
5. **Collaborative** – *“Compare two ML approaches and recommend which is better.”*

Example output:



SCENARIO: complex
PLAN: Research -> Analysis
QUERY: Research transformer architectures, analyze their computational efficiency, and summarize key trade-offs.

-- RESEARCH --

Attention Is All You Need [transformers] score=0.125 src=MockKB

-- SUMMARY --
Found 2 items across topics: neural networks, transformers.
Representative titles: Neural Network Types, Attention Is All You Need.
Comparison (by relevance):

Neural Network Types [neural networks] score=0.125

Attention Is All You Need [transformers] score=0.125
Trade-offs:

Transformers: strong at long contexts; trade-off is higher compute/memory.
Scores: avg=0.125, max=0.125, min=0.125.


---

## ⚡ Requirements
- Python 3.8+  
- **No external libraries required** (only the Python standard library).

---

## ▶️ How to Run
Clone the repo and run the script:

```bash
# Clone repository
git clone https://github.com/YOUR-USERNAME/multi-agent-chat.git
cd multi-agent-chat/simpler

# Run the demo
python simple_multi_agent.py

📊 Output

The system prints structured answers and a trace log for each scenario:

Plan chosen (Research / Research→Analysis / Memory)

Research results (title, topic, score, source)

Analysis summary (comparisons, trade-offs, scores)

Memory store details (topics + summary length)

📌 Notes

This is a lightweight educational prototype.

The knowledge base is small and hardcoded for demonstration.

Extending it with new .txt files or JSON entries will make the answers richer.
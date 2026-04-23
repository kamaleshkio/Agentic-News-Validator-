# 🕵️ Agentic News Validator (Multimodal Edition)

A production-ready **Multimodal Agentic AI System** for **Fake News Detection and Verification**. Built with FastAPI, modern Agentic LLM workflows (via OpenRouter), and a premium glassmorphic UI.

---

## 🎯 Project Goal

Build a robust AI assistant that can verify news claims by:
1. **Multimodal Analysis**: Processing both text and images simultaneously.
2. **Visual Intelligence**: Using OCR and Reverse Image Search (Google Lens) to understand image context without LLM visual interpretation.
3. **Cross-verification**: Cross-verifying against multiple high-authority search and fact-check tools.
4. **Structured Reasoning**: Providing a verdict (Real / Fake / Uncertain) with data-driven explanations and evidence synthesis.

---

## 🏗️ System Architecture

```mermaid
graph TD
    User[User Input: Text + Image] --> IP[Image Pipeline: OCR + Google Lens]
    User --> CE[Claim Extractor]
    IP --> Context[Image Context Metadata]
    CE & Context --> Agent[Orchestrator Agent]
    Agent --> PT[Synthesized Context]
    Agent --> BT[Web Search Analysis]
    Agent --> FT[Verified News Sources]
    PT & BT & FT --> EA[Evidence Aggregator]
    EA --> RE[Reasoning Engine]
    RE --> DE[Decision Engine & Overrides]
    DE --> Results[Final Output: Verdict + Detailed Reasoning]
```

---

## 📦 Project Structure

- **`app/`**: Core logic package.
  - `agent.py`: System orchestrator (Multimodal).
  - `claim_extractor.py`: LLM-based claim parsing.
  - `mcp_tools.py`: Search and verification tool wrappers.
  - `reasoning_engine.py`: Structured Multi-modal LLM analysis.
  - `decision_engine.py`: Hard rules and fact-check overrides.
- **`image_pipeline/`**: Visual intelligence logic.
  - `ocr.py`: EasyOCR-based text extraction.
  - `reverse_search.py`: Selenium-based Google Lens automation.
  - `preprocess.py`: OpenCV image enhancement.
- **`frontend/`**: Premium web interface.
  - `index.html`: Dashboard structure with image upload support.
  - `styles.css`: Glassmorphic styling.
  - `script.js`: Backend API interaction (Multipart/Form-data).
- **`logs/`**: Persistent application logs.
- **`main.py`**: FastAPI entry point with lazy-loading for AI modules.

---

## 🚀 Setup Instructions

### 1. Prerequisites
- Python 3.9+
- OpenRouter API Key
- A modern browser (Edge/Chrome) for Selenium automation.

### 2. Installation
```bash
# Clone the repository
cd Agentic-News-Validator

# Install dependencies (includes EasyOCR, Selenium, etc.)
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root:
```env
OPENROUTER_API_KEY=your_key_here
```

### 4. Running the Project
```bash
python main.py
```
Visit `http://localhost:8000` to access the dashboard.

---

## ⚖️ Decision Rules
- **Fact-Check Rule**: If trusted sources mark a claim as False, the final verdict is automatically **Fake**.
- **Visual Misuse Rule**: If an image's reverse search context (date/source) contradicts the news claim, it is flagged as **Fake/Misleading**.
- **Consensus Rule**: Strong agreement across multiple trusted search results yields **Real**.
- **Uncertainty Rule**: Weak or conflicting evidence yields **Uncertain**.

---

## 🛡️ Advanced Features
- **Multimodal Verification**: Simultaneous text and image analysis.
- **Google Lens Automation**: Real-world visual context extraction.
- **Lazy Initializtion**: Fast server startup with background model loading.
- **Persistent Logging**: All activity recorded in `logs/app.log`.
- **Source Privacy**: Verdicts are genericized to avoid revealing underlying scraper tools.

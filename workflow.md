# 🔄 Project Workflow: Agentic Multimodal News Validator

This document outlines the end-to-end technical workflow of the Agentic News Verification system, from user input to the final verdict.

---

## 🏗️ 1. Input Initiation
The process starts in the **Frontend (HTML/JS Dashboard)**.
- **Input Channels**: The user can provide a text claim, upload an image, or provide both.
- **Submission**: The data is sent as a `multipart/form-data` POST request to the `/verify-news` FastAPI endpoint.

---

## 🖼️ 2. Image Intelligence Pipeline
If an image is uploaded, the system triggers the visual intelligence pipeline:
1. **Preprocessing (OpenCV)**: The image is converted to grayscale, denoised, and thresholded to maximize OCR legibility.
2. **Metadata Extraction (EasyOCR)**: The system extracts embedded text, headlines, and captions found within the image.
3. **Visual Analysis (Google Lens)**: A headless Selenium instance automates a reverse search on Google Lens to gather:
   - Metadata titles of matching visual results.
   - Original source links and historical context.
   - Status of the image usage across the web.

---

## 🔎 3. Claim Processing
- **Text Fusion**: The system combines user-provided text with the text extracted via OCR.
- **Claim Extraction**: An LLM-powered orchestrator parses this raw data to identify the **primary verifiable claim**, stripping away noise and filler text.

---

## 🛠️ 4. Evidence Gathering (MCP Tools)
The Agent orchestrates several tools to gather high-authority evidence:
- **Synthesized Context**: Gathers a grounding summary of the topic and identify current scientific or logical consensus.
- **Web Search Analysis**: Scans global news coverage to see if credible outlets are reporting on the claim.
- **Verified Records Verification**: Directly queries high-authority databases (Reuters, BBC, PolitiFact, etc.) to check for existing debunking reports.

---

## 🧠 5. Multimodal Reasoning Engine
This is the core of the system. An LLM (Gemini 2.0 Flash) receives all gathered data:
- **Strict Logic**: The LLM is prohibited from "looking" at the image pixels; it only sees the **textual representation** (OCR text + Lens metadata).
- **Contradiction Detection**: It specifically looks for:
  - **Date Mismatches**: An old image being used for a "breaking" news story.
  - **Context Misuse**: An image from one event being used to describe a totally different one.
  - **Source Disagreement**: The claim says "X" while the visual sources say "Y".

---

## ⚖️ 6. Decision & Override Logic
The **Decision Engine** applies a final layer of rule-based logic:
- **High-Authority Match**: If any verified record explicitly marks the claim as "False," the engine applies a **System Override** to ensure a "Fake" verdict, regardless of other inconclusive search results.
- **Confidence Scoring**: Calculates a confidence score (0-100) based on source consensus and the strength of the reasoning.

---

## 📊 7. Final Output & Logging
- **Dashboard Update**: The frontend receives a structured JSON response and dynamically updates the glassmorphic UI with the verdict (Real/Fake/Uncertain), evidence summary, and data insights.
- **Persistent Logging**: The entire interaction, including the raw tool outputs and internal reasoning steps, is recorded in `logs/app.log` for future audit.

---

## 📍 System Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as FastAPI Backend
    participant IP as Image Pipeline
    participant T as Verification Tools
    participant L as LLM Reasoning

    U->>F: Upload Text + Image
    F->>B: POST /verify-news
    B->>IP: Preprocess + OCR + Lens
    IP-->>B: Visual Context Meta
    B->>T: BRAVE + PERPLEXITY + FACT-CHECK
    T-->>B: Tool Evidence
    B->>L: Combined Multimodal Evidence
    L-->>B: Verdict + Explanation
    B->>B: Apply Decision Overrides
    B->>F: JSON Result
    F->>U: Display Result Dashboard
```

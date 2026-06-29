# BankGuard AI: Enterprise Banking Compliance & Risk Analytics Platform

BankGuard AI is an enterprise-grade multi-agent compliance auditing, risk analytics, and transaction monitoring platform designed for modern banking institutions. It coordinates specialized AI agents powered by the Gemini 2.5 Flash model to audit document checklists (KYC), detect fraudulent volumetric transaction patterns, parse complex regulatory updates, and draft formal compliance summaries.

Designed as an executive-level solution, BankGuard AI features a premium **Muted Purple / Lavender Enterprise Theme** with interactive volumetric data monitoring, dynamic search and filtering, and smart fallback operations.

---

## 🏗️ Architecture & Agent Command Center

BankGuard AI utilizes a multi-agent orchestration architecture where specialized agents process separate compliance workflows. If API keys are missing or limits are exceeded, the agents seamlessly pivot to an internal **Mock Fallback Engine** to ensure uninterrupted operations and presentation integrity.

```mermaid
graph TD
    User([Compliance Officer]) <--> UI[Streamlit Frontend Dashboard]
    UI <--> Supervisor{Supervisor Agent}
    
    subgraph Agent Network
        Supervisor <--> Auditor[Document Auditor Agent]
        Supervisor <--> AMLAgent[AML & Fraud Patrol Agent]
        Supervisor <--> BulletinAgent[Regulatory Update Agent]
        Supervisor <--> ReportAgent[Report Generator Agent]
    end

    subgraph Data & Compliance Resources
        Auditor --> Rules[(Compliance Rule DB)]
        AMLAgent --> TxnLogs[(PaySim Transaction Ledger)]
        BulletinAgent --> Web[SEC / FinCEN / RBI Directives]
    end
    
    style UI fill:#151030,stroke:#A78BFA,stroke-width:2px,color:#F8FAFC
    style Supervisor fill:#0B0813,stroke:#7C3AED,stroke-width:2px,color:#F8FAFC
    style Auditor fill:#1A1230,stroke:#A78BFA,stroke-width:1px,color:#F8FAFC
    style AMLAgent fill:#1A1230,stroke:#A78BFA,stroke-width:1px,color:#F8FAFC
    style BulletinAgent fill:#1A1230,stroke:#A78BFA,stroke-width:1px,color:#F8FAFC
    style ReportAgent fill:#1A1230,stroke:#A78BFA,stroke-width:1px,color:#F8FAFC
```

### Specialized AI Agents
1. **🔍 Document Compliance Auditor**: Reviews customer KYC documents (Aadhaar, PAN, signatures, PEP checks) to verify mandatory regulatory disclosures.
2. **🛡️ Fraud & AML Patrol Agent**: Audits transaction flows for high-risk outbound patterns (structuring, offshore transfers) and automatically designs Suspicious Activity Reports (SAR).
3. **📚 Regulatory Update Monitor**: Evaluates new legal bulletins and circulars (RBI directives, FinCEN advisories) against the bank's active compliance frameworks.
4. **✍️ Report Generation Agent**: Aggregates monitoring and document audit data to compile comprehensive compliance reports.

---

## 📊 PaySim Dataset Integration

BankGuard AI is backed by the industry-standard **PaySim Fraud Dataset** (representing 6.36 million real-world simulated transactions, 493.5 MB). 
- **Volumetrics**: Processes over $1.1T in total transaction volume.
- **Fraud Incidence**: Captures 8,213 simulated fraud cases (0.129% prevalence).
- **Data Caching**: Uses `@st.cache_data` in Pandas to achieve near-instantaneous query responsiveness.
- **Interactive Query Engine**: Enables search by origin/destination addresses, multiselect filtering by transaction type (TRANSFER, CASH_OUT, PAYMENT, DEBIT, CASH_IN), amount sliders, sorting, and CSV data export.

---

## 🛠️ Key Capabilities & Features

*   **Executive Dashboard**: Real-time KPI summaries for total volume, average transaction size, fraud rates, system health indicators, and interactive bar/line graphs showing fraud trends over hourly steps.
*   **Volumetric Fraud Charts**: Real-time volumetric distribution by transaction type and logged fraud outflows.
*   **Quick Demo Scenarios**: Clickable buttons load predefined KYC (Valid, Missing PAN, Missing Signature, PEP High Risk) and transaction profiles for zero-configuration demonstrations.
*   **Standardized Agent Layout**: All agent verdicts consistently render Risk Badges, Compliance Badges, Top Findings lists, Action Recommendations lists, and Final Decisions, keeping detailed model responses collapsed.
*   **Printable Audit Reports**: Compile transaction and document audits into an executive report. Provides direct downloads of a printable HTML report (Ctrl+P to save as PDF) and raw Markdown.
*   **Robust Exception Shielding**: Prevents raw Python stack trace exposure to users. Errors are written to terminal logs while user-friendly fallback statuses are presented on screen.

* **Gemini 2.5 Flash Integration** – Uses Google's Gemini model for intelligent compliance reasoning with automatic fallback mode when API limits are reached.

---

## 🚀 Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.9+ installed on your system.

### 2. Configure Environment
Create or verify the `.env` file in the project root
```ini
GEMINI_API_KEY=your_google_gemini_api_key_here
```
*(If the key is missing or invalid, the platform automatically switches to Fallback Mock Mode with deterministic responses based on your text content).*

### 3. Activate Virtual Environment
Use the preconfigured virtual environment:
- **Windows (PowerShell)**:
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (Command Prompt)**:
  ```cmd
  venv\Scripts\activate.bat
  ```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the Streamlit Application

```bash
streamlit run app.py
```

After running the command, Streamlit will automatically launch the application in your default web browser.

By default, the application runs at:

http://localhost:8501

**Note:** This address is only accessible on the local machine where the application is running. To use the application, clone the repository, install the dependencies, and run the above command locally.
---

## 🧪 Running Agent Tests

You can run isolated unit tests for all four agents directly from the terminal. 

From the repository root directory, run:
```powershell
cd agents
..\venv\Scripts\python.exe test_document.py
..\venv\Scripts\python.exe test_regulatory.py
..\venv\Scripts\python.exe test_transaction.py
..\venv\Scripts\python.exe test_report.py
```

---

## 📈 Future Scope

1.  **Vector Store (RAG) Integration**: Enable vector search databases (like ChromaDB or FAISS) to parse multi-page PDF compliance booklets.
2.  **Web Scraping Agents**: Add scheduling engines to scrape SEC and RBI bulletin feeds directly in the background.
3.  **Advanced PDF Generation**: Implement direct PDF compile libraries like ReportLab or Weasyprint for pixel-perfect PDF document templates.
4.  **Transaction API Webhooks**: Expose REST endpoints (using FastAPI) to trigger agent-based transaction auditing in real-time banking pipelines.

---

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.

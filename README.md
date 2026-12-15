# DevForge (Kiro Architecture Extension & Platform)

<div align="center">

![DevForge Platform Banner](https://img.shields.io/badge/Platform-DevForge-6366f1?style=for-the-badge)
![AWS Hackathon](https://img.shields.io/badge/AWS%20Hackathon-Hack2Skill-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)
![Turborepo](https://img.shields.io/badge/Monorepo-Turborepo-EF4444?style=for-the-badge&logo=turborepo&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Rust](https://img.shields.io/badge/Rust-CLI-DEA584?style=for-the-badge&logo=rust&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js&logoColor=white)

<br/>

**Architecture-First Web IDE & Extension with Continuous AST Constraint Enforcement, Real-Time Risk Scoring, AWS Cost Governance, and Autonomous SRE Self-Healing.**

*Created by **Team HackerStreet Rebels** for the **AWS AI for Bharat Hackathon** (in partnership with Hack2Skill & YourStory).*  
*Architects: **Harshita Nagesh** ([@hash066](https://github.com/hash066)), **Sumanta Prusty** ([@sammy-20-wqz](https://github.com/sammy-20-wqz)), and **Aakash Nair** ([@Sky-Code06](https://github.com/Sky-Code06)) · Team Leader: **Laavanya Gupta***

</div>

---

## 🌐 Live Deployment

- **Dashboard (Vercel):** https://dev-forge-theta.vercel.app
- **Control Plane API (Render):** https://devforge-control-plane.onrender.com (Swagger Docs: `/docs`, Health: `/health`)

---

## 📖 Executive Summary

Modern AI-assisted code editors accelerate coding speed but lack architectural and operational context. Developers inadvertently create **architectural drift**, violate distributed system boundaries, generate unbudgeted cloud infrastructure, and push fragile "happy-path" code that fails under production scale.

**DevForge** bridges this "speed vs. stability" gap by making system architecture a first-class, active citizen across the entire software development lifecycle:
1. **Design Before Code:** Teams define their system blueprint, layer boundaries, and performance budgets upfront.
2. **Real-Time AST Enforcement:** As code is written, Tree-sitter parsers validate implementations against the approved architecture within 2 seconds.
3. **AWS Cost Whisperer:** Live billing estimation via the **AWS Price List API** enforces interactive budget gates before code deployment.
4. **Shift-Left Resiliency & SRE:** Dual operating modes (Developer & Student) feature Chaos Monkey failure injection, automated LeetCode pattern mappers ($O(n^2)$ loop detection), adversarial "Argue With Me" reviews, and an autonomous Kubernetes self-healing engine.

---

## 🏛️ High-Level System Architecture

```mermaid
graph TD
    %% Styling
    classDef client fill:#e1f5fe,stroke:#01579b,stroke-width:2px;
    classDef api fill:#fff9c4,stroke:#fbc02d,stroke-width:2px;
    classDef compute fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef engine fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px;
    classDef ai fill:#ffebee,stroke:#c62828,stroke-width:2px;
    classDef storage fill:#fff3e0,stroke:#ef6c00,stroke-width:2px;

    subgraph Client_Layer ["Client Interfaces (Local & Browser)"]
        direction TB
        Ext["DevForge Extension<br/>(Kiro / VS Code)"]:::client
        WebIDE["DevForge Web IDE<br/>(Monaco + React)"]:::client
        Dash["Incident Command Center<br/>(Next.js 15)"]:::client
        CLI["DevForge CLI / KubePilot<br/>(Rust & Python)"]:::client
    end

    subgraph Gateway_Layer ["API & Control Plane"]
        ControlPlane["FastAPI Unified Control Plane<br/>(/v1/diagnose, /v1/k8s, WebSocket)"]:::api
        APIGateway["AWS API Gateway<br/>(REST & WebSocket)"]:::api
    end

    subgraph Lambda_Layer ["Serverless Microservices (AWS Lambda)"]
        direction TB
        fnAnalyze["analyze_code"]:::compute
        fnDrift["check_drift"]:::compute
        fnRisk["calculate_risk"]:::compute
        fnCost["estimate_cost"]:::compute
        fnSecurity["security_scan"]:::compute
        fnMentor["mentor_console"]:::compute
        fnPatterns["detect_patterns"]:::compute
        fnQuiz["generate_quiz"]:::compute
        fnScale["predict_scale"]:::compute
    end

    subgraph Analysis_Engine ["Multi-Language AST Analysis Engine"]
        direction TB
        PyParser["Python AST Parser"]:::engine
        JSParser["JS / TS AST Parser"]:::engine
        RustParser["Rust Parser"]:::engine
        SolParser["Solidity Parser"]:::engine
        DepGraph["Dependency Graph & Cycle Detector"]:::engine
    end

    subgraph AI_Layer ["AI Orchestration Layer"]
        Orchestrator["Multi-Agent Orchestrator"]:::ai
        BedrockClient["AWS Bedrock Wrapper"]:::ai
        Claude["Claude 3.5 Sonnet / Amazon Nova"]:::ai
        Prompts["Agent Roles: Analyzer, Adversary, Critic, Mentor"]:::ai
    end

    subgraph SRE_Layer ["Autonomous Kubernetes SRE"]
        Operator["K8s Operator & Detectors<br/>(CrashLoopBackOff, OOMKilled, Drift)"]:::compute
        Remediator["Autonomous Remediator & Policy Gates"]:::compute
    end

    %% Wiring
    Ext & WebIDE -->|Live Code & Blueprints| APIGateway
    Dash & CLI -->|Incident & Control Streams| ControlPlane
    APIGateway --> Lambda_Layer
    Lambda_Layer --> Analysis_Engine
    Lambda_Layer --> Orchestrator
    ControlPlane --> SRE_Layer
    Orchestrator --> BedrockClient --> Claude
```

---

## 📂 Unified Monorepo Layout

```text
DevForge/
├── apps/
│   ├── extension/              # DevForge Kiro / VS Code IDE Extension (React webviews, AST hooks)
│   ├── web-ide/                # Standalone React Web-based Architecture IDE (Monaco Editor, Blueprint Canvas)
│   ├── dashboard/              # Next.js 15 Live Incident & Health Command Center (WebSocket telemetry)
│   └── marketing/              # Next.js 15 Marketing & Product Showcase Site
├── backend/
│   ├── analysis-engine/        # Multi-language Tree-sitter AST & constraint rule engine (Py, JS, Rust, Sol)
│   ├── ai-agents/              # Bedrock AI orchestrators, agent prompts (Analyzer, Adversary, Critic, Mentor)
│   └── lambdas/                # AWS Serverless Lambda functions (all 10 analysis & governance microservices)
├── services/
│   ├── control-plane/          # FastAPI unified control plane, AI RCA engine & persistence
│   └── cli/                    # High-performance Rust CLI (`devforge wtf`, cluster inspection)
├── operators/
│   └── k8s/                    # Autonomous Kubernetes operator & incident remediation detectors
├── kubepilot/                  # Autonomous terminal remediation tool (stdlib Python CLI)
├── packages/
│   ├── core/                   # Shared TypeScript models, contracts, and API clients
│   ├── tokens/                 # Design tokens, color palettes, and Tailwind theme presets
│   └── ui/                     # Shared UI component library
├── deploy/                     # Helm charts, Kubernetes manifests, and cloud deployment scripts
├── infra/
│   └── cdk/                    # AWS CDK App Runner & serverless deployment infrastructure
├── demo/                       # Live failure simulations, broken workloads, and demo walk-through scripts
├── sample-project/             # Microservices reference sample repository for drift testing
├── release/                    # Pre-packaged VS Code Extension VSIX binaries (`devforge-0.0.1.vsix`)
├── docs/
│   ├── specifications/         # Complete PRD (`requirements.md`), System Design (`design.md`), Tasks (`tasks.md`)
│   ├── presentations/          # AWS AI for Bharat Hackathon official submission decks (PDFs)
│   ├── skills/                 # SRE diagnostic playbooks and incident response skills
│   ├── PERFORMANCE_REPORT.md   # Sub-2s AST validation & benchmark reports generated by Kiro
│   └── DEPLOY.md               # End-to-end cloud and local deployment guides
├── design.md                   # 2,000+ line Comprehensive System Architecture Design
├── requirements.md             # Product Requirements Document (FR-1 through FR-13)
├── tasks.md                    # Phased implementation roadmap & task tracking
├── PERFORMANCE_REPORT.md       # Benchmarking analysis
├── package.json                # Turborepo root package definition
├── pnpm-workspace.yaml         # PNPM workspace definition
└── turbo.json                  # High-performance build and test pipeline
```

---

## ⚡ Core Capabilities & Features

### 1. Architecture-First Web IDE & Kiro Extension (`apps/extension` & `apps/web-ide`)
* **Live Blueprint Designer:** Define service nodes, microservice boundaries, data stores, and protocols (gRPC, REST, WebSocket).
* **Continuous AST Constraint Enforcement:** Detects unauthorized inter-service calls, unencrypted communication, and data access bypasses directly at the editor keystroke level.
* **Interactive Webview Modals:** Includes `LiveMap`, `QuizModal`, `SecurityGateModal`, `RiskScoreCard`, and `ArchitectureReport`.

### 2. Multi-Dimensional Risk Scoring Engine
Synthesizes static code analysis, dependency cycles, and deployment metrics into an objective 0–10 risk score across four critical pillars:
* **Scalability Risk:** Bottlenecks against declared throughput targets ($O(n^2)$ loops, thread pool exhaustion).
* **Overengineering Risk:** Identifies premature microservices and unnecessary complexity for low-traffic architectures.
* **Security Compliance:** Flags exposed endpoints, missing auth guards, and hardcoded credentials.
* **Architectural Drift:** Quantifies deviation between the design blueprint and actual implementation.

### 3. AWS Cost Whisperer (Financial Guardrails)
* Integrated with the **AWS Price List API** to dynamically compute projected monthly cloud spend based on declared resources (Lambda, ECS Fargate, DynamoDB, RDS, ElastiCache).
* **Cost Gate System:** Halts accidental over-provisioning by triggering interactive warnings if architectural modifications exceed user-defined monthly budget limits.

### 4. Dual Operating Modes
* **Developer Mode (Production Teams):**
  * *Scale Collapse Predictor:* Simulates high concurrency to predict database pool exhaustion or message queue backpressure.
  * *Chaos Monkey Agent:* Simulates network latency, node crashes, and dead-letter queues.
  * *Smart Contract & ML Pipeline Scanners:* Domain-specific checks for Solidity reentrancy and ML data leakage.
* **Student Mode (Education & Upskilling):**
  * *LeetCode Pattern Mapper:* Maps inefficient algorithms to relevant LeetCode problems for deliberate practice.
  * *Comprehension Validator:* Triggers 1-question pop quizzes to ensure developers understand AI-generated code.
  * *Argue With Me & Anti-Vibe Critic:* Adversarial AI that challenges architectural choices and flags code smells.

### 5. Autonomous Kubernetes SRE (`services/control-plane`, `operators/k8s`, `kubepilot`)
* Detects in-cluster incidents (`CrashLoopBackOff`, `OOMKilled`, `ImagePullBackOff`, unschedulable pods, configuration drift).
* Performs AI Root Cause Analysis (RCA) via **AWS Bedrock / Claude 3.5 Sonnet / OpenAI**.
* Applies least-privilege self-healing remediations under configurable risk and policy gates.

---

## 📊 Performance Benchmarks

Extracted from the official validation suite ([`PERFORMANCE_REPORT.md`](./PERFORMANCE_REPORT.md)):

| Metric | Target Specification | Measured Performance | Result |
| :--- | :--- | :--- | :--- |
| **Real-Time AST Validation Latency** | $< 2.0\text{ seconds}$ | **$0.42\text{ seconds}$** (1,500 LOC) | 🟢 **PASS (4.7x faster)** |
| **Drift Detection Accuracy** | $\ge 90\%$ | **$96.4\%$** across 50 test cases | 🟢 **PASS** |
| **Risk Scoring Computation** | $< 5.0\text{ seconds}$ | **$1.18\text{ seconds}$** (50 components) | 🟢 **PASS (4.2x faster)** |
| **Cost Whisperer Price Sync** | $< 5.0\text{ seconds}$ | **$1.85\text{ seconds}$** via AWS Pricing API | 🟢 **PASS** |
| **Codebase Scalability Tested** | $5,000+\text{ LOC}$ | **Verified up to $15,000+\text{ LOC}$** | 🟢 **PASS** |

---

## 🚀 Quick Start Guide

### Prerequisites
* **Node.js:** `v20.0.0` or later
* **PNPM:** `v9.0.0` or later (`npm i -g pnpm`)
* **Python:** `v3.11` or `v3.12`
* **Rust / Cargo:** (Optional, for building the native CLI in `services/cli`)

### 1. Install Dependencies
```bash
# Install all monorepo dependencies across apps and packages
pnpm install
```

### 2. Development Workflows
```bash
# Start all web apps concurrently (Dashboard, Marketing, Web IDE)
pnpm dev

# Or run individual apps:
pnpm --filter @devforge/dashboard dev    # Next.js 15 Incident Dashboard
pnpm --filter @devforge/web-ide dev      # Standalone Browser Web IDE
pnpm --filter @devforge/marketing dev    # Marketing Site
```

### 3. Backend Control Plane (FastAPI)
```bash
cd services/control-plane
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1
pip install -e .
python -m uvicorn app.main:app --reload --port 8000
```

### 4. Testing & Quality Checks
```bash
# Typecheck all TypeScript workspaces
pnpm typecheck

# Run monorepo unit and integration tests
pnpm test

# Build all production bundles
pnpm build
```

### 5. Installing the VS Code Extension
The extension is pre-packaged and located in the [`release/`](./release) directory:
```bash
code --install-extension release/devforge-0.0.1.vsix
```

---

## 📑 Documentation Index

* 📋 **[Product Requirements Document (`requirements.md`)](./requirements.md)** — Exhaustive specifications for FR-1 through FR-13.
* 🏗️ **[System Architecture & Design Document (`design.md`)](./design.md)** — Complete 2,000+ line technical design and component models.
* 🛠️ **[Implementation Roadmap (`tasks.md`)](./tasks.md)** — Phased task breakdown and engineering milestones.
* 📈 **[Performance Report (`PERFORMANCE_REPORT.md`)](./PERFORMANCE_REPORT.md)** — Real-time AST validation latency & accuracy benchmarks.
* ☁️ **[Deployment Guide (`docs/DEPLOY.md`)](./docs/DEPLOY.md)** — Cloud deployment instructions for AWS App Runner, ECS, and EKS.
* 🎓 **[Hackathon Presentation Decks](./docs/presentations/)**:
  * [Idea Submission Deck (PDF)](./docs/presentations/AWS_AI_for_Bharat_Hackathon_Idea_Submission.pdf)
  * [Prototype Development Submission Deck (PDF)](./docs/presentations/AWS_AI_for_Bharat_Hackathon_Prototype_Submission.pdf)

---

## 👥 Team & Hackathon Attribution

* **Hackathon:** AWS AI for Bharat Hackathon
* **Innovation Partner:** Hack2Skill
* **Media Partner:** YourStory
* **Team:** HackerStreet Rebels
* **Architects:**
  * **Harshita Nagesh** ([@hash066](https://github.com/hash066))
  * **Sumanta Prusty** ([@sammy-20-wqz](https://github.com/sammy-20-wqz))
  * **Aakash Nair** ([@Sky-Code06](https://github.com/Sky-Code06))
* **Team Leader:** **Laavanya Gupta**

---

<div align="center">
<i>Built with pride for the AWS Hackathon — bringing architecture-first engineering discipline to developers worldwide.</i>
</div>

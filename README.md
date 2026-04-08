---
<<<<<<< HEAD
title: Clinical Triage OpenEnv
emoji: 🏥
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
tags:
  - openenv
---

# 🏥 Clinical Triage Sequencer

> **Reinforcement Learning Environment for Real-Time Hospital Triage Decision Making**

[![OpenEnv](https://img.shields.io/badge/OpenEnv-compliant-brightgreen)](https://github.com/openenv)
[![Docker](https://img.shields.io/badge/Docker-ready-blue)](Dockerfile)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## 🚀 Overview

Emergency departments worldwide face a crisis: **limited doctors, ICU beds, and equipment** meet **unpredictable, high-volume patient inflow**. Poor triage decisions directly cause patient deterioration and increased mortality.

This project implements a **production-grade OpenEnv environment** that simulates an emergency department where an AI agent must **prioritise patients optimally under uncertainty and resource scarcity**. The environment features:

- **Dynamic patient arrivals** with stochastic severity and deterioration
- **Resource constraints** (doctors, ICU beds, equipment)
- **Observation noise** simulating real-world diagnostic uncertainty
- **Emergency surges** with cascading resource pressure
- **A multi-factor composite grader** producing scores in `[0, 1]`

---

## 🎯 Motivation

Traditional triage systems (e.g., Manchester Triage Scale) are:
- ⏱️ **Time-consuming** — manual assessment under pressure
- 🔄 **Inconsistent** — varies across practitioners
- ❌ **Error-prone** — cognitive overload in mass casualty events

An RL-based triage agent can:
- **Adapt in real-time** to changing hospital conditions
- **Learn long-term outcomes**, not just immediate symptom matching
- **Handle uncertainty** in patient arrivals and severity
- **Optimise trade-offs** between severity, waiting time, and resource allocation

---

## 🧠 OpenEnv API

The environment implements the standard OpenEnv interface:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/reset` | POST | Start a new episode, return initial observation |
| `/step` | POST | Submit an action, receive next observation + reward |
| `/state` | GET | Return full internal episode state |

---

## 📊 Observation Space

```json
{
  "patient_list": [
    {
      "id": 0,
      "severity_score": 0.72,
      "waiting_time": 3,
      "condition": "sepsis_suspected",
      "age": 67,
      "deterioration_rate": 0.045,
      "needs_ICU": true,
      "uncertainty_level": 0.2,
      "arrival_time": 0
    }
  ],
  "available_doctors": 4,
  "available_ICU_beds": 3,
  "available_equipment": 6,
  "current_time": 5,
  "emergency_flag": false,
  "incoming_patient_rate": 0.8,
  "task": "easy",
  "done": false,
  "reward": 7.5
}
```

---

## 🤖 Action Space

| Action | Parameters | Description |
|--------|-----------|-------------|
| `treat` | `patient_id` | Treat the selected patient (consumes 1 doctor) |
| `assign_resource` | `patient_id`, `resource_type` | Allocate a resource (`icu_bed`, `doctor`, `equipment`) |
| `wait` | — | Defer decision for one time step |

```json
{
  "action_type": "treat",
  "patient_id": 3,
  "resource_type": null
}
```

---

## 🧪 Task Configurations

### 🟢 Easy — Stable Triage
- **Patient inflow:** Low (0.15–0.9 per step)
- **Observation noise:** None
- **Resources:** Full capacity
- **Death threshold:** 0.98 severity
- **Episode length:** 80 steps
- **Goal:** Learn basic severity-first prioritisation

### 🟡 Medium — Noisy Triage with Surges
- **Patient inflow:** Moderate (0.35–1.8 per step)
- **Observation noise:** Gaussian σ=0.08 on severity
- **Emergency surges:** 12% probability per step
- **Death threshold:** 0.94 severity
- **Episode length:** 100 steps
- **Goal:** Handle uncertainty and intermittent pressure

### 🔴 Hard — Crisis Triage
- **Patient inflow:** High (0.6–2.8 per step)
- **Observation noise:** Gaussian σ=0.12 on severity
- **Emergency surges:** 28% probability per step
- **Resources:** 65% doctors, 55% ICU, 70% equipment
- **Mid-episode policy switch** at step 45 (ICU-first required)
- **Death threshold:** 0.90 severity
- **Episode length:** 120 steps
- **Goal:** Adapt dynamically under extreme constraints

---

## 🏆 Reward Design

### Per-Step Rewards (Continuous)

| Event | Reward |
|-------|--------|
| Treat critical patient (sev ≥ 0.72) | +10.0 (minus delay penalty) |
| Treat moderate patient (sev ≥ 0.32) | +5.0 (adjusted by wait) |
| Treat low-severity patient | +1.5 |
| Patient death | −6.0 per death |
| Wait while critical patient exists | −10.0 |
| Invalid/failed treat | −3.0 |
| Incorrect resource assignment | −2.0 |

### Episode Grading (Composite Score ∈ [0, 1])

```
Score = 0.4 × Survival Rate
      + 0.2 × Triage Accuracy
      + 0.2 × (1 / (1 + Avg Wait Time))
      + 0.1 × Resource Utilisation
      + 0.1 × Fairness Score
```

- **Survival Rate:** `1 − deaths / total_patients`
- **Triage Accuracy:** Fraction of treats matching the optimal priority
- **Wait component:** Bounded via `1/(1+wait)` — always in `(0, 1]`
- **Resource Utilisation:** Average busy fraction across episode
- **Fairness:** `1/(1+CV)` where CV is coefficient of variation of wait times

The grader is **deterministic** given the same actions and seed, and produces **different scores** based on agent performance.

---

## 🧠 Baseline Agent

The heuristic baseline uses a multi-factor priority scoring system:

```
Priority = 3.0 × severity
         + 0.8 × waiting_time
         + 4.0 × deterioration
         + future_risk
         + emergency_bonus
         + task_adjustments
```

**Key features:**
- 🚨 Ultra-critical override (sev + det > 0.85 → immediate treatment)
- ⏳ Waiting-time awareness
- 📉 Future deterioration prediction
- ⚡ Emergency handling
- 🎯 Task-specific parameter adjustments

### Baseline Results

| Task | Score (Composite) |
|------|------------------|
| 🟢 Easy | 0.55 – 0.70 |
| 🟡 Medium | 0.45 – 0.60 |
| 🔴 Hard | 0.25 – 0.40 |

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.11+
- Docker (for containerised deployment)

### Local Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd clinical-triage-env

# Install dependencies
pip install -r requirements.txt

# Set PYTHONPATH
# Linux/Mac:
export PYTHONPATH=.
# Windows:
set PYTHONPATH=.
```

---

## ▶️ Running the Server

### Local

```bash
python -m uvicorn server.app:app --host 0.0.0.0 --port 8000
```

### Docker

```bash
# Build
docker build -t clinical-triage-env .

# Run
docker run -p 8000:8000 clinical-triage-env
```

### Test Endpoint

```bash
curl -X POST http://localhost:8000/reset
```

---

## 🎮 Play as the Human Agent (New!)

Because OpenEnv operates like a discrete time-step game, you can run the environment locally and manually play the role of the Triage Controller. This is highly recommended for evaluators to test the environment mechanics firsthand!

1. Start your local server: `python -m uvicorn server.app:app --host 0.0.0.0 --port 8000`
2. In a new terminal, run:
```bash
python interactive.py
```
3. You will be prompted with the patient queue, time ticks, and available resources. Type your actions (e.g., `treat 0`, `wait`, or `assign_resource 1 icu_bed`) and try to survive the shift!

---

## 🤖 Running Automated Inference

### Environment Variables

```bash
# Required for LLM mode (optional — heuristic baseline runs without these)
export API_BASE_URL=https://router.huggingface.co/v1
export MODEL_NAME=Qwen/Qwen2.5-72B-Instruct
export HF_TOKEN=your_hf_token_here
```

### Run All Tasks

```bash
python inference.py --task all --seed 42 --openenv-url http://127.0.0.1:8000
```

### Run Individual Tasks

```bash
python inference.py --task easy --seed 42 --openenv-url http://127.0.0.1:8000
python inference.py --task medium --seed 42 --openenv-url http://127.0.0.1:8000
python inference.py --task hard --seed 42 --openenv-url http://127.0.0.1:8000
```

---

## 🌐 Hugging Face Space Deployment

1. Create a new HF Space with **Docker** SDK
2. Push this repository to the Space
3. Add secrets in Space Settings:
   - `HF_TOKEN` — your Hugging Face token
4. The Space will build and serve the OpenEnv API on port 8000

---

## 📁 Project Structure

```
clinical-triage-env/
├── openenv.yaml           # OpenEnv spec with 3 task definitions
├── Dockerfile             # Production Docker image
├── requirements.txt       # Python dependencies
├── pyproject.toml         # Package metadata
├── models.py              # Pydantic models (Action, Observation, State)
├── client.py              # Typed OpenEnv WebSocket client
├── inference.py           # Baseline agent + LLM inference
├── server/
│   ├── __init__.py
│   ├── app.py             # FastAPI app entry point
│   ├── environment.py     # Core environment (reset/step/state)
│   ├── tasks.py           # Easy/Medium/Hard configurations
│   ├── grading.py         # Composite episode grader
│   ├── rewards.py         # Per-step reward shaping
│   ├── cohort.py          # Stochastic patient generation
│   └── patient_dynamics.py # Deterioration + death mechanics
└── README.md
```

---

## ⚠️ Limitations

- Heuristic baseline only (no trained RL policy)
- Performance varies with random seed
- Hard task remains challenging for rule-based approaches

## 🚀 Future Work

- Train RL agents (PPO, DQN, SAC)
- Add fairness-aware policies
- Integrate real clinical datasets
- Multi-agent coordination for larger EDs

---

## 👨‍💻 Authors

- **Lurdu Raju Pudota**
- **Jagadeesh Puli**
- **Uvrdhveswara Chowdary Tatineni**

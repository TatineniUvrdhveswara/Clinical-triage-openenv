---
title: Clinical Triage OpenEnv
emoji: 🏥
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
tags:
  - openenv
---

🏥 Clinical Triage Sequencer
Reinforcement Learning Environment for Real-Time Hospital Decision Making

🚀 Overview
Emergency departments operate under severe, dynamic constraints:
Limited doctors, ICU beds, and equipment
High and unpredictable patient inflow
Patients with varying severity and urgency

This project introduces a real-world Reinforcement Learning (RL) environment where an agent learns to prioritize patients optimally under uncertainty and resource scarcity.

🎯 Problem Statement
Traditional triage systems are:
Time-consuming
Inconsistent across practitioners
Prone to human error

Poor prioritization can lead to:
Patient deterioration
Increased mortality rates

🤖 Why Reinforcement Learning?
Unlike static rule-based systems, RL:
Adapts to dynamic hospital conditions
Learns from long-term outcomes, not just immediate decisions
Handles uncertainty in patient arrivals
Optimizes trade-offs between severity, waiting time, and resources

👉 This makes RL ideal for real-time, high-stakes decision-making environments.

💡 Solution Approach

We model triage as a sequential decision-making problem:
Observe hospital state
Select action (treat / assign / wait)
Receive reward
Optimize long-term performance

🧩 Environment Flow
The agent continuously interacts with the environment:

State → Action → Reward → Next State

This feedback loop enables learning optimal triage strategies over time.

🧠 OpenEnv API
The environment follows standard OpenEnv interface:
reset() → returns initial observation
step(action) → returns observation, reward, done
state() → returns full internal state

📊 Observation Space
{
  "patient_list": [
    {
      "severity_score": float,
      "waiting_time": int,
      "deterioration_rate": float,
      "age": int,
      "condition": "string"
    }
  ],
  "available_doctors": int,
  "available_ICU_beds": int,
  "available_equipment": int,
  "current_time": int,
  "emergency_flag": bool,
  "incoming_patient_rate": float
}

🤖 Action Space
treat(patient_id) → Treat selected patient
assign_resource(patient_id, resource) → Allocate resources
wait → Delay decision

🏆 Reward Function
✅ Positive Rewards
+10 → Treat critical patient promptly
+5 → Treat moderate patient
Efficiency bonus

❌ Negative Rewards
−10 → Delay critical patient
−6 → Patient death
−3 → Incorrect prioritization
📈 Episode Grading System
Final score is normalized to [0, 1] using:
Score =
    0.4 * Survival Rate
  + 0.2 * Triage Accuracy
  + 0.2 * (1 / (1 + Avg Wait Time))
  + 0.1 * Resource Utilization
  + 0.1 * Fairness Score

✔️ Wait time is transformed using 1/(1+wait) to ensure stability and bounded contribution
✔️ All components are clamped to [0,1] for consistency

🎯 Objective
Maximize:
Total Score =
    Survival Performance
  + Decision Accuracy
  + Efficiency
  + Fairness

🔁 Episode Definition
Each episode simulates a hospital shift:

Patient arrivals
Agent decisions
State transitions
Episode termination

🧪 Task Configurations
Task	Description
🟢 Easy	Stable flow, clear signals
🟡 Medium	Noisy observations
🔴 Hard	Emergency spikes, resource scarcity
🧠 Baseline Agent (Heuristic Policy)

The baseline agent uses a multi-factor priority scoring system:

Priority =
    2 × severity
  + 0.7 × waiting_time
  + 3 × deterioration
  + future_risk
  + emergency_bonus

Key Features
🚨 Ultra-critical override (immediate treatment)
⏳ Waiting-time awareness
📉 Future deterioration prediction
⚡ Emergency handling
🎯 Task-specific adjustments

👉 The agent always selects the highest-priority patient for treatment.

📊 Baseline Results
Task	Score
Easy	0.16 – 0.20
Medium	~0.36
Hard	0.20 – 0.30

📌 Insights
Medium performs better due to structured uncertainty
Hard task exposes limitations of heuristic policies
Indicates need for adaptive RL methods (PPO, DQN)

⚙️ System Architecture
OpenEnv Environment
        ↓
FastAPI Server
        ↓
HTTP/WebSocket Client
        ↓
Inference Agent

🔄 Flow
Client sends request
Server updates environment
Agent receives observation
Agent selects action
Environment transitions state

▶️ Usage
Run Server
set PYTHONPATH=.
python -m uvicorn server.app:app --host 0.0.0.0 --port 7860

Set Required Environment Variables (for submission inference)
set API_BASE_URL=https://router.huggingface.co/v1
set MODEL_NAME=Qwen/Qwen2.5-72B-Instruct
set HF_TOKEN=your_hf_token

Run Agent
python inference.py --task all --seed 42 --openenv-url http://127.0.0.1:7860
python inference.py --task easy --seed 42 --openenv-url http://127.0.0.1:7860
python inference.py --task medium --seed 42 --openenv-url http://127.0.0.1:7860
python inference.py --task hard --seed 42 --openenv-url http://127.0.0.1:7860
Docker
docker build -t triage-env .
docker run -p 7860:7860 triage-env
Test Endpoint
curl -X POST http://localhost:7860/reset

⚠️ Limitations
Heuristic baseline (no learning)
Performance varies due to randomness
Hard task remains challenging

🚀 Future Work
Train RL agents (PPO, DQN)
Improve robustness under uncertainty
Add fairness-aware policies
Integrate real clinical datasets

🧠 Key Insight
Heuristics perform well in structured settings,
but adaptive learning is essential for real-world complexity.

🏆 Why This Project Stands Out
Real-world healthcare application
RL-based intelligent decision system
Multi-objective optimization
Fully OpenEnv compliant
Scalable and extensible design

👨‍💻 Authors
Lurdu Raju Pudota
Jagadeesh Puli
Uvrdhveswara Chowdary Tatineni
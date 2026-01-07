# Asana Workspace Simulation for RL Environments

This repository generates a realistic, enterprise-scale Asana workspace as a SQLite database.
The dataset is designed to serve as seed data for reinforcement-learning-based computer-use agents.

---

## Overview

The simulation models a large B2B SaaS company using Asana for:
- Engineering sprints
- Cross-functional initiatives
- Marketing campaigns
- Operations and process tracking

The generated data intentionally includes realistic variability such as:
- Unassigned and overdue tasks
- Cross-team collaboration
- Inactive projects and backlogs
- Uneven user participation

---

## Setup Instructions

### 1. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate      # Windows

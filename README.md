# 🚨🔍 AI Interrogation Room 🕵️‍♂️⚖️

An interactive AI detective game where **every click generates a brand-new crime scene**, unique suspects, and a hidden culprit. You have a limited number of questions to interrogate the suspects, catch their contradictions, and accuse the right person before they walk free! 🏃‍♂️💨

Built with **Streamlit 🎈** and **Ollama 🦙 (`qwen2.5:1.5b`)**, optimized to run fast even on CPU-only cloud containers. ⚡

---

## 🎮 What is the game about?

Step into the shoes of a lead detective on a fresh case:

- 🏙️ **Random Crime Scene** — A crime happens at a random location (a locked vault, rooftop conservatory, luxury yacht, jazz club, clocktower, etc.)
- 🧑‍🤝‍🧑 **Unique Suspects** — 3 or 4 suspects are generated with unique names, roles, emojis, and nervous quirks
- 🎭 **Hidden Culprit** — Exactly **one of them is the culprit**; the rest are innocent
- 🎙️ **Interrogate Anyone** — Switch between suspects and ask them anything
- 🤥 **Lies & Defensiveness** — The culprit lies and gets nervous when pressed on details; innocent suspects answer truthfully from their perspective
- ❓ **Question Limit** — Toggle between the **fixed 5-question mode** or enable the **custom slider (3–20 questions)**
- ⚖️ **Make Your Accusation** — When you're ready (or out of questions), accuse a suspect:
  - ✅ Accuse correctly → **CASE CLOSED!** You win.
  - ❌ Accuse wrong → **The real culprit walks free!** Game over.

---

## ✨ Features

- ♾️ **Limitless Procedural Cases** — Millions of combinations of locations, stolen items, suspect names, roles, and quirks generated instantly (zero AI wait time for new cases)
- 🎚️ **Adjustable Question Limit** — Toggle between fixed 5 questions or a custom 3–20 question slider in the sidebar
- 💡 **Pulsating Multi-Shade Red Neon UI** — Animated glowing suspect plates that shift through shades of crimson, scarlet, and blood red
- 🧊 **Glassmorphism Chat Bubbles** — Compact, top-aligned interrogation panel so the chat box is never stranded at the bottom
- ⚡ **Fast CPU Inference** — Streaming output, capped token generation (`num_predict: 65`), and recent-history-only context tuned for `qwen2.5:1.5b`

---

## 🚀 Setup & Run

## Option 1: Local deployment (on your Linux VM)

- **Requirements:** 4 GB RAM or more and about 20 GB of free disk.
- **Install Docker:** `sudo apt update && sudo apt install -y docker.io unzip`
- **Unzip the project:** `unzip Chat-bot-main.zip && cd Chat-bot-main`
- **Build:** `sudo docker build -t chatbot .`
- **Run:** `sudo docker run -d --name chatbot --restart unless-stopped -p 8501:8501 chatbot`
- **Access:** allow port 8501 in the VM's security group, then open `http://YOUR_VM_IP:8501`.

## Option 2: AWS with ECR, ECS Fargate and a load balancer

Your `deploy.yml` expects region `ap-southeast-2` (Sydney), so create everything there.

**IAM**
- **User for GitHub:** create `github-deployer` with `AmazonEC2ContainerRegistryPowerUser` and `AmazonECS_FullAccess`, then create an access key.
- **Role for ECS:** create `ecsTaskExecutionRole` (trusted service: Elastic Container Service Task) with `AmazonECSTaskExecutionRolePolicy`.

**ECR and image**
- **Repository:** create a private one named `chatbot`.
- **GitHub secrets:** push the project to a GitHub repo, then add `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` under Settings → Secrets and variables → Actions.
- **First push:** push to `main` or run the workflow manually. It builds and uploads the image, and skips deployment because the service doesn't exist yet.

**Cluster and task definition**
- **Cluster:** create `chatbot-cluster` using Fargate.
- **Task definition:** Linux/x86_64, 2 vCPU, 4 GB memory, with `ecsTaskExecutionRole` as the execution role.
- **Container:** use the image URI ending in `chatbot:latest`, with container port `8501`.

**Security groups and load balancer**
- **ALB security group:** allow HTTP 80 from `0.0.0.0/0`.
- **Task security group:** allow 8501 only from the ALB security group.
- **Target group:** type **IP**, HTTP port 8501, health check path `/_stcore/health`.
- **Load balancer:** an internet-facing Application Load Balancer across two public subnets, with listener port 80 forwarding to the target group.

**Service**
- **Create:** `chatbot-service` in the cluster, using Fargate with 1 desired task.
- **Network:** pick the public subnets and task security group, and enable **public IP** so it can pull the image.
- **Load balancing:** attach your ALB and target group, with a health check grace period of 120 seconds.

**Finish**
- **Open:** `http://YOUR_ALB_DNS_NAME`
- **Updates:** each push to `main` now rebuilds and redeploys automatically.
- **Cost:** Fargate and the ALB charge while they run, so delete the service and load balancer when you're done practising.

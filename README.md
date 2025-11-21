# 🎯 Self-Learning Recommendation Engine (Hybrid AI Recommender System)

A fully functional **hybrid recommendation engine** that learns from user interactions, explains why recommendations were made, and improves itself through real-time feedback.  
Built with **FastAPI**, **Streamlit**, **Sentence Transformers**, and **PyTorch** — runs locally on **macOS / Windows / Linux**.

---

## 🚀 Features

### 🧠 Hybrid Recommendation System
- **Content-Based Filtering** using Transformer embeddings  
- **Behavior-Based Learning** (likes, views, clicks)  
- **Feedback Loop (RL-style)** with user-item bias adjustment  
- **Cold-start problem solved** using text embeddings  

### 🔍 Explainability
Every recommendation includes:
> *“Why this was recommended”*  
based on user interactions, context, similarity, and feedback.

### 💡 Real-Time Learning
Supports:
- Like 👍  
- Dislike 👎  
- View 👁  
- Click 🖱️  

All interactions instantly update the model.

### 📊 Streamlit Dashboard
- Browse items  
- Get recommendations  
- Give feedback  
- See explanations  

### ⚙️ FastAPI Backend
REST APIs:
- `GET /items`
- `POST /event`
- `POST /recommend`
- `POST /feedback`

---

## 🛠️ Tech Stack

| Component | Technology |
|----------|------------|
| Backend API | FastAPI + Uvicorn |
| Frontend Dashboard | Streamlit |
| Embeddings | Sentence Transformers |
| ML | PyTorch, sklearn |
| Data | CSV / in-memory storage |
| Feedback | Lightweight RL-style bias updates |
| Platform | macOS / Windows / Linux |


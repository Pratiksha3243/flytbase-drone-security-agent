# 🚁 Drone Security Analyst Agent

## 📌 Project Overview

The **Drone Security Analyst Agent** is an AI-powered prototype designed to analyze drone surveillance observations and help identify potentially suspicious activities around a monitored property.

The application uses simulated drone frame descriptions and telemetry data to identify objects and security-related events, generate alerts, and provide AI-powered mission summaries and answers to user questions.

It provides an interactive dashboard built with Streamlit.

## ✨ Key Features

- **Drone Observation Analysis:** Processes simulated drone frame descriptions and telemetry information.
- **Object and Event Identification:** Identifies people, vehicles, and potentially suspicious activities from the supplied frame descriptions.
- **Security Alert Detection:** Applies predefined rules to identify security events, including nighttime loitering.
- **Frame Management:** Stores and searches drone observations.
- **Alert Management:** Stores detected security alerts in an SQLite database.
- **AI Mission Summary:** Generates summaries of mission observations using an LLM.
- **AI Question Answering:** Allows users to ask questions about drone observations and security events.
- **Interactive Dashboard:** Displays frames, alerts, and analysis results using Streamlit and Plotly.

## 🛠️ Technologies Used

- Python
- Streamlit
- LangChain
- Groq API
- GPT-OSS-20B
- SQLite
- Pandas
- Plotly
- Prompt Engineering

## 📂 Project Structure

```text
flytbase-drone-security-agent/
│
├── app.py              # Streamlit application and dashboard
├── agent.py            # Drone observation analysis and alert logic
├── database.py         # SQLite database operations
├── sample_data.py      # Simulated drone frames and telemetry
├── llm_service.py      # LLM integration, summaries and Q&A
├── config.py           # Application configuration
├── requirements.txt    # Project dependencies
├── .env                # API keys (not uploaded to GitHub)
├── .gitignore          # Files excluded from Git
└── README.md           # Project documentation
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Pratiksha3243/flytbase-drone-security-agent.git
```

### 2. Navigate to the project folder

```bash
cd flytbase-drone-security-agent
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project directory:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Replace the placeholder with your actual Groq API key.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🗄️ Database

The project uses SQLite to store:

- Drone observation frames
- Detected security alerts

The database functionality supports storing, retrieving, searching, and managing surveillance observations and alerts.

## 🤖 AI Integration

The project integrates an LLM through the Groq API and LangChain to provide:

- Mission summaries
- Context-based question answering
- Natural-language explanations of security observations

## ⚠️ Project Scope and Limitations

This is a prototype developed using simulated drone frame descriptions and telemetry data.

- It does not directly process live drone video.
- Object and event identification is based on the supplied text descriptions and implemented rules, not a trained computer vision model.
- Security alerts are generated using predefined detection logic.
- AI-generated summaries and answers depend on the available observations and configured LLM.

## 🚀 Future Enhancements

- Integrate real-time drone video streams.
- Add computer vision models for object detection.
- Implement real-time drone telemetry integration.
- Improve suspicious activity detection.
- Add advanced alert notifications and monitoring.

## 👩‍💻 Author

**Pratiksha Patil**

GitHub: https://github.com/Pratiksha3243

---

*Developed as a Drone Security Analyst Agent prototype to explore AI-powered surveillance analysis, LLM integration, and agent-based workflows.*

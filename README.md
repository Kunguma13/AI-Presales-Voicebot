# AI Presales Voicebot

## About the Project

The AI Presales Voicebot is a voice-based assistant developed for ABC Technologies Private Limited. The main idea behind this project is to make the initial interaction with potential customers easier by using AI.

Instead of manually handling every initial enquiry, the voicebot can talk to customers, understand their business requirements, ask relevant questions and collect details for a possible follow-up consultation.

The bot supports English, Hindi and Tamil, allowing customers to communicate in their preferred supported language.

## Features

- **Multilingual Support:** Communicates in English, Hindi and Tamil.
- **Automatic Language Detection:** Identifies the language spoken by the customer and responds accordingly.
- **Indian Accent:** Uses a custom female voice with an Indian accent for a more natural conversation.
- **Speech Recognition:** Converts the customer's voice into text using Deepgram.
- **AI-Based Conversations:** Uses Google Gemini to understand customer queries and generate relevant responses.
- **Lead Qualification:** Collects information such as company name, industry, company size, current tools and business requirements.
- **Contact Details:** Collects the customer's name and contact information when appropriate.
- **Follow-up Preferences:** Asks for the customer's preferred date and time for a consultation.
- **Voice Activity Detection:** Detects when the customer starts and stops speaking.

## Technologies Used

| Technology | Usage |
|---|---|
| Python | Main programming language |
| LiveKit Agents | Building and managing the voice agent |
| WebRTC | Real-time audio communication |
| Deepgram | Speech-to-Text |
| Google Gemini | AI response generation |
| ElevenLabs | Text-to-Speech |
| Silero VAD | Voice activity detection |
| python-dotenv | Managing environment variables |

## How the Voicebot Works

The voicebot follows a simple sequence during a conversation:

1. The customer speaks through the microphone.
2. LiveKit handles the real-time audio communication.
3. Silero VAD detects the customer's speech activity.
4. Deepgram converts the spoken words into text.
5. Google Gemini understands the customer's request and generates a response.
6. ElevenLabs converts the generated text into speech.
7. The customer hears the response through the voicebot.

## Project Structure

```text
AI_Presale_Voicebot/
│
├── config/
│   └── presale_prompt.txt
│
├── src/
│   └── main.py
│
├── .env
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Getting Started

### Requirements

Before running the project, make sure you have:

- Python installed.
- LiveKit Server.
- API keys for LiveKit, Deepgram, Google Gemini and ElevenLabs.

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Presale_Voicebot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```cmd
venv\Scripts\activate
```

### 3. Install the Required Packages

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the main project folder and add your API credentials:

```dotenv
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret
DEEPGRAM_API_KEY=your_deepgram_api_key
GOOGLE_API_KEY=your_google_api_key
ELEVEN_API_KEY=your_elevenlabs_api_key
```

Replace the sample values with your actual credentials. Keep this file private and never upload it to GitHub.

### 5. Start the LiveKit Server

Open a separate terminal and run:

```bash
livekit-server.exe --dev
```

### 6. Run the Voicebot

Open another terminal in the project folder and execute:

```bash
python src/main.py console
```

The voicebot will start in console mode and you can begin testing the conversation.

## Current Limitations

- The voicebot does not have direct calendar integration, so consultations cannot be booked or confirmed automatically.
- CRM integration is not currently available.
- Customer details are collected during the conversation, but are not automatically stored in a database.
- The bot does not automatically notify the sales team.
- Company-specific product and service information is limited to verified information provided to the bot.
- The current version runs in console mode and does not include a separate web interface.

## Future Improvements

Some improvements that can be considered in future versions include:

- Connecting the voicebot with a CRM system to manage customer leads.
- Adding calendar integration for consultation scheduling.
- Developing a web interface for easier customer interaction.
- Storing customer details securely in a database.
- Adding reports and analytics to track customer enquiries.

## Conclusion

Working on this project provided an opportunity to understand how different AI technologies can be combined to build a voice-based application. It brings together real-time communication, speech recognition, language models and speech synthesis to create a conversational presales assistant.

The project focuses on reducing manual effort during initial customer interactions and making the lead qualification process easier through multilingual voice conversations.

## 🎥 Project Demo

Watch the AI Presales Voicebot demonstration:

[**Watch / Download Demo Video**](demo/AI_Presales_voicebot_demo.mp4)

The demo showcases:
- AI-powered presales conversation.
- Voice-based customer interaction.
- English, Hindi, and Tamil language support.
- Conversation logging and structured JSON storage.
  
Note: Click the link to open or download the MP4 video. If GitHub displays the raw file page, click View raw to download it.

# 📚 VocabularyMaster - English Vocabulary Learning Platform

An interactive, responsive web application designed to help users from beginner to expert levels expand their English vocabulary through rich context, visual progress tracking, interactive quizzes, and pronunciation assistance.

---

## ✨ Features

- **📖 Rich Vocabulary Cards**: 40 curated words across Beginner, Intermediate, and Advanced difficulty levels. Includes part of speech, IPA pronunciation guide, clear definitions, contextual example sentences, synonyms, and antonyms.
- **🔊 Web Speech API Pronunciation**: Native audio playback of every word's pronunciation directly in your browser without external audio file dependencies.
- **🎯 Daily Challenge & Quizzes**: Features a Word of the Day and dynamically generated interactive quizzes (meaning matching, synonym identification, antonym identification, sentence completion) with real-time feedback.
- **📊 Comprehensive Progress Tracking**:
  - Animated SVG Progress Ring showing completion percentage.
  - Daily Streak tracker with visual 30-day activity calendar.
  - Level-based mastery progression (Beginner -> Elementary -> Intermediate -> Advanced -> Expert).
  - Category completion progress bars and activity logs.
  - Interactive HTML5 Canvas weekly learning activity chart.
- **🔍 Search & Multi-Filter**: Real-time instant search across words, meanings, and example sentences, plus filters by difficulty level and category.
- **🌙 Dark & Light Mode**: Complete design system built with CSS custom properties with smooth theme transition and automatic preference persistence in LocalStorage.
- **📱 Fully Responsive Design**: Mobile-first architecture supporting desktop, tablet, and mobile screens. Accessible with ARIA markup, keyboard navigation support (`Esc` to close modal, `Arrow` keys for quiz options), and high contrast standards.
- **💾 LocalStorage Persistence**: Saves learned words, saved/bookmarked words, daily streak, and user progress automatically across browser sessions.

---

## 🚀 How to Run Locally

No dependencies, server setups, or build tools required! The project uses pure native HTML5, CSS3, and JavaScript.

### Option 1: Direct File Open (Quickest)
1. Open your File Explorer and navigate to:
   `C:\Users\shiva\vocabulary-website\`
2. Double-click **`index.html`** to open it in your default web browser (Chrome, Edge, Firefox, Safari).

### Option 2: Local Web Server (Recommended)
If you prefer running via a standard HTTP web server:

**Using Python:**
```bash
cd C:\Users\shiva\vocabulary-website
python -m http.server 8000
```
Then open `http://localhost:8000` in your browser.

**Using VS Code Live Server Extension:**
1. Open the `vocabulary-website` folder in VS Code.
2. Right-click `index.html` and click **"Open with Live Server"**.

---

## 📂 Project Structure

```
vocabulary-website/
│
├── index.html          # Semantic HTML5 document structure with accessibility markup
├── css/
│   └── styles.css      # Design tokens, CSS Grid/Flexbox layouts, animations, dark/light themes
└── js/
    ├── data.js         # Vocabulary dataset, category metadata, icons, quiz templates
    └── app.js          # Core app state, DOM rendering, audio engine, event handlers, storage
```

---

## 🛠️ Technology Stack

- **HTML5**: Semantic tags, accessible modal native `<dialog>`, ARIA attributes
- **CSS3**: CSS Custom Properties (Variables), CSS Grid, Flexbox, Keyframe Animations, Light/Dark theme design system
- **JavaScript (ES6+)**: Vanilla JS, Web Speech API (`SpeechSynthesis`), HTML5 Canvas API, Web Storage API (`localStorage`)

# Dating Simulator — NLP

Ein dialogbasierter Dating Simulator als Full-Stack-Webanwendung. Spieler versuchen per Freitext-Chat einen KI-gesteuerten Charakter davon zu überzeugen, ein Date zu akzeptieren.

---

## 1. Start-Anleitung

### Erstes Mal (Einrichtung)

```bash
# 1. Ollama installieren und Modell laden (~2 GB)
brew install ollama
brew services start ollama
ollama pull llama3.2

# 2. Backend: Abhängigkeiten installieren + RAG-Index bauen
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python build_index.py    # baut Vektordatenbank aus PDFs + Reaktionsdatenbank — einmalig!

# 3. Frontend: Abhängigkeiten installieren
cd ../frontend
npm install
```

### Ab dem zweiten Mal

```bash
# 1. Ollama starten (falls nicht schon läuft)
brew services start ollama

# 2. Backend starten (neues Terminal)
cd ~/nlp/backend && source venv/bin/activate && uvicorn main:app --reload
# → http://localhost:8000

# 3. Frontend starten (neues Terminal)
cd ~/nlp/frontend && npm run dev
# → http://localhost:5173
```

> **Debug-Shortcuts:** Im Spielscreen `!win` oder `!lose` ins Chatfeld tippen → sofort auf dem jeweiligen Endscreen.

### Optionale Evaluations-Scripts

```bash
# Aktivierte venv vorausgesetzt + Eval-Abhängigkeiten installiert
pip install -r nlp/requirements-eval.txt

# Classifier-Evaluation (DistilBERT vs. Keyword-Baseline)
python nlp/evaluate.py

# RAG-Evaluation mit RAGAS (~5–10 Min, Ollama muss laufen)
python nlp/ragas_eval.py
```

---

## 2. Projektbericht

### 2.1 Einleitung

Der Dating Simulator ist ein dialogbasiertes Spiel, das im Rahmen der NLP-Vorlesung entwickelt wurde. Ziel des Projekts ist es, moderne Natural Language Processing-Techniken in einem interaktiven Anwendungskontext einzusetzen. Der Spieler kommuniziert per Freitext mit einem KI-gesteuerten Charakter und versucht, diesen von einem Date zu überzeugen. Erreicht der Überzeugungsscore 100 Punkte, hat der Spieler gewonnen; fällt er unter 0, ist das Spiel verloren.

Der wissenschaftliche Kern des Projekts liegt in zwei eigenentwickelten NLP-Komponenten: einem Klassifikator für Persuasionsstrategien auf Basis von DistilBERT sowie einer Retrieval-Augmented Generation (RAG)-Pipeline zur kontextsensitiven Charaktersimulation. Freie Konversation ist eine der anspruchsvollsten Domänen in NLP, da Nutzer-Inputs kaum vorhersehbar sind. Die spielerische Einbettung macht die Grenzen der Systeme direkt erfahrbar – fehlerhafte Klassifikation oder inkohärente Charakterantworten sind für den Spieler unmittelbar wahrnehmbar.

---

### 2.2 Systemarchitektur

Das System ist als Full-Stack-Webanwendung konzipiert mit klarer Trennung zwischen Backend-Logik und Frontend-Präsentation. Der Datenfluss bei jeder Spielernachricht ist streng sequenziell:

1. Die Nachricht wird vom DistilBERT-Klassifikator einer von fünf Persuasionsstrategien zugeordnet.
2. Die RAG-Pipeline retrieved die drei relevantesten Textpassagen aus der charakterspezifischen Lore-Datenbank.
3. Aus Basis-Persönlichkeit, RAG-Kontext und der Nachrichtenhistorie wird ein System-Prompt zusammengestellt.
4. Das lokale LLM (Ollama / llama3.2) generiert eine strukturierte JSON-Antwort.
5. Das Backend validiert und normalisiert den Überzeugungsdelta und aktualisiert den Session-State.
6. Das Frontend rendert die Antwort mit dem passenden Stimmungsbild und aktualisiert den Überzeugungsbalken.

Diese Pipeline ist vollständig lokal ausführbar – es werden keine externen API-Dienste benötigt.

```
Spielernachricht
      ↓
DistilBERT Classifier  →  Persuasionsstrategie (5 Klassen)
      ↓
LlamaIndex RAG         →  Top-3 Chunks (Lore-PDF + Reaktionsbeispiele)
      ↓
Prompt Builder         →  System-Prompt = Basis-Persona + RAG-Kontext + Intentions-Instruktion
      ↓
Ollama llama3.2        →  JSON Response (text, mood, conviction_delta)
      ↓
Backend Validation     →  _fix_delta() klemmt delta auf Mood-Bereich
      ↓
Session Store          →  Score update, History append
      ↓
Frontend               →  Charakter-Bild, Conviction Bar, Chat-Verlauf
```

---

### 2.3 Umsetzung

#### Backend (Python / FastAPI)

Das Backend ist in Python 3.11 mit dem FastAPI-Framework implementiert. Es stellt zwei Endpunkte bereit: `GET /characters` liefert die verfügbaren Charakterkonfigurationen; `POST /chat` ist der Kern-Endpunkt, der die gesamte NLP-Pipeline koordiniert.

Der Session-State – bestehend aus Nachrichtenhistorie und aktuellem Überzeugungsscore – wird ausschließlich im Arbeitsspeicher gehalten. Jede Spielsitzung ist durch eine UUID identifiziert, die das Frontend beim Start per `crypto.randomUUID()` erzeugt. Auf eine persistente Datenbank wurde bewusst verzichtet, da für ein Demo-Projekt die erhöhte Infrastrukturkomplexität keinen Mehrwert bietet.

Die Charaktere werden einmalig beim Serverstart aus JSON-Konfigurationsdateien geladen. Jede Konfiguration enthält neben Metadaten (Name, Alter, Schwierigkeit) vor allem den `base_prompt` – eine detaillierte Persönlichkeitsbeschreibung in natürlicher Sprache, die als Grundlage für den System-Prompt dient.

#### Persuasions-Klassifikator (DistilBERT)

Der Klassifikator ist die erste der beiden zentralen NLP-Eigenleistungen. Für das Training wurde ein Datensatz von 200 manuell annotierten deutschen Beispielnachrichten erstellt (40 Beispiele je Label). Die fünf Klassen – `flattery`, `humor`, `logic`, `pressure` und `casual` – bilden die relevanten Überzeugungsstrategien im Kontext eines Flirt-Gesprächs ab.

Als Basismodell wurde `distilbert-base-multilingual-cased` von HuggingFace gewählt – eine destillierte, kompaktere Version von BERT, die mit 104 Sprachen vortrainiert ist. Für den Feinabstimmungsprozess (Fine-Tuning) wurden ausschließlich der Klassifikationskopf (`classifier`) und ein vorgelagerter Projektionslayer (`pre_classifier`) trainiert; sämtliche anderen Gewichte blieben eingefroren. Dies reduziert den Trainingsaufwand erheblich – das Training dauerte weniger als fünf Minuten auf Apple Silicon (MPS) – und minimiert das Overfitting-Risiko bei kleinem Datensatz.

Das trainierte Modell erreicht eine Macro-F1-Genauigkeit von 0,753 auf dem Validierungssplit. Die Klassifikation läuft bei jedem `/chat`-Request in Echtzeit. Das Ergebnis fließt in den System-Prompt ein, sodass der Charakter seine Reaktion an die erkannte Strategie anpassen kann.

> **Hinweis zum Modell-Gewichten:** Die fertig trainierten Gewichte (`backend/models/persuasion_classifier.pt`, ~516 MB) sind aufgrund ihrer Größe nicht im Repository enthalten. Das Modell kann mit dem beigelegten Trainingsscript in unter 5 Minuten lokal reproduziert werden:
> ```bash
> cd backend && source venv/bin/activate
> python ../nlp/finetune.py   # speichert das Modell nach backend/models/persuasion_classifier.pt
> ```

#### RAG-Pipeline (LlamaIndex)

Die zweite NLP-Komponente ist eine Retrieval-Augmented Generation-Pipeline, die auf LlamaIndex aufbaut. Für jeden der drei Charaktere existiert ein PDF-Dokument mit ausführlichem Charakter-Lore (Biografie, Vorlieben, Abneigungen, Gesprächsthemen). Diese PDFs werden beim initialen Setup von `build_index.py` eingelesen und als `VectorStoreIndex` auf dem lokalen Dateisystem persistiert.

Als Embedding-Modell wird `BAAI/bge-small-en-v1.5` eingesetzt – ein kompaktes, lokal ausführbares Modell (~130 MB), das eine gute Balance zwischen Qualität und Geschwindigkeit bietet. Bei jedem Chat-Request werden die drei am stärksten relevanten Chunks per Cosine-Similarity-Suche retrieved und als zusätzlicher Kontext in den System-Prompt eingebettet.

Ergänzend wurde eine `responses.json`-Datenbank mit 36 Situations-Reaktions-Paaren (12 je Charakter) angelegt und ebenfalls in den RAG-Index integriert. Diese Few-Shot-Beispiele dienen als Anker für den Schreibstil und die Reaktionsmuster des jeweiligen Charakters, ohne die Antworten direkt zu templaten – das LLM generiert ähnliche, aber stets variante Antworten.

Eine zusätzliche Technik zur Qualitätssteigerung ist das Instruction Prompting für Intentionserkennung: Der `base_prompt` enthält explizite Anweisungen, die Absicht hinter einer Spielernachricht zu analysieren und auf die erkannte Intention zu reagieren – nicht nur auf den Wortlaut. Dies lehnt sich an etablierte Konzepte der impliziten Intentionserkennung via Instruction Prompting an.

#### LLM-Integration (Ollama / llama3.2)

Das lokale LLM llama3.2 wird über die Ollama-Python-Library angesprochen. Der API-Call verwendet `format="json"`, um strukturierte Ausgaben zu erzwingen. Das Modell soll ein JSON-Objekt mit drei Feldern zurückgeben: `text` (die Dialogantwort), `mood` (eine von fünf Stimmungen) und `conviction_delta` (eine Zahl, die den Scoreanstieg oder -abfall repräsentiert).

Um Inkonsistenzen abzufangen, implementiert `_fix_delta()` in `llm.py` eine Backend-seitige Normalisierung: Für jede Stimmung ist ein fester Delta-Bereich definiert (z.B. `genervt` → −20 bis −15). Liefert das LLM einen Wert außerhalb dieses Bereichs, wird er auf den nächsten zulässigen Wert geklemmt. Dieses Design-Prinzip – numerische Constraints niemals nur per Prompt zu enforzen, sondern immer backend-seitig zu validieren – hat sich als robust erwiesen. Für robuste Fehlerbehandlung sind zwei Retry-Versuche implementiert; bei anhaltend invalidem JSON greift ein vordefinierter Fallback-Response.

#### Frontend (React / Vite)

Das Frontend ist als Single-Page-Application in React 18 mit Vite 5 als Build-Tool umgesetzt. Das Routing zwischen den drei Screens (Charakterauswahl → Spielscreen → Endscreen) ist state-basiert in `App.jsx` implementiert.

Die Charakterauswahlkarte verwendet eine CSS-3D-Flip-Animation: Die Vorderseite zeigt das Charakterprofil, beim Hover dreht sich die Karte und zeigt spielerspezifische Tipps. Im Spielscreen wird das Charakterbild dynamisch ausgetauscht, sobald das Backend eine neue Stimmung zurückmeldet. Der Überzeugungsbalken (`ConvictionBar.jsx`) visualisiert den aktuellen Score mit einem Farbgradient von Rot (kritisch) über Orange (neutral) zu Grün (positiv). Ein Typing Indicator (3 pulsierende Punkte) signalisiert die Wartezeit während der Backend-Verarbeitung.

Der Endscreen unterscheidet sich optisch stark je nach Ausgang: Bei Gewinn erscheint ein Konfetti-Burst (via `canvas-confetti`) und ein grüner Glow-Border; bei Verlust ein dunkles Overlay mit rotem Glow. Zusätzlich werden alle verwendeten Persuasionsstrategien als Badge-Chips mit Häufigkeitsanzahl angezeigt.

Als KI-Assistent für Entwicklung und Fehlersuche wurde Claude genutzt.

---

### 2.4 Evaluation

Die quantitative Evaluation umfasst zwei Bereiche:

**Classifier-Evaluation:** Zum Vergleich wurde eine keyword-basierte Regelbaseline (`nlp/baseline.py`) implementiert, die handgepflegte Wortlisten für vier Labels verwendet und bei Mehrdeutigkeit auf `casual` zurückfällt.

| Modell | Macro-F1 |
|---|---|
| DistilBERT (finetuned) | **0,753** |
| Keyword-Baseline | **0,137** |

Der Abstand von über 0,6 Punkten zeigt deutlich den Mehrwert semantischer Repräsentation gegenüber lexikalischer Heuristik. Besonders bei kontextabhängigen Klassen wie `humor` und `pressure` versagt die Baseline, während DistilBERT auch implizite Strategien erkennt.

**RAG-Evaluation (RAGAS):** 15 handgeschriebene Ground-Truth-Tripel (5 je Charakter) wurden mit folgenden Metriken evaluiert:

| Metrik | Wert |
|---|---|
| context_precision | **0,60** |
| answer_relevancy | **0,42** |
| faithfulness | NaN (Timeouts) |

Die `faithfulness`-Metrik konnte aufgrund von Timeouts des lokalen LLM-Judges nicht zuverlässig erhoben werden. Dieser Befund ist selbst eine Erkenntnis: RAGAS setzt für vollständige Evaluation ein leistungsfähigeres LLM voraus, als llama3.2 unter lokalen Bedingungen zuverlässig bieten kann.

---

### 2.5 Fazit

Das Projekt demonstriert, wie klassische NLP-Methoden (Fine-Tuning, RAG, Instruction Prompting) zu einem kohärenten interaktiven System zusammengeführt werden können. Die Architektur ist vollständig lokal betreibbar und vermeidet damit Abhängigkeiten von externen Diensten.

Die wichtigste technische Erkenntnis betrifft die Robustheit: LLMs sind kein verlässlicher Rechner. Numerische Constraints müssen backend-seitig enforzt werden, Retry-Logik ist keine Vorsichtsmaßnahme sondern eine Notwendigkeit. Außerdem haben API-Breaking-Changes in ML-Libraries (wie der Wechsel von Objekt- auf Dictionary-Zugriff in der Ollama-Library) gezeigt, wie wichtig defensiver Code und Test-Coverage von Anfang an sind.

Ein kritischer Blick auf die Evaluation zeigt die Grenzen des Projekts: 200 Trainingsbeispiele sind für fünf Klassen wenig; die RAG-Evaluation ist durch die Qualität des lokalen LLM-Judges eingeschränkt. Beides sind bekannte Einschränkungen, die im wissenschaftlichen Kontext klar benannt werden sollten. Dennoch zeigt das Projekt, dass Transfer Learning aus vortrainierten Sprachmodellen auch mit kleinen, manuell annotierten Datensätzen zu praxistauglichen Ergebnissen führen kann.

---

## Tech Stack

| Bereich | Technologie |
|---|---|
| Backend | Python 3.11+, FastAPI, uvicorn |
| LLM | Ollama (lokal) — `llama3.2` |
| RAG | LlamaIndex VectorStoreIndex, `BAAI/bge-small-en-v1.5` Embeddings |
| NLP/ML | HuggingFace Transformers, `distilbert-base-multilingual-cased` |
| RAG Evaluation | RAGAS |
| Frontend | React 18 + Vite 5, Vanilla CSS |

## Charaktere

| Charakter | Alter | Schwierigkeit |
|---|---|---|
| Max | 22 | ★★★★ |
| Tomi | 23 | ★★ |
| Johannes | 25 | ★ |

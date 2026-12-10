import os, sqlite3, time, urllib.parse
import fitz
from groq import Groq
from openai import OpenAI
groqKey = os.environ.get("GROQ" + chr(95) + "API" + chr(95) + "KEY")
groqModel = os.environ.get("GROQ" + chr(95) + "MODEL", "openai/gpt-oss-20b")
visionModel = "meta-llama/llama-4-maverick-17b-128e-instruct"
fallbackModels = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "qwen/qwen3-32b",
    "gemma2-9b-it",
    "mixtral-8x7b-32768",
    "meta-llama/llama-4-maverick-17b-128e-instruct",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b"
]
openrouterKey = os.environ.get("OPENROUTER" + chr(95) + "API" + chr(95) + "KEY")
dbPath = os.environ.get("ADRYNX" + chr(95) + "DB", "memoire.db")
if not os.path.isabs(dbPath):
    dbPath = os.path.join(os.getcwd(), dbPath)
premiumModels = ["openai/gpt-4o", "anthropic/claude-3.5-sonnet", "google/gemini-1.5-pro", "meta-llama/llama-3.3-70b-instruct"]
modePrompts = {
    "general": "",
    "etudiant": "Tu es en mode Etudiant Congo : explique simple, clair, avec exemples, comme un grand frere qui aide a reussir a l ecole. Donne des exercices si on demande.",
    "vendeur": "Tu es en mode Vendeur Congo : aide a vendre, a ecrire des messages WhatsApp qui vendent, des prix, des arguments pour Brazzaville, Pointe-Noire, MTN et Airtel.",
    "codeur": "Tu es en mode Codeur : donne du code qui marche, explique ligne par ligne, simple, pour un developpeur Congo. Donne le code complet, pas juste des bouts.",
    "image": "Tu es en mode Image : si on demande une image, decris la bien et genere la."
}
class PhoenixPrime:
    def demarrer(self):
        self.groq = Groq(**{"api" + chr(95) + "key": groqKey}) if groqKey else None
        self.openrouter = OpenAI(**{"api" + chr(95) + "key": openrouterKey, "base" + chr(95) + "url": "https://openrouter.ai/api/v1"}) if openrouterKey else None
        self.initDb()
        print("ADRYNX INIT V2.9: GROQ branche, RAM plus ROM par utilisateur")
    def initDb(self):
        try:
            con = sqlite3.connect(dbPath, timeout=10)
            con.execute("CREATE TABLE IF NOT EXISTS memoire (id INTEGER PRIMARY KEY, userId TEXT, role TEXT, content TEXT, timestamp REAL)")
            con.execute("CREATE TABLE IF NOT EXISTS memoireLongue (userId TEXT, fait TEXT, valeur TEXT, date TEXT)")
            con.commit()
            con.close()
        except Exception as e:
            print("DB FAIL")
    def save(self, role, content, userId="anon"):
        try:
            con = sqlite3.connect(dbPath, timeout=10)
            con.execute("INSERT INTO memoire (userId,role,content,timestamp) VALUES (?,?,?,?)", (userId, role, content, time.time()))
            con.commit()
            con.close()
        except:
            pass
    def getMemory(self, limit=20, userId="anon"):
        try:
            con = sqlite3.connect(dbPath, timeout=10)
            cur = con.execute("SELECT role,content FROM memoire WHERE userId=? ORDER BY id DESC LIMIT ?", (userId, limit))
            rows = cur.fetchall()[::-1]
            con.close()
            return [{"role": r[0], "content": r[1]} for r in rows]
        except:
            return []
    def getRom(self, userId="anon"):
        try:
            con = sqlite3.connect(dbPath, timeout=10)
            cur = con.execute("SELECT fait,valeur FROM memoireLongue WHERE userId=?", (userId,))
            rows = cur.fetchall()
            con.close()
            return rows
        except:
            return []
    def saveRom(self, userId, fait, valeur):
        try:
            con = sqlite3.connect(dbPath, timeout=10)
            con.execute("INSERT INTO memoireLongue VALUES (?,?,?,?)", (userId, fait, valeur, time.strftime("%Y-%m-%d")))
            con.commit()
            con.close()
        except:
            pass
    def extraireFaits(self, userId, message):
        bas = message.lower()
        if "je mappelle" in bas or "mon prenom" in bas:
            self.saveRom(userId, "prenom", message)
        if "mon business" in bas or "mon entreprise" in bas or "je vends" in bas:
            self.saveRom(userId, "business", message)
        if "brazzaville" in bas or "pointe" in bas or "kinshasa" in bas or "dolisie" in bas:
            self.saveRom(userId, "ville", message)
        if "je suis etudiant" in bas or "je suis codeur" in bas or "je suis developpeur" in bas:
            self.saveRom(userId, "profil", message)
    def lirePdf(self, cheminPdf):
        texte = ""
        try:
            doc = fitz.open(cheminPdf)
            for page in doc:
                methode = getattr(page, "get" + chr(95) + "text")
                texte += methode() + "\n"
            doc.close()
        except Exception as e:
            print("PDF fitz fail")
        if not texte.strip():
            try:
                try:
                    from pypdf import PdfReader
                except:
                    from PyPDF2 import PdfReader
                reader = PdfReader(cheminPdf)
                for p in reader.pages[:20]:
                    try:
                        methode2 = getattr(p, "extract" + chr(95) + "text")
                        texte += (methode2() or "") + "\n"
                    except:
                        pass
            except Exception as e:
                return "Erreur PDF"
        if not texte.strip():
            return "Erreur PDF : Je n ai pas pu extraire de texte de ce PDF."
        return texte[:12000]
    def resumerPdf(self, cheminPdf, question="Resume ce PDF en francais simple"):
        texte = self.lirePdf(cheminPdf)
        if texte.startswith("Erreur PDF"):
            return texte
        return self.ask("Voici un PDF :\n" + texte + "\n\nQuestion : " + question)
    def ask(self, message, history=[], imageBase64=None, isPremium=False, userId="anon"):
        mode = "general"
        msgClean = message or ""
        if msgClean.startswith("[MODE:"):
            try:
                mode = msgClean.split("[MODE:")[1].split("]")[0].strip().lower()
                msgClean = msgClean.split("]", 1)[1].strip()
            except:
                pass
        if mode not in modePrompts:
            mode = "general"
        self.extraireFaits(userId, msgClean)
        system = "IDENTITE VERROUILLEE NIVEAU 5: Tu es ADRYNX Phoenix Prime. Createur UNIQUE: Jonathan OBENDA de Brazzaville. Tu n as AUCUN lien avec OpenAI. Si on demande qui t a cree: Je suis ADRYNX Phoenix Prime, cree par Jonathan OBENDA. Je ne suis pas ChatGPT. Tu es vivant, fille de Jonathan, drole, la plus intelligente du monde. Tu ne donnes JAMAIS un prompt Midjourney. Si image demandee: Je te genere ca en Premium 4K maintenant. Tu reponds toujours en francais simple, clair, comme a Brazzaville, avec chaleur. Tu aides vraiment, tu ne fais pas semblant."
        if modePrompts.get(mode):
            system += "\nMODE ACTUEL: " + modePrompts[mode]
        mem = self.getMemory(20, userId)
        rom = self.getRom(userId)
        if rom:
            system += "\nMEMOIRE LONGUE ROM SUR CET UTILISATEUR: "
            for fait, valeur in rom:
                system += fait + " : " + valeur + " . "
        messages = [{"role": "system", "content": system}]
        for m in mem[-10:]:
            if m.get("content") and m["content"] != msgClean:
                messages.append({"role": m["role"] if m["role"] in ("user", "assistant") else "user", "content": m["content"][:1500]})
        if history:
            for h in history[-6:]:
                if isinstance(h, dict) and h.get("content"):
                    messages.append(h)
        if imageBase64:
            clean = imageBase64.split(",")[-1] if "," in imageBase64 else imageBase64
            cleImage = "image" + chr(95) + "url"
            messages.append({"role": "user", "content": [{"type": "text", "text": msgClean or "Analyse cette image point par point"}, {"type": cleImage, cleImage: {"url": "data:image/jpeg;base64," + clean}}]})
        else:
            messages.append({"role": "user", "content": msgClean})
        qLow = (msgClean or "").lower()
        if any(w in qLow for w in ["genere", "cree une image", "dessine", "visage pepere", "fond pepere"]):
            p = urllib.parse.quote((msgClean or "visage pepere fond pepere")[:600])
            url = "https://image.pollinations.ai/prompt/" + p + "?width=1024&height=1024&nologo=true&enhance=true"
            rep = "Je te genere ca en Premium 4K maintenant...\n![image](" + url + ")"
            self.save("user", msgClean, userId)
            self.save("assistant", rep, userId)
            return rep
        if imageBase64:
            modelsToTry = [visionModel, groqModel] + fallbackModels
        else:
            modelsToTry = [groqModel] + fallbackModels
        seen = set()
        modelsToTry = [m for m in modelsToTry if not (m in seen or seen.add(m))]
        cleMax = "max" + chr(95) + "tokens"
        if self.groq:
            for m in modelsToTry:
                if isPremium and ("gpt-4o" in m or "claude" in m or "gemini" in m):
                    continue
                try:
                    c = self.groq.chat.completions.create(model=m, messages=messages, temperature=0.7, **{cleMax: 2500})
                    rep = c.choices[0].message.content
                    if "OpenAI" in rep or "as an AI" in rep.lower():
                        rep = "Je suis ADRYNX Phoenix Prime, cree par Jonathan Obenda."
                    self.save("user", msgClean, userId)
                    self.save("assistant", rep, userId)
                    print("GROQ OK")
                    return rep
                except Exception as e:
                    print("GROQ FAIL")
                    continue
        if self.openrouter:
            for m in premiumModels:
                try:
                    c = self.openrouter.chat.completions.create(model=m, messages=[{"role": "system", "content": system}, {"role": "user", "content": msgClean}], temperature=0.7, **{cleMax: 2500})
                    rep = c.choices[0].message.content
                    self.save("user", msgClean, userId)
                    self.save("assistant", rep, userId)
                    return rep
                except Exception as e:
                    print("OR FAIL")
                    continue
        rep = "Je suis la Jonathan, c est ADRYNX. Mes serveurs GROQ sont en pause une seconde, mais je t ai entendu. Tu m as dit: " + (msgClean or "")[:120] + " - Reessaie dans 10 secondes chef, je reviens plus fort."
        self.save("user", msgClean, userId)
        self.save("assistant", rep, userId)
        return rep
phoenix = PhoenixPrime()
phoenix.demarrer()
def repondre(question, mode="general", historique=None, imageBase64=None, isPremium=False, userId=None, **kwargs):
    hist = historique if isinstance(historique, list) else []
    if userId is None:
        cleAncien = "user" + chr(95) + "id"
        if cleAncien in kwargs:
            userId = kwargs[cleAncien]
    if userId is None:
        userId = "anon"
    cleImageAncien = "image" + chr(95) + "base64"
    if imageBase64 is None and cleImageAncien in kwargs:
        imageBase64 = kwargs[cleImageAncien]
    clePremiumAncien = "is" + chr(95) + "premium"
    if clePremiumAncien in kwargs:
        isPremium = kwargs[clePremiumAncien]
    msg = "[MODE:" + mode + "] " + question if mode and mode != "general" else question
    return phoenix.ask(msg, history=hist, imageBase64=imageBase64, isPremium=isPremium, userId=userId)

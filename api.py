from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
import sqlite3, time, os, uuid
app = FastAPI(title="ADRYNX PHOENIX PRIME V16")
adminPassword = "ADRYNX2026"
adminToken = "adrynxboss2026"
ramMemoire = {}
def getCon(db):
    return sqlite3.connect(db, timeout=10)
def checkLimit(uid):
    try:
        con = getCon("memoire.db")
        con.execute("CREATE TABLE IF NOT EXISTS limits (userId TEXT, date TEXT, count INT, PRIMARY KEY(userId,date))")
        today = time.strftime("%Y-%m-%d")
        r = con.execute("SELECT count FROM limits WHERE userId=? AND date=?", (uid, today)).fetchone()
        con.close()
        return r[0] if r else 0
    except:
        return 0
def bumpLimit(uid):
    try:
        con = getCon("memoire.db")
        con.execute("CREATE TABLE IF NOT EXISTS limits (userId TEXT, date TEXT, count INT, PRIMARY KEY(userId,date))")
        today = time.strftime("%Y-%m-%d")
        con.execute("INSERT INTO limits VALUES (?,?,1) ON CONFLICT(userId,date) DO UPDATE SET count=count+1", (uid, today))
        con.commit()
        con.close()
    except:
        pass
def initDb():
    con = getCon("settings.db")
    con.execute("CREATE TABLE IF NOT EXISTS settings (userId TEXT PRIMARY KEY, style TEXT, chaleur TEXT, enthousiasme TEXT, emojis TEXT, couleur TEXT, memoire TEXT)")
    con.commit()
    con.close()
    con = getCon("memoire.db")
    con.execute("CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, tel TEXT, date TEXT, premium INTEGER, unlimited INTEGER, messages INTEGER, images INTEGER)")
    con.execute("CREATE TABLE IF NOT EXISTS transactions (id TEXT PRIMARY KEY, userId TEXT, tel TEXT, ref TEXT, amount TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS limits (userId TEXT, date TEXT, count INT, PRIMARY KEY(userId,date))")
    con.execute("CREATE TABLE IF NOT EXISTS memoireLongue (userId TEXT, fait TEXT, valeur TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS memoireDiscussion (userId TEXT, role TEXT, texte TEXT, date TEXT)")
    con.commit()
    con.close()
initDb()
def getRam(uid):
    return ramMemoire.get(uid, [])
def addRam(uid, role, texte):
    liste = ramMemoire.get(uid, [])
    liste.append({"role": role, "texte": texte})
    ramMemoire[uid] = liste[-12:]
def getRom(uid):
    try:
        con = getCon("memoire.db")
        rows = con.execute("SELECT fait, valeur FROM memoireLongue WHERE userId=?", (uid,)).fetchall()
        con.close()
        return rows
    except:
        return []
def saveRom(uid, fait, valeur):
    try:
        con = getCon("memoire.db")
        con.execute("INSERT INTO memoireLongue VALUES (?,?,?,?)", (uid, fait, valeur, time.strftime("%Y-%m-%d")))
        con.commit()
        con.close()
    except:
        pass
def extraireFaits(uid, message):
    bas = message.lower()
    if "je mappelle" in bas or "je m appelle" in bas or "mon prenom" in bas:
        saveRom(uid, "prenom", message)
    if "mon business" in bas or "mon entreprise" in bas or "je vends" in bas or "je suis vendeur" in bas:
        saveRom(uid, "business", message)
    if "brazzaville" in bas or "pointe" in bas or "kinshasa" in bas or "dolisie" in bas:
        saveRom(uid, "ville", message)
    if "je suis etudiant" in bas or "je suis codeur" in bas or "je suis developpeur" in bas:
        saveRom(uid, "profil", message)
try:
    import adrynx as cerveau
    print("ADRYNX INIT V2.7: Intelligence infinie branchee")
except Exception as e:
    cerveau = None
    print("ADRYNX INIT ECHEC")
def safeFile(name):
    if name and os.path.exists(name):
        return FileResponse(name)
    return {"error": "Fichier non trouve: " + str(name)}
@app.get("/")
def root():
    return safeFile("landing.html")
@app.get("/app")
def appPage():
    return safeFile("index.html")
@app.get("/vocal.html")
def vocalPage():
    return safeFile("index.html")
@app.get("/pay")
def pay():
    return safeFile("pay.html")
@app.get("/admin")
def admin():
    return safeFile("admin.html")
@app.get("/favicon.ico")
def favicon():
    return safeFile("icon-192.png")
@app.get("/robots.txt")
def robots():
    return safeFile("robots.txt")
@app.get("/sitemap.xml")
def sitemap():
    return safeFile("sitemap.xml")
@app.get("/orb.mp4")
def orb():
    return safeFile("orb.mp4")
@app.get("/icon-192.png")
def i192():
    return safeFile("icon-192.png")
@app.get("/icon-512.png")
def i512():
    return safeFile("icon-512.png")
@app.get("/style.css")
def css():
    return safeFile("style.css")
@app.get("/sw.js")
def sw():
    return safeFile("sw.js")
@app.get("/manifest.json")
def mani():
    return safeFile("manifest.json")
@app.get("/api/health")
def health():
    return {"ok": True, "intelligence": "branchee" if cerveau else "coupee"}
@app.post("/api/admin/login")
async def adminLogin(req: Request):
    d = await req.json()
    if d.get("password") == adminPassword:
        return {"token": adminToken}
    return {"error": "Mauvais mot de passe"}
@app.get("/api/admin/data")
def adminData(req: Request):
    token = req.headers.get("x-admin-token")
    if token != adminToken:
        return {"error": "Non autorise"}
    con = getCon("memoire.db")
    users = con.execute("SELECT * FROM users").fetchall()
    txs = con.execute("SELECT * FROM transactions").fetchall()
    con.close()
    return {
        "users": [{"id": r[0], "tel": r[1], "date": r[2], "premium": bool(r[3]), "unlimited": bool(r[4]), "messages": r[5], "images": r[6]} for r in users],
        "transactions": [{"id": r[0], "userId": r[1], "tel": r[2], "ref": r[3], "amount": r[4], "date": r[5]} for r in txs]
    }
@app.post("/api/admin/user")
async def adminUser(req: Request):
    token = req.headers.get("x-admin-token")
    if token != adminToken:
        return {}
    d = await req.json()
    con = getCon("memoire.db")
    uid, act = d.get("id"), d.get("action")
    if act == "premium":
        con.execute("UPDATE users SET premium=1 WHERE id=?", (uid,))
    if act == "unlimited":
        con.execute("UPDATE users SET unlimited=1 WHERE id=?", (uid,))
    if act == "ban":
        con.execute("UPDATE users SET premium=0, unlimited=0 WHERE id=?", (uid,))
    if act == "delete":
        con.execute("DELETE FROM users WHERE id=?", (uid,))
    con.commit()
    con.close()
    return {"ok": True}
@app.post("/api/admin/validate")
async def adminVal(req: Request):
    token = req.headers.get("x-admin-token")
    if token != adminToken:
        return {}
    d = await req.json()
    con = getCon("memoire.db")
    con.execute("DELETE FROM transactions WHERE id=?", (d.get("id"),))
    con.commit()
    con.close()
    return {"ok": True}
@app.post("/api/chat")
async def chat(req: Request):
    try:
        d = await req.json()
        uid = str(d.get("userId", d.get("user", "anon")))[:50]
        if checkLimit(uid) >= 25 and not d.get("isVip", False):
            return {"reponse": "Limite 25 sur 25. Premium 1000F par semaine sur /pay - MTN 061174945"}
        message = str(d.get("message", ""))[:2000]
        extraireFaits(uid, message)
        addRam(uid, "user", message)
        rom = getRom(uid)
        ram = getRam(uid)
        contexte = ""
        if rom:
            contexte += "Memoire longue sur cet utilisateur : "
            for fait, valeur in rom:
                contexte += fait + " : " + valeur + " . "
        if ram:
            contexte += "Discussion en cours : "
            for m in ram[-6:]:
                contexte += m["role"] + " : " + m["texte"] + " . "
        contexte += "Nouveau message : " + message
        rep = ""
        if cerveau is not None and hasattr(cerveau, "repondre"):
            try:
                rep = cerveau.repondre(contexte, mode=d.get("mode", "general"), userId=uid)
            except TypeError:
                cle = "user" + chr(95) + "id"
                rep = cerveau.repondre(contexte, mode=d.get("mode", "general"), **{cle: uid})
        else:
            rep = "ADRYNX respire, cerveau en pause, reessaie."
        addRam(uid, "assistant", rep)
        bumpLimit(uid)
        return {"reponse": rep}
    except Exception as e:
        return {"reponse": "ADRYNX respire, reessaie : " + str(e)[:80]}
def extrairePdfTexte(chemin):
    texte = ""
    try:
        import fitz
        doc = fitz.open(chemin)
        for p in doc:
            methode = getattr(p, "get" + chr(95) + "text")
            texte += methode() + "\n"
        doc.close()
    except Exception:
        pass
    return texte.strip()[:12000]
@app.post("/api/upload-pdf")
async def uploadPdf(file: UploadFile = File(...)):
    chemin = None
    try:
        contenu = await file.read()
        if len(contenu) > 10*1024*1024:
            return {"reponse": "Chef, ce PDF est trop lourd. Envoie un PDF de moins de 10Mo."}
        if not (file.filename or "").lower().endswith(".pdf"):
            return {"reponse": "Chef, envoie un vrai fichier .pdf."}
        chemin = "/tmp/" + uuid.uuid4().hex + ".pdf"
        with open(chemin, "wb") as f:
            f.write(contenu)
        texte = extrairePdfTexte(chemin)
        if not texte:
            return {"reponse": "Chef, je n ai pas pu lire ce PDF. Il est peut etre scanne en image, ou protege. Essaie un autre PDF avec du vrai texte."}
        prompt = "Voici le texte d un PDF que l utilisateur vient d envoyer. Resume le en francais simple, clair, avec les points importants en liste. Texte :\n\n" + texte
        rep = ""
        if cerveau is not None and hasattr(cerveau, "repondre"):
            try:
                rep = cerveau.repondre(prompt, mode="general", userId="pdfuser")
            except TypeError:
                cle = "user" + chr(95) + "id"
                rep = cerveau.repondre(prompt, mode="general", **{cle: "pdfuser"})
        return {"reponse": rep}
    except Exception as e:
        return {"reponse": "Erreur PDF : " + str(e)[:100]}
    finally:
        if chemin and os.path.exists(chemin):
            try:
                os.remove(chemin)
            except:
                pass
@app.post("/api/pay/request")
async def payReq(req: Request):
    return {"ok": True, "mtn": "061174945", "nom": "OBENDA JONATHAN"}
@app.get("/api/settings/{userId}")
def getSettings(userId: str):
    con = getCon("settings.db")
    r = con.execute("SELECT style, chaleur, enthousiasme, emojis, couleur, memoire FROM settings WHERE userId=?", (userId,)).fetchone()
    con.close()
    if not r:
        return {"style": "Par defaut", "chaleur": "Par defaut", "enthousiasme": "Par defaut", "emojis": "Par defaut", "couleur": "Orange", "memoire": "Active"}
    return {"style": r[0], "chaleur": r[1], "enthousiasme": r[2], "emojis": r[3], "couleur": r[4], "memoire": r[5]}
@app.post("/api/settings/save")
async def saveSettings(req: Request):
    d = await req.json()
    uid = d.get("userId", "anon")
    con = getCon("settings.db")
    con.execute("INSERT OR REPLACE INTO settings VALUES (?,?,?,?,?,?,?)", (uid, d.get("style", "Par defaut"), d.get("chaleur", "Par defaut"), d.get("enthousiasme", "Par defaut"), d.get("emojis", "Par defaut"), d.get("couleur", "Orange"), d.get("memoire", "Active")))
    con.commit()
    con.close()
    return {"ok": True}
@app.get("/api/utilisation/{userId}")
def utilisation(userId: str):
    return {"limite": str(checkLimit(userId)) + "/25 aujourd hui", "reset": "Demain 00:00 Brazzaville", "credits": "Gratuit"}
@app.get("/api/memoire/{userId}")
def voirMemoire(userId: str):
    rom = getRom(userId)
    ram = getRam(userId)
    return {"rom": [{"fait": f, "valeur": v} for f, v in rom], "ram": ram}
@app.post("/api/memoire/effacer")
async def effacerMemoire(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    ramMemoire.pop(uid, None)
    con = getCon("memoire.db")
    con.execute("DELETE FROM memoireLongue WHERE userId=?", (uid,))
    con.commit()
    con.close()
    return {"ok": True}
try:
    from community import router as communityRouter
    methode = getattr(app, "include" + chr(95) + "router")
    methode(communityRouter)
except Exception as e:
    print("Community off")

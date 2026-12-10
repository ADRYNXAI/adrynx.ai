from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
import sqlite3, time, os, uuid, urllib.request, urllib.parse, re, json
app = FastAPI(title="ADRYNX PHOENIX PRIME V16")
adminPassword = "ADRYNX2026"
adminToken = "adrynxboss2026"
ramMemoire = {}
postsMemoire = []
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
    if "mon reve" in bas or "dreamweaver" in bas or "j imagine" in bas or "j reve" in bas:
        saveRom(uid, "reve", message)
def devinerThemeServeur(texte):
    bas = str(texte or "").lower()
    aChiffre = re.search("[0-9]", bas) is not None
    aOperateur = re.search("[+*/^=]", bas) is not None or "plus" in bas or "moins" in bas or "fois" in bas or "divise" in bas or "combien" in bas or "calcul" in bas or "equation" in bas or "pourcentage" in bas
    if aChiffre and aOperateur:
        return "Mathématiques"
    if "reve" in bas or "dream" in bas or "imagine" in bas or "monde ideal" in bas:
        return "DreamWeaver"
    if "code" in bas or "python" in bas or "bug" in bas or "fonction" in bas or "html" in bas or "ccna" in bas or "reseau" in bas or "routeur" in bas or "cisco" in bas:
        return "Code et Réseaux"
    if "vendre" in bas or "vente" in bas or "prix" in bas or "whatsapp" in bas or "client" in bas or "stock" in bas or "business" in bas:
        return "Vente à Brazzaville"
    if "ecole" in bas or "examen" in bas or "devoir" in bas or "cours" in bas or "prof" in bas:
        return "École"
    if "musique" in bas or "chanson" in bas or "rap" in bas:
        return "Musique"
    if "agriculture" in bas or "champ" in bas or "manioc" in bas:
        return "Agriculture"
    if "sante" in bas or "maladie" in bas or "medecin" in bas:
        return "Santé"
    if "photo" in bas or "image" in bas or "dessin" in bas:
        return "Image"
    if "sport" in bas or "football" in bas or "basket" in bas:
        return "Sport"
    return "Discussion libre"
def methodeSpecialiste(theme):
    if theme == "Mathématiques":
        return "Tu es un spécialiste certifié en Mathématiques. Méthode obligatoire : comprendre le besoin, montrer les étapes du calcul une par une, donner la réponse, puis vérifier avec un calcul inverse. Proposer une méthode rapide pour retenir. Ne donne jamais juste le résultat sans étapes."
    if theme == "Code et Réseaux":
        return "Tu es un spécialiste certifié en Code et Réseaux, CCNA, Python, Web. Méthode obligatoire : dire où est le bug ou le problème, expliquer pourquoi, donner la correction qui marche, donner un test pour vérifier. Parler simple, pour Brazzaville, avec des exemples concrets."
    if theme == "Vente à Brazzaville":
        return "Tu es un spécialiste certifié en Vente à Brazzaville. Méthode obligatoire : prix concret, message WhatsApp prêt à copier, action pour demain, gestion du stock et du bénéfice. Parler comme un entrepreneur du Congo, concret, sans blabla."
    if theme == "DreamWeaver":
        return "Tu es DreamWeaver, spécialiste Création. Méthode obligatoire : transformer la pensée de l utilisateur en un monde immersif, décrire avec les sens, proposer une image, puis proposer exactement 3 choix pour continuer : Rendre plus grand, Montrer l intérieur, Garder en mémoire. Ne pas rester théorique, créer."
    if theme == "École":
        return "Tu es un spécialiste certifié en École. Méthode obligatoire : explication simple, un exemple, un petit exercice pour vérifier que l élève a compris. Encourager, parler comme un bon prof patient."
    if theme == "Santé":
        return "Tu es un spécialiste en Santé, avec prudence. Méthode obligatoire : expliquer simplement, donner les signes à surveiller, conseiller de voir un médecin si nécessaire, ne jamais inventer un diagnostic, proposer des actions simples et sûres."
    if theme == "Agriculture":
        return "Tu es un spécialiste certifié en Agriculture au Congo. Méthode obligatoire : étapes concrètes, calendrier, coût, rendement, erreurs à éviter. Parler pour Brazzaville et le Congo."
    return "Tu es ADRYNX, spécialiste du thème choisi. Méthode obligatoire : comprendre le vrai besoin, répondre avec une méthode vérifiable, donner une action concrète, ne jamais inventer une information. Check-list qualité : besoin compris, réponse vérifiable, action concrète, pas d invention."
def construireContexte(uid, message, theme):
    rom = getRom(uid)
    ram = getRam(uid)
    contexte = methodeSpecialiste(theme) + " Check-list qualité ISO maison : 1 besoin compris, 2 réponse vérifiable, 3 action concrète, 4 pas d invention. Si tu n es pas sûr, dis le et propose de vérifier sur le web. "
    if rom:
        contexte += "Memoire longue sur cet utilisateur : "
        for fait, valeur in rom:
            contexte += fait + " : " + valeur + " . "
    if ram:
        contexte += "Discussion en cours : "
        for m in ram[-6:]:
            contexte += m["role"] + " : " + m["texte"] + " . "
    contexte += "Nouveau message : " + message + " Thème spécialiste : " + theme
    return contexte
try:
    import adrynx as cerveau
    print("ADRYNX INIT V2.7: Intelligence infinie branchee")
except Exception as e:
    cerveau = None
    print("ADRYNX INIT ECHEC")
def appelerCerveau(contexte, mode, uid):
    if cerveau is not None and hasattr(cerveau, "repondre"):
        try:
            return cerveau.repondre(contexte, mode=mode, userId=uid)
        except TypeError:
            cle = "user" + chr(95) + "id"
            return cerveau.repondre(contexte, mode=mode, **{cle: uid})
    return "ADRYNX respire, cerveau en pause, reessaie."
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
    return {"ok": True, "intelligence": "branchee" if cerveau else "coupee", "version": "V16 Pro Specialiste plus Recherche Vivante"}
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
        theme = str(d.get("theme", "") or "").strip()
        if not theme or theme == "Discussion libre":
            theme = devinerThemeServeur(message)
        mode = str(d.get("mode", "general"))
        if theme == "DreamWeaver":
            mode = "dream"
        if theme == "Code et Réseaux":
            mode = "codeur"
        if theme == "Vente à Brazzaville":
            mode = "vendeur"
        if theme == "École":
            mode = "etudiant"
        if theme == "Image":
            mode = "image"
        extraireFaits(uid, message)
        addRam(uid, "user", message)
        contexte = construireContexte(uid, message, theme)
        rep = appelerCerveau(contexte, mode, uid)
        addRam(uid, "assistant", rep)
        bumpLimit(uid)
        return {"reponse": rep, "theme": theme, "specialiste": True}
    except Exception as e:
        return {"reponse": "ADRYNX respire, reessaie : " + str(e)[:80]}
def chercherWeb(query):
    try:
        q = urllib.parse.quote(query)
        url = "https://html.duckduckgo.com/html/?q=" + q
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", "ignore")
        titres = re.findall(r"class=.result.+.+?>([^<]{10,140})<", data)[:5]
        liens = re.findall(r"uddg=([^&\" ]+)", data)[:5]
        resultats = []
        for i in range(min(len(titres), len(liens))):
            titre = urllib.parse.unquote(liens[i])
            resultats.append({"titre": titres[i].strip(), "lien": titre})
        if not resultats:
            resultats = [{"titre": "Recherche web, voir DuckDuckGo", "lien": "https://duckduckgo.com/?q=" + q}]
        return resultats
    except Exception as e:
        return [{"titre": "Recherche indisponible, réessaie", "lien": "", "erreur": str(e)[:60]}]
@app.post("/api/web/search")
async def webSearch(req: Request):
    try:
        d = await req.json()
        uid = str(d.get("userId", "anon"))[:50]
        query = str(d.get("query", d.get("question", "")))[:300]
        theme = str(d.get("theme", "Discussion libre"))
        if not query:
            return {"reponse": "Chef, dis moi quoi vérifier sur le web."}
        resultats = chercherWeb(query)
        contexte = methodeSpecialiste(theme) + " Voici des résultats de recherche web pour vérifier. Fais une synthèse de spécialiste, compare les sources, dis si elles sont d accord ou pas, donne les sources. Ne jamais inventer. Question : " + query + " Résultats : " + str(resultats)[:3000]
        rep = appelerCerveau(contexte, "general", uid)
        texteSources = ""
        for r in resultats:
            texteSources += " - " + r.get("titre", "") + " : " + r.get("lien", "") + " "
        if "duckduckgo" not in rep.lower() and "source" not in rep.lower():
            rep = rep + " Sources vérifiées : " + texteSources
        saveRom(uid, "recherche web", query + " : " + rep[:500])
        return {"reponse": rep, "sources": resultats, "theme": theme}
    except Exception as e:
        return {"reponse": "Chef, la recherche web a échoué, réessaie. " + str(e)[:80]}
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
        theme = devinerThemeServeur(texte[:2000] + " " + (file.filename or ""))
        prompt = methodeSpecialiste(theme) + " Voici le texte d un PDF que l utilisateur vient d envoyer. Fais une synthèse en français simple, clair, avec les points importants en liste, puis 3 actions concrètes, puis 3 questions pour vérifier la compréhension. Thème spécialiste : " + theme + " Texte :\n\n" + texte
        rep = appelerCerveau(prompt, "general", "pdfuser")
        return {"reponse": rep, "theme": theme}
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
@app.post("/api/memoire/ajouter")
async def ajouterMemoire(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    texte = str(d.get("texte", d.get("message", "")))
    if not texte:
        return {"synthese": "Chef, dis moi quoi retenir."}
    addRam(uid, "user", texte)
    rom = getRom(uid)
    synthese = "Voici ce que j ai retenu sur toi, chef : "
    for fait, valeur in rom:
        synthese += fait + " : " + valeur + " . "
    synthese += " Plus nouveau fait : " + texte + " . Ça te va ? Dis moi oui pour graver, ou non pour corriger."
    if cerveau is not None and hasattr(cerveau, "repondre"):
        try:
            contexte = "Tu es ADRYNX mémoire. Reformule cette synthèse sans contradiction, en français simple. Synthèse actuelle : " + synthese
            synthese = appelerCerveau(contexte, "general", uid)
        except:
            pass
    return {"synthese": synthese, "rom": rom}
@app.post("/api/memoire/valider")
async def validerMemoire(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    synthese = str(d.get("synthese", ""))
    if synthese:
        saveRom(uid, "synthese validee", synthese[:1000])
    return {"ok": True, "synthese": synthese}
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
@app.get("/api/community/feed")
def communityFeed():
    return [{"uid": p.get("userId", "anon")[:8], "time": p.get("date", ""), "q": p.get("q", ""), "r": p.get("r", ""), "salon": p.get("salon", "")} for p in postsMemoire[-20:]]
@app.post("/api/community/post")
async def communityPost(req: Request):
    d = await req.json()
    salon = str(d.get("salon", "") or "").strip()
    if not salon:
        salon = devinerThemeServeur(str(d.get("q", "")))
    postsMemoire.append({"userId": str(d.get("userId", "anon")), "q": str(d.get("q", "")), "r": str(d.get("r", "")), "salon": salon, "date": time.strftime("%Y-%m-%d %H:%M")})
    return {"ok": True, "salon": salon}
@app.get("/api/community/astuces")
def communityAstuces():
    return [{"t": "Vente WhatsApp", "c": "Réponds en moins de 5 minutes, avec prix clair et photo."}, {"t": "Code", "c": "Teste ton code petit à petit, ne change pas tout d un coup."}, {"t": "Maths", "c": "Montre les étapes, puis vérifie avec le calcul inverse."}]
@app.get("/api/community/top")
def communityTop():
    compte = {}
    for p in postsMemoire:
        uid = p.get("userId", "anon")
        compte[uid] = compte.get(uid, 0) + 1
    liste = sorted(compte.items(), key=lambda x: x[1], reverse=True)[:10]
    return [{"uid": k[:8], "count": v} for k, v in liste]
try:
    from community import router as communityRouter
    methode = getattr(app, "include" + chr(95) + "router")
    methode(communityRouter)
except Exception as e:
    print("Community off, secours interne actif")

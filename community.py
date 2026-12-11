# community.py - EVOLUE CROISSANCE - Feed / Post / Like / Commentaires / Astuces / Top
# Ne coupe jamais api.py - Compatible avec Apy.py V16 Croissance 500 vers 1000+
import sqlite3, time, uuid
from fastapi import APIRouter, Request
from datetime import datetime

router = APIRouter()
DB = "memoire.db"

def get_con():
    con = sqlite3.connect(DB, check_same_thread=False, timeout=10)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    con.execute("CREATE TABLE IF NOT EXISTS communityPosts (id TEXT PRIMARY KEY, userId TEXT, salon TEXT, question TEXT, reponse TEXT, anonyme INTEGER, likes INTEGER, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS communityCommentaires (id TEXT PRIMARY KEY, postId TEXT, userId TEXT, texte TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS likesParPersonne (postId TEXT, userId TEXT, PRIMARY KEY(postId, userId))")
    con.execute("CREATE TABLE IF NOT EXISTS astuces (id INTEGER PRIMARY KEY, titre TEXT, contenu TEXT, ts REAL)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_community_date ON communityPosts(date)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_community_salon ON communityPosts(salon)")
    con.commit()
    return con

def _seed_astuces(con):
    try:
        if con.execute("SELECT COUNT(*) FROM astuces").fetchone()[0] == 0:
            base = [
                ("Deploy Render", "uvicorn api:app --host 0.0.0.0 --port $PORT"),
                ("Orbe offline", "sw.js cache-first orb.mp4"),
                ("Groq Free", "openai/gpt-oss-120b"),
                ("PWA Brazzaville", "icons locaux"),
                ("Vente WhatsApp", "Reponds en moins de 5 minutes, avec prix clair et photo."),
                ("Code", "Teste ton code petit a petit, ne change pas tout d un coup."),
                ("Maths", "Montre les etapes, puis verifie avec le calcul inverse."),
                ("DreamWeaver", "Decris ton monde avec les sens, puis choisis Zoom, Montagnes ou Personnage."),
            ]
            for t, c in base:
                con.execute("INSERT INTO astuces (titre,contenu,ts) VALUES (?,?,?)", (t, c, time.time()))
            con.commit()
    except Exception as e:
        print(f"Seed astuces fail: {e}")

def _format_post(r, con):
    # r: id, userId, salon, question, reponse, anonyme, likes, date
    try:
        nbCom = con.execute("SELECT COUNT(*) FROM communityCommentaires WHERE postId=?", (r[0],)).fetchone()[0]
        coms = con.execute("SELECT userId, texte, date FROM communityCommentaires WHERE postId=? ORDER BY date ASC LIMIT 20", (r[0],)).fetchall()
    except:
        nbCom = 0
        coms = []
    return {
        "id": r[0],
        "uid": (r[1][:8] if r[1] else "anon") if r[5] == 0 else "Anonyme",
        "userId": r[1],
        "salon": r[2] or "Discussion libre",
        "q": r[3] or "",
        "r": (r[4] or "")[:2000],
        "time": r[7] or "",
        "date": r[7] or "",
        "likes": r[6] or 0,
        "commentCount": nbCom,
        "commentaires": [{"uid": (c[0][:8] if c[0] else "anon"), "texte": c[1], "date": c[2]} for c in coms],
    }

@router.get("/api/community/feed")
def feed(page: int = 1, limit: int = 20, salon: str = ""):
    con = None
    try:
        if limit > 50:
            limit = 50
        if page < 1:
            page = 1
        offset = (page - 1) * limit
        con = get_con()
        _seed_astuces(con)
        if salon:
            rows = con.execute("SELECT id, userId, salon, question, reponse, anonyme, likes, date FROM communityPosts WHERE salon=? ORDER BY date DESC LIMIT ? OFFSET ?", (salon, limit, offset)).fetchall()
            total = con.execute("SELECT COUNT(*) FROM communityPosts WHERE salon=?", (salon,)).fetchone()[0]
        else:
            rows = con.execute("SELECT id, userId, salon, question, reponse, anonyme, likes, date FROM communityPosts ORDER BY date DESC LIMIT ? OFFSET ?", (limit, offset)).fetchall()
            total = con.execute("SELECT COUNT(*) FROM communityPosts").fetchone()[0]
        posts = [_format_post(r, con) for r in rows]
        return {"posts": posts, "page": page, "total": total, "totalPages": (total + limit - 1) // limit if limit else 1}
    except Exception as e:
        print(f"Feed fail: {e}")
        return {"posts": [], "page": page, "total": 0, "totalPages": 1}
    finally:
        if con:
            try:
                con.close()
            except:
                pass

@router.post("/api/community/post")
async def post(req: Request):
    con = None
    try:
        d = await req.json()
        q = str(d.get("q", d.get("question", "")) or "").strip()[:1000]
        r = str(d.get("r", d.get("reponse", "")) or "").strip()[:2000]
        uid = str(d.get("userId", d.get("user_id", "anon")) or "anon")[:50]
        salon = str(d.get("salon", "") or "").strip() or "Discussion libre"
        anonyme = 1 if d.get("anonyme", False) else 0
        if not q:
            return {"ok": False, "error": "Question obligatoire"}
        if not r:
            r = "En attente de reponse de la communaute."
        postId = uuid.uuid4().hex
        dateStr = datetime.now().strftime("%Y-%m-%d %H:%M")
        con = get_con()
        con.execute("INSERT INTO communityPosts VALUES (?,?,?,?,?,?,?,?)", (postId, uid, salon, q, r, anonyme, 0, dateStr))
        con.commit()
        return {"ok": True, "id": postId, "salon": salon}
    except Exception as e:
        return {"ok": False, "error": str(e)[:100]}
    finally:
        if con:
            try:
                con.close()
            except:
                pass

@router.get("/api/community/astuces")
def astuces():
    con = None
    try:
        con = get_con()
        _seed_astuces(con)
        r = [{"t": x[0], "c": x[1]} for x in con.execute("SELECT titre,contenu FROM astuces ORDER BY id ASC")]
        return r
    except Exception as e:
        print(f"Astuces fail: {e}")
        return []
    finally:
        if con:
            try:
                con.close()
            except:
                pass

@router.get("/api/community/top")
def top():
    con = None
    try:
        con = get_con()
        r = [{"uid": (x[0] or "anon")[:8], "count": x[1]} for x in con.execute("SELECT userId,COUNT(*) c FROM communityPosts GROUP BY userId ORDER BY c DESC LIMIT 10")]
        return r
    except Exception as e:
        print(f"Top fail: {e}")
        return []
    finally:
        if con:
            try:
                con.close()
            except:
                pass

@router.get("/api/community/salons")
def salons():
    con = None
    try:
        con = get_con()
        rows = con.execute("SELECT salon, COUNT(*) FROM communityPosts GROUP BY salon ORDER BY COUNT(*) DESC").fetchall()
        con.close()
        if rows:
            return {"salons": [{"nom": r[0], "count": r[1]} for r in rows]}
        return {"salons": []}
    except:
        return {"salons": []}

@router.post("/api/community/like")
async def like(req: Request):
    con = None
    try:
        d = await req.json()
        postId = str(d.get("id", d.get("postId", "")))
        uid = str(d.get("userId", d.get("user_id", "anon")))
        if not postId:
            return {"ok": False, "error": "Post manquant"}
        con = get_con()
        deja = con.execute("SELECT COUNT(*) FROM likesParPersonne WHERE postId=? AND userId=?", (postId, uid)).fetchone()[0]
        if deja > 0:
            con.execute("DELETE FROM likesParPersonne WHERE postId=? AND userId=?", (postId, uid))
            con.execute("UPDATE communityPosts SET likes=likes-1 WHERE id=? AND likes>0", (postId,))
            con.commit()
            r = con.execute("SELECT likes FROM communityPosts WHERE id=?", (postId,)).fetchone()
            return {"ok": True, "likes": r[0] if r else 0, "liked": False}
        con.execute("INSERT INTO likesParPersonne VALUES (?,?)", (postId, uid))
        con.execute("UPDATE communityPosts SET likes=likes+1 WHERE id=?", (postId,))
        con.commit()
        r = con.execute("SELECT likes FROM communityPosts WHERE id=?", (postId,)).fetchone()
        return {"ok": True, "likes": r[0] if r else 1, "liked": True}
    except Exception as e:
        return {"ok": False, "error": str(e)[:100]}
    finally:
        if con:
            try:
                con.close()
            except:
                pass

@router.post("/api/community/comment")
async def comment(req: Request):
    con = None
    try:
        d = await req.json()
        postId = str(d.get("postId", d.get("id", "")))
        texte = str(d.get("texte", d.get("commentaire", "")) or "").strip()[:1000]
        uid = str(d.get("userId", d.get("user_id", "anon")))
        if not postId or not texte:
            return {"ok": False, "error": "Commentaire manquant"}
        cid = uuid.uuid4().hex
        dateStr = datetime.now().strftime("%Y-%m-%d %H:%M")
        con = get_con()
        con.execute("INSERT INTO communityCommentaires VALUES (?,?,?,?,?)", (cid, postId, uid, texte, dateStr))
        con.commit()
        return {"ok": True, "id": cid}
    except Exception as e:
        return {"ok": False, "error": str(e)[:100]}
    finally:
        if con:
            try:
                con.close()
            except:
                pass

@router.get("/api/community/commentaires/{postId}")
def commentaires(postId: str):
    con = None
    try:
        con = get_con()
        rows = con.execute("SELECT userId, texte, date FROM communityCommentaires WHERE postId=? ORDER BY date ASC", (postId,)).fetchall()
        return {"commentaires": [{"uid": (r[0][:8] if r[0] else "anon"), "texte": r[1], "date": r[2]} for r in rows]}
    except:
        return {"commentaires": []}
    finally:
        if con:
            try:
                con.close()
            except:
                pass

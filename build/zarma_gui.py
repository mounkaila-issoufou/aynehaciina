#!/usr/bin/env python3
"""
Dictionnaire zarma — interface graphique (tkinter, rien à installer).
Lancer :  python build/zarma_gui.py   (utilise assets/data/zarma.db, ou zarma.db dans le dossier courant)
"""
import csv
import difflib
import io
import os
import re
import sqlite3
import tkinter as tk
import unicodedata
from datetime import date
from tkinter import filedialog, messagebox, simpledialog, ttk

# Dans le dépôt : utilise assets/data/zarma.db. Ailleurs : zarma.db à côté du lancement.
_BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "data", "zarma.db")
DB = _BASE if os.path.exists(_BASE) else "zarma.db"
db = sqlite3.connect(DB)
db.executescript("""
CREATE TABLE IF NOT EXISTS mots(id INTEGER PRIMARY KEY, mot TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS formes(norm TEXT PRIMARY KEY, forme TEXT NOT NULL, mot_id INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS sens(id INTEGER PRIMARY KEY, mot_id INTEGER NOT NULL, classe TEXT,
    definition TEXT NOT NULL, exemple TEXT, source TEXT, date TEXT);
""")
if "definition_zarma" not in [r[1] for r in db.execute("PRAGMA table_info(sens)")]:
    db.execute("ALTER TABLE sens ADD COLUMN definition_zarma TEXT")   # mise à jour auto
    db.commit()
if "exemple_zarma" not in [r[1] for r in db.execute("PRAGMA table_info(sens)")]:
    db.execute("ALTER TABLE sens ADD COLUMN exemple_zarma TEXT")
    db.execute("ALTER TABLE sens ADD COLUMN exemple_fr TEXT")
    for _id, _ex in db.execute(
            "SELECT id, exemple FROM sens WHERE exemple IS NOT NULL AND exemple<>''").fetchall():
        _z, _, _f = _ex.partition(" = ")          # ancien format : "zarma = français"
        db.execute("UPDATE sens SET exemple_zarma=?, exemple_fr=? WHERE id=?",
                   (_z.strip(), _f.strip(), _id))
    db.commit()


def norm(s):
    s = unicodedata.normalize("NFD", s.strip().lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def find_ids(q):
    return [r[0] for r in db.execute("SELECT mot_id FROM formes WHERE norm=?", (norm(q),))]


def similar(q, limit=5):
    n = norm(q)
    allf = {r[0]: r[1] for r in db.execute("SELECT norm, mot_id FROM formes")}
    out = []
    for c in difflib.get_close_matches(n, allf.keys(), n=limit, cutoff=0.75):
        if c != n and allf[c] not in out:
            out.append(allf[c])
    return out


def mot_nom(mid):
    return db.execute("SELECT mot FROM mots WHERE id=?", (mid,)).fetchone()[0]


def add_form(mid, forme):
    n = norm(forme)
    if n and not db.execute("SELECT 1 FROM formes WHERE norm=?", (n,)).fetchone():
        db.execute("INSERT INTO formes VALUES(?,?,?)", (n, forme, mid))
        db.commit()


def search_ids(q, in_defs):
    """ordre : exact, début, contient, définitions, mots proches"""
    if not q.strip():
        return [r[0] for r in db.execute("SELECT id FROM mots ORDER BY lower(mot)")]
    n = norm(q)
    res = []

    def push(rows):
        for (i,) in rows:
            if i not in res:
                res.append(i)

    push(db.execute("SELECT mot_id FROM formes WHERE norm=?", (n,)))
    push(db.execute("SELECT mot_id FROM formes WHERE norm LIKE ? ORDER BY norm", (n + "%",)))
    push(db.execute("SELECT mot_id FROM formes WHERE norm LIKE ? ORDER BY norm", ("%" + n + "%",)))
    if in_defs:
        like = f"%{q.lower()}%"
        push(db.execute("SELECT mot_id FROM sens WHERE lower(definition) LIKE ? "
                        "OR lower(definition_zarma) LIKE ? OR lower(exemple_zarma) LIKE ? "
                        "OR lower(exemple_fr) LIKE ?", (like, like, like, like)))
    if not res:
        push([(i,) for i in similar(q)])
    return res


# ---------------------------------------------------------------- statistiques de complétude
def _vide(col):
    """champ vide OU modèle inutile du type 'Exemple (Zarma) :'"""
    return f"(coalesce(trim({col}),'')='' OR {col} LIKE 'Exemple (%')"


# (clé, libellé, condition SQL vraie quand il MANQUE quelque chose sur le sens)
MANQUES_SENS = [
    ("def_fr", "Définition en français", _vide("definition")),
    ("classe", "Classe grammaticale", _vide("classe")),
    ("def_z", "Définition en zarma", _vide("definition_zarma")),
    ("ex_z", "Exemple en zarma", _vide("exemple_zarma")),
    ("ex_fr", "Traduction de l'exemple", f"NOT {_vide('exemple_zarma')} AND {_vide('exemple_fr')}"),
    ("source", "Source", _vide("source")),
]
# prêt à publier = définition française, classe, exemple et sa traduction renseignés
INCOMPLET = (f"{_vide('definition')} OR {_vide('classe')} OR {_vide('exemple_zarma')} "
             f"OR {_vide('exemple_fr')}")
LIBELLES = {k: l for k, l, _ in MANQUES_SENS}
LIBELLES.update({"interro": "Mots contenant « ? » (ɲ ou ŋ perdu)",
                 "a_completer": "Mots à compléter (classe, exemple ou traduction)",
                 "sans_sens": "Mots sans aucun sens"})


def mots_ids(cle):
    """ids des mots concernés par un manque"""
    if cle == "interro":
        sql = "SELECT id FROM mots WHERE mot LIKE '%?%'"
    elif cle == "a_completer":
        sql = f"SELECT DISTINCT mot_id FROM sens WHERE {INCOMPLET}"
    elif cle == "sans_sens":
        sql = "SELECT id FROM mots m WHERE NOT EXISTS (SELECT 1 FROM sens s WHERE s.mot_id=m.id)"
    else:
        cond = next(c for k, _, c in MANQUES_SENS if k == cle)
        sql = f"SELECT DISTINCT mot_id FROM sens WHERE {cond}"
    return [r[0] for r in db.execute(sql)]


def calculer_stats():
    q = lambda sql: db.execute(sql).fetchone()[0]
    nm, ns = q("SELECT count(*) FROM mots"), q("SELECT count(*) FROM sens")
    avec_ex = q(f"SELECT count(*) FROM sens WHERE NOT {_vide('exemple_zarma')}")
    rows = []
    for cle, lib, cond in MANQUES_SENS:
        manq = q(f"SELECT count(*) FROM sens WHERE {cond}")
        rows.append((cle, lib + (" (sens avec exemple)" if cle == "ex_fr" else ""),
                     manq, avec_ex if cle == "ex_fr" else ns))
    for cle in ("a_completer", "interro", "sans_sens"):
        rows.append((cle, LIBELLES[cle], len(mots_ids(cle)), nm))
    modeles = q("SELECT count(*) FROM sens WHERE exemple_zarma LIKE 'Exemple (%' "
                "OR exemple_fr LIKE 'Exemple (%'")
    return {"nm": nm, "ns": ns, "rows": rows, "modeles": modeles}


def nettoyer_modeles():
    """vide les faux exemples « Exemple (Zarma) : » (ils comptaient comme remplis)"""
    for col in ("exemple_zarma", "exemple_fr"):
        db.execute(f"UPDATE sens SET {col}='' WHERE {col} LIKE 'Exemple (%'")
    db.commit()


class StatsDialog(tk.Toplevel):
    """Tableau de bord : ce qui manque encore. 'Voir' filtre la liste principale."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Statistiques : ce qui manque")
        self.transient(parent)
        self.result = None
        self.body = ttk.Frame(self, padding=12)
        self.body.pack(fill="both", expand=True)
        self.build()
        self.bind("<Escape>", lambda e: self.destroy())
        self.grab_set()
        self.wait_window(self)

    def build(self):
        for w in self.body.winfo_children():
            w.destroy()
        st = calculer_stats()
        ttk.Label(self.body, text=f"{st['nm']} mots · {st['ns']} sens",
                  font=("TkDefaultFont", 13, "bold")).grid(row=0, column=0, columnspan=5,
                                                          sticky="w", pady=(0, 8))
        for c, t in enumerate(("", "Manquants", "Avancement", "", "")):
            ttk.Label(self.body, text=t, foreground="#666666").grid(row=1, column=c, sticky="w", padx=6)
        for r, (cle, lib, manq, tot) in enumerate(st["rows"], 2):
            pct = 100.0 if tot == 0 else 100.0 * (tot - manq) / tot
            ttk.Label(self.body, text=lib).grid(row=r, column=0, sticky="w", padx=6, pady=3)
            ttk.Label(self.body, text=f"{manq} / {tot}").grid(row=r, column=1, sticky="w", padx=6)
            ttk.Progressbar(self.body, length=200, maximum=100, value=pct).grid(row=r, column=2, padx=6)
            ttk.Label(self.body, text=f"{pct:.0f} %", width=5).grid(row=r, column=3, sticky="e")
            b = ttk.Button(self.body, text="Voir les mots", command=lambda k=cle: self.choisir(k))
            b.grid(row=r, column=4, padx=6)
            if manq == 0:
                b.state(["disabled"])
        n = len(st["rows"]) + 2
        if st["modeles"]:
            ttk.Label(self.body, foreground="#b45309", wraplength=560,
                      text=f"{st['modeles']} sens contiennent un faux exemple « Exemple (Zarma) : ». "
                           "Ils sont comptés comme vides ci-dessus ; les effacer nettoie la base.").grid(
                row=n, column=0, columnspan=5, sticky="w", padx=6, pady=(10, 2))
            ttk.Button(self.body, text="Effacer ces modèles vides", command=self.nettoyer).grid(
                row=n + 1, column=0, columnspan=5, sticky="w", padx=6)

    def choisir(self, cle):
        self.result = cle
        self.destroy()

    def nettoyer(self):
        if messagebox.askyesno("Confirmer", "Effacer les faux exemples « Exemple (…) : » ?\n\n"
                                            "Pensez à avoir copié zarma.db avant.", parent=self):
            nettoyer_modeles()
            self.build()


# ---------------------------------------------------------------- import en masse
def parse_lines(text):
    """lignes 'mot<TAB>définition' (ou mot + 2 espaces + définition)"""
    rows, bad = [], 0
    for line in text.replace("\u00a0", " ").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = re.split(r"\t+|\s{2,}", line, maxsplit=1)
        if len(parts) < 2 or not parts[0].strip() or not parts[1].strip():
            bad += 1
            continue
        rows.append((parts[0].strip(), parts[1].strip()))
    return rows, bad


def import_rows(rows, source):
    """'Abada / Habada' ou 'Afo, Fo' : 1er = mot, les autres = variantes.
    Même mot sur plusieurs lignes = plusieurs sens. Définition identique = ignorée."""
    st = {"new": 0, "sens": 0, "dup": 0, "var_conflict": 0}
    today = date.today().isoformat()
    for head, de in rows:
        forms = [x.strip() for x in re.split(r"\s*[/,]\s*", head) if x.strip()]
        if not forms:
            continue
        ids = find_ids(forms[0])
        if ids:
            mid = ids[0]
        else:
            mid = db.execute("INSERT INTO mots(mot) VALUES(?)", (forms[0],)).lastrowid
            db.execute("INSERT INTO formes VALUES(?,?,?)", (norm(forms[0]), forms[0], mid))
            st["new"] += 1
        for v in forms[1:]:
            row = db.execute("SELECT mot_id FROM formes WHERE norm=?", (norm(v),)).fetchone()
            if row is None:
                db.execute("INSERT INTO formes VALUES(?,?,?)", (norm(v), v, mid))
            elif row[0] != mid:
                st["var_conflict"] += 1       # cette forme appartient déjà à un autre mot
        if db.execute("SELECT 1 FROM sens WHERE mot_id=? AND lower(definition)=?",
                      (mid, de.lower())).fetchone():
            st["dup"] += 1
        else:
            db.execute("INSERT INTO sens(mot_id,definition,source,date) VALUES(?,?,?,?)",
                       (mid, de, source, today))
            st["sens"] += 1
    db.commit()
    return st


def is_structured(text):
    first = text.lstrip("\ufeff").lstrip().split("\n", 1)[0].lower()
    return "mot" in first and ("definition_fr" in first or "definition" in first)


def parse_csv(text):
    """CSV avec en-tête : mot, variantes, classe, definition_fr, definition_zarma,
    exemple_zarma, exemple_fr, source  (le format de l'export)"""
    text = text.lstrip("\ufeff")
    first = text.split("\n", 1)[0]
    delim = ";" if first.count(";") > first.count(",") else ","
    rows = []
    for r in csv.DictReader(io.StringIO(text), delimiter=delim):
        r = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if k}
        r["definition_fr"] = r.get("definition_fr") or r.get("definition", "")
        if r.get("mot") and r["definition_fr"]:
            rows.append(r)
    return rows


def import_structured(rows, default_source):
    """Fusionne sans doublon : mot déjà présent -> sens ajouté ; même définition ->
    ignorée (mais ses champs vides sont complétés) ; même définition avec un autre
    exemple -> nouveau sens, pour ne perdre aucun exemple."""
    st = {"new": 0, "sens": 0, "dup": 0, "filled": 0, "var_conflict": 0}
    today = date.today().isoformat()
    for r in rows:
        mot = r["mot"]
        ids = find_ids(mot)
        if ids:
            mid = ids[0]
        else:
            mid = db.execute("INSERT INTO mots(mot) VALUES(?)", (mot,)).lastrowid
            db.execute("INSERT INTO formes VALUES(?,?,?)", (norm(mot), mot, mid))
            st["new"] += 1
        for v in (x.strip() for x in re.split(r"\s*[,;/]\s*", r.get("variantes", ""))):
            if not v:
                continue
            row = db.execute("SELECT mot_id FROM formes WHERE norm=?", (norm(v),)).fetchone()
            if row is None:
                db.execute("INSERT INTO formes VALUES(?,?,?)", (norm(v), v, mid))
            elif row[0] != mid:
                st["var_conflict"] += 1
        de = r["definition_fr"]
        dz, cl = r.get("definition_zarma", ""), r.get("classe", "")
        exz, exf = r.get("exemple_zarma", ""), r.get("exemple_fr", "")
        so = r.get("source") or default_source
        match = None
        for row in db.execute("SELECT id, classe, definition_zarma, exemple_zarma, exemple_fr "
                              "FROM sens WHERE mot_id=? AND lower(definition)=?",
                              (mid, de.lower())).fetchall():
            if not exz or not (row[3] or "") or norm(exz) == norm(row[3]):
                match = row
                break
        if match:
            sid, cl0, dz0, exz0, exf0 = match
            sets, vals = [], []
            if cl and not cl0:
                sets.append("classe=?"); vals.append(cl)
            if dz and not dz0:
                sets.append("definition_zarma=?"); vals.append(dz)
            if exz and not (exz0 or ""):
                sets += ["exemple_zarma=?", "exemple_fr=?"]; vals += [exz, exf]
            if sets:
                db.execute(f"UPDATE sens SET {', '.join(sets)} WHERE id=?", vals + [sid])
                st["filled"] += 1
            else:
                st["dup"] += 1
        else:
            db.execute("INSERT INTO sens(mot_id,classe,definition,definition_zarma,"
                       "exemple_zarma,exemple_fr,source,date) VALUES(?,?,?,?,?,?,?,?)",
                       (mid, cl, de, dz, exz, exf, so, today))
            st["sens"] += 1
    db.commit()
    return st


class ImportDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Importer une liste de mots")
        self.geometry("740x540")
        self.transient(parent)
        self.result = None
        ttk.Label(self, text="Collez votre liste : un mot par ligne, puis une tabulation "
                             "(ou 2 espaces), puis la définition.").pack(anchor="w", padx=8, pady=(8, 2))
        self.box = tk.Text(self, wrap="none", height=18, font=("TkDefaultFont", 11))
        self.box.pack(fill="both", expand=True, padx=8)
        row = ttk.Frame(self)
        row.pack(fill="x", padx=8, pady=6)
        ttk.Label(row, text="Source :").pack(side="left")
        self.src = ttk.Entry(row, width=30)
        self.src.pack(side="left", padx=6)
        self.lower = tk.BooleanVar(value=True)
        ttk.Checkbutton(row, text="mots en minuscules", variable=self.lower).pack(side="left", padx=6)
        ttk.Button(row, text="Ouvrir un fichier…", command=self.load).pack(side="right")
        bar = ttk.Frame(self)
        bar.pack(pady=6)
        ttk.Button(bar, text="Importer", command=self.go).pack(side="left", padx=4)
        ttk.Button(bar, text="Annuler", command=self.destroy).pack(side="left", padx=4)
        self.box.focus()
        self.grab_set()
        self.wait_window(self)

    def load(self):
        f = filedialog.askopenfilename(filetypes=[("Texte / CSV", "*.txt *.csv *.tsv"), ("Tous", "*.*")])
        if not f:
            return
        raw = open(f, "rb").read()
        try:
            txt = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            txt = raw.decode("cp1252", errors="replace")
        self.box.delete("1.0", "end")
        self.box.insert("1.0", txt)

    def go(self):
        text = self.box.get("1.0", "end")
        if is_structured(text):
            rows = parse_csv(text)
            if not rows:
                messagebox.showinfo("Rien à importer", "Aucune ligne exploitable dans ce CSV.")
                return
            self.result = ("csv", rows, 0, self.src.get().strip())
            self.destroy()
            return
        rows, bad = parse_lines(text)
        if not rows:
            messagebox.showinfo("Rien à importer", "Aucune ligne exploitable (mot + définition).")
            return
        if self.lower.get():
            rows = [(h.lower(), d) for h, d in rows]
        self.result = ("txt", rows, bad, self.src.get().strip())
        self.destroy()


# ---------------------------------------------------------------- formulaire
class Form(tk.Toplevel):
    def __init__(self, parent, title, fields, deletable=False):
        super().__init__(parent)
        self.title(title)
        self.result = None
        self.widgets = {}
        self.transient(parent)
        for r, (key, label, default, h) in enumerate(fields):
            ttk.Label(self, text=label).grid(row=r, column=0, sticky="ne", padx=8, pady=4)
            if h > 1:
                w = tk.Text(self, width=52, height=h, wrap="word", font=("TkDefaultFont", 11))
                w.insert("1.0", default)
                w.bind("<Tab>", lambda e: (e.widget.tk_focusNext().focus(), "break")[1])
            else:
                w = ttk.Entry(self, width=58)
                w.insert(0, default)
            w.grid(row=r, column=1, padx=8, pady=4)
            self.widgets[key] = w
        bar = ttk.Frame(self)
        bar.grid(row=len(fields), column=0, columnspan=2, pady=8)
        ttk.Button(bar, text="Enregistrer", command=self.ok).pack(side="left", padx=4)
        ttk.Button(bar, text="Annuler", command=self.destroy).pack(side="left", padx=4)
        if deletable:
            ttk.Button(bar, text="Supprimer ce sens", command=self.delete).pack(side="left", padx=4)
        self.bind("<Escape>", lambda e: self.destroy())
        next(iter(self.widgets.values())).focus()
        self.grab_set()
        self.wait_window(self)

    def ok(self):
        out = {}
        for k, w in self.widgets.items():
            out[k] = (w.get("1.0", "end") if isinstance(w, tk.Text) else w.get()).strip()
        self.result = out
        self.destroy()

    def delete(self):
        self.result = "DELETE"
        self.destroy()


SENS_FIELDS = lambda d=("", "", "", "", "", ""): [
    ("definition", "Définition (français)", d[0], 3),
    ("definition_zarma", "Définition (zarma)", d[1], 3),
    ("classe", "Classe (n, v, adj…)", d[2], 1),
    ("exemple_zarma", "Exemple (zarma)", d[3], 2),
    ("exemple_fr", "Exemple (français)", d[4], 2),
    ("source", "Source (audio, texte…)", d[5], 1),
]


# ---------------------------------------------------------------- application
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dictionnaire zarma")
        self.geometry("900x560")
        self.ids = []
        self.current = None
        self.last_source = ""
        self.filtre = None          # clé d'un manque (voir Statistiques)

        top = ttk.Frame(self)
        top.pack(fill="x", padx=8, pady=8)
        ttk.Label(top, text="Chercher :").pack(side="left")
        self.q = tk.StringVar()
        self.q.trace_add("write", lambda *a: self.refresh())
        self.entry = ttk.Entry(top, textvariable=self.q, font=("TkDefaultFont", 13))
        self.entry.pack(side="left", fill="x", expand=True, padx=6)
        self.in_defs = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="aussi dans les définitions", variable=self.in_defs,
                        command=self.refresh).pack(side="left")
        ttk.Button(top, text="+ Nouveau mot", command=self.new_word).pack(side="left", padx=6)
        ttk.Button(top, text="Statistiques", command=self.stats).pack(side="left")
        self.lbl_filtre = ttk.Label(top, text="", foreground="#b45309")
        self.btn_filtre = ttk.Button(top, text="Retirer le filtre", command=self.retirer_filtre)

        body = ttk.PanedWindow(self, orient="horizontal")
        body.pack(fill="both", expand=True, padx=8)
        left = ttk.Frame(body)
        self.lb = tk.Listbox(left, width=28, font=("TkDefaultFont", 12), exportselection=False)
        sb = ttk.Scrollbar(left, command=self.lb.yview)
        self.lb.config(yscrollcommand=sb.set)
        self.lb.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        self.lb.bind("<<ListboxSelect>>", self.on_select)
        body.add(left, weight=1)

        self.txt = tk.Text(body, wrap="word", state="disabled", font=("TkDefaultFont", 12),
                           padx=10, pady=8)
        self.txt.tag_config("mot", font=("TkDefaultFont", 18, "bold"))
        self.txt.tag_config("var", foreground="#666666")
        self.txt.tag_config("cl", foreground="#1a6fb5", font=("TkDefaultFont", 11, "italic"))
        self.txt.tag_config("dz", foreground="#2e7d32", lmargin1=24, lmargin2=24)
        self.txt.tag_config("ex", foreground="#444444", lmargin1=24, lmargin2=24)
        self.txt.tag_config("src", foreground="#888888", lmargin1=24, lmargin2=24,
                            font=("TkDefaultFont", 10))
        body.add(self.txt, weight=3)

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=8, pady=8)
        for label, cmd in [("Modifier le mot", self.rename_word),
                           ("Ajouter un sens", self.add_sense),
                           ("Modifier / supprimer un sens", self.edit_sense),
                           ("Ajouter une variante", self.add_variant),
                           ("Supprimer le mot", self.delete_word),
                           ("Importer en masse", self.bulk_import),
                           ("Exporter CSV", self.export)]:
            ttk.Button(bar, text=label, command=cmd).pack(side="left", padx=3)
        self.status = ttk.Label(bar, text="")
        self.status.pack(side="right")

        self.bind("<Control-n>", lambda e: self.new_word())
        self.entry.bind("<Return>", lambda e: self.select_first())
        self.entry.focus()
        self.refresh()

    # ----- liste / affichage
    def refresh(self):
        self.ids = search_ids(self.q.get(), self.in_defs.get())
        if self.filtre:
            garde = set(mots_ids(self.filtre))
            self.ids = [i for i in self.ids if i in garde]
        self.lb.delete(0, "end")
        for i in self.ids:
            self.lb.insert("end", mot_nom(i))
        nm = db.execute("SELECT count(*) FROM mots").fetchone()[0]
        ns = db.execute("SELECT count(*) FROM sens").fetchone()[0]
        self.status.config(text=f"{nm} mots · {ns} sens · {len(self.ids)} affichés")
        if self.filtre:
            self.lbl_filtre.config(text=f"Filtre : {LIBELLES[self.filtre]}")
            self.lbl_filtre.pack(side="left", padx=(10, 4))
            self.btn_filtre.pack(side="left")
        else:
            self.lbl_filtre.pack_forget()
            self.btn_filtre.pack_forget()
        if self.current in self.ids:
            self.lb.selection_set(self.ids.index(self.current))
        elif self.ids and self.q.get().strip():
            self.show(self.ids[0])
        else:
            self.show(None)

    def select_first(self):
        if self.ids:
            self.lb.selection_clear(0, "end")
            self.lb.selection_set(0)
            self.show(self.ids[0])

    def on_select(self, _):
        s = self.lb.curselection()
        if s:
            self.show(self.ids[s[0]])

    def show(self, mid):
        self.current = mid
        self.txt.config(state="normal")
        self.txt.delete("1.0", "end")
        if mid is None:
            self.txt.insert("end", "Tapez un mot pour le chercher,\nou cliquez sur « + Nouveau mot ».")
        else:
            self.txt.insert("end", mot_nom(mid) + "\n", "mot")
            var = [r[0] for r in db.execute(
                "SELECT forme FROM formes WHERE mot_id=? AND forme<>?", (mid, mot_nom(mid)))]
            if var:
                self.txt.insert("end", "variantes : " + ", ".join(var) + "\n", "var")
            self.txt.insert("end", "\n")
            rows = db.execute("SELECT classe, definition, definition_zarma, exemple_zarma, "
                              "exemple_fr, source FROM sens "
                              "WHERE mot_id=? ORDER BY id", (mid,)).fetchall()
            for i, (cl, de, dz, exz, exf, so) in enumerate(rows, 1):
                self.txt.insert("end", f"{i}. ")
                if cl:
                    self.txt.insert("end", f"({cl}) ", "cl")
                self.txt.insert("end", de + "\n")
                if dz:
                    self.txt.insert("end", "zarma : " + dz + "\n", "dz")
                if exz:
                    self.txt.insert("end", "ex (zarma) : " + exz + "\n", "ex")
                if exf:
                    self.txt.insert("end", "ex (fr) : " + exf + "\n", "ex")
                if so:
                    self.txt.insert("end", "source : " + so + "\n", "src")
                self.txt.insert("end", "\n")
        self.txt.config(state="disabled")

    # ----- actions
    def save_sense(self, mid, r):
        if not r["definition"]:
            return False
        if db.execute("SELECT 1 FROM sens WHERE mot_id=? AND lower(definition)=?",
                      (mid, r["definition"].lower())).fetchone():
            messagebox.showinfo("Doublon", "Cette définition existe déjà pour ce mot.")
            return False
        self.last_source = r["source"]
        db.execute("INSERT INTO sens(mot_id,classe,definition,definition_zarma,exemple_zarma,"
                   "exemple_fr,source,date) VALUES(?,?,?,?,?,?,?,?)",
                   (mid, r["classe"], r["definition"], r["definition_zarma"],
                    r["exemple_zarma"], r["exemple_fr"], r["source"],
                    date.today().isoformat()))
        db.commit()
        return True

    def new_word(self):
        mot = simpledialog.askstring("Nouveau mot", "Mot zarma :", parent=self)
        if not mot or not mot.strip():
            return
        mot = mot.strip()
        ex = find_ids(mot)
        if ex:
            self.current = ex[0]
            self.q.set("")
            self.refresh()
            if messagebox.askyesno("Déjà présent",
                                   f"« {mot} » existe déjà.\nAjouter un nouveau sens à ce mot ?"):
                self.add_sense()
            return
        close = similar(mot)
        if close:
            noms = ", ".join(mot_nom(i) for i in close)
            rep = messagebox.askyesnocancel(
                "Mot proche",
                f"Mots proches déjà présents : {noms}\n\n"
                f"« {mot} » est-il une VARIANTE de « {mot_nom(close[0])} » ?\n\n"
                "Oui = variante · Non = mot nouveau · Annuler = abandonner")
            if rep is None:
                return
            if rep:
                add_form(close[0], mot)
                self.current = close[0]
                self.q.set("")
                self.refresh()
                return
        r = Form(self, f"Nouveau mot : {mot}",
                 [("variantes", "Variantes (séparées par ,)", "", 1)]
                 + SENS_FIELDS(("", "", "", "", "", self.last_source))).result
        if not r or r == "DELETE" or not r["definition"]:
            return
        mid = db.execute("INSERT INTO mots(mot) VALUES(?)", (mot,)).lastrowid
        add_form(mid, mot)
        for v in filter(None, (x.strip() for x in r["variantes"].split(","))):
            if not find_ids(v):
                add_form(mid, v)
        self.save_sense(mid, r)
        self.current = mid
        self.q.set("")
        self.refresh()

    def stats(self):
        cle = StatsDialog(self).result
        if cle:
            self.filtre = cle
            self.current = None
            self.q.set("")
            self.refresh()
            self.select_first()

    def retirer_filtre(self):
        self.filtre = None
        self.refresh()

    def need_word(self):
        if self.current is None:
            messagebox.showinfo("Aucun mot", "Sélectionnez d'abord un mot.")
            return False
        return True

    def add_sense(self):
        if not self.need_word():
            return
        r = Form(self, f"Nouveau sens : {mot_nom(self.current)}",
                 SENS_FIELDS(("", "", "", "", "", self.last_source))).result
        if r and r != "DELETE" and self.save_sense(self.current, r):
            self.refresh()
            self.show(self.current)

    def edit_sense(self):
        if not self.need_word():
            return
        rows = db.execute("SELECT id, definition, definition_zarma, classe, exemple_zarma, "
                          "exemple_fr, source FROM sens "
                          "WHERE mot_id=? ORDER BY id", (self.current,)).fetchall()
        if not rows:
            return
        n = 1
        if len(rows) > 1:
            n = simpledialog.askinteger("Quel sens ?", f"Numéro du sens (1 à {len(rows)}) :",
                                        minvalue=1, maxvalue=len(rows), parent=self)
            if not n:
                return
        sid, de, dz, cl, exz, exf, so = rows[n - 1]
        r = Form(self, "Modifier le sens",
                 SENS_FIELDS((de, dz or "", cl or "", exz or "", exf or "", so or "")),
                 deletable=True).result
        if r == "DELETE":
            if messagebox.askyesno("Confirmer", "Supprimer ce sens ?"):
                db.execute("DELETE FROM sens WHERE id=?", (sid,))
        elif r and r["definition"]:
            db.execute("UPDATE sens SET definition=?, definition_zarma=?, classe=?, exemple_zarma=?, "
                       "exemple_fr=?, source=? WHERE id=?",
                       (r["definition"], r["definition_zarma"], r["classe"],
                        r["exemple_zarma"], r["exemple_fr"], r["source"], sid))
        db.commit()
        self.show(self.current)

    def rename_word(self):
        if not self.need_word():
            return
        mid = self.current
        old = mot_nom(mid)
        new = simpledialog.askstring("Modifier le mot", "Nouvelle graphie du mot :",
                                     initialvalue=old, parent=self)
        if not new or not new.strip() or new.strip() == old:
            return
        new = new.strip()
        autre = [i for i in find_ids(new) if i != mid]
        if autre:
            messagebox.showwarning(
                "Mot déjà existant",
                f"« {new} » existe déjà dans le dictionnaire (fiche « {mot_nom(autre[0])} »).\n"
                "Modification annulée pour éviter un doublon.")
            return
        keep = False
        if norm(new) != norm(old):
            keep = messagebox.askyesno(
                "Ancienne graphie",
                f"Garder « {old} » comme variante de « {new} » ?\n\n"
                "Oui = on pourra toujours retrouver le mot en tapant l'ancienne graphie.\n"
                "Non = l'ancienne graphie disparaît.")
        db.execute("UPDATE mots SET mot=? WHERE id=?", (new, mid))
        if norm(new) == norm(old):      # seulement majuscules/accents : on met à jour la forme
            db.execute("UPDATE formes SET forme=? WHERE norm=?", (new, norm(new)))
        else:
            db.execute("INSERT OR IGNORE INTO formes VALUES(?,?,?)", (norm(new), new, mid))
            if not keep:
                db.execute("DELETE FROM formes WHERE norm=? AND mot_id=?", (norm(old), mid))
        db.commit()
        self.q.set("")
        self.refresh()
        self.show(mid)

    def add_variant(self):
        if not self.need_word():
            return
        v = simpledialog.askstring("Variante", "Autre orthographe :", parent=self)
        if v and v.strip():
            if find_ids(v):
                messagebox.showinfo("Déjà existante", "Cette forme existe déjà dans le dictionnaire.")
            else:
                add_form(self.current, v.strip())
                self.show(self.current)

    def delete_word(self):
        if not self.need_word():
            return
        if messagebox.askyesno("Confirmer", f"Supprimer « {mot_nom(self.current)} » "
                                            "et tous ses sens ?"):
            for t, c in (("sens", "mot_id"), ("formes", "mot_id"), ("mots", "id")):
                db.execute(f"DELETE FROM {t} WHERE {c}=?", (self.current,))
            db.commit()
            self.current = None
            self.refresh()

    def bulk_import(self):
        r = ImportDialog(self).result
        if not r:
            return
        kind, rows, bad, source = r
        if not messagebox.askyesno("Confirmer l'import",
                                   f"{len(rows)} lignes prêtes à importer"
                                   + (f" ({bad} illisibles ignorées)" if bad else "")
                                   + ".\n\nPensez à avoir copié zarma.db avant.\nContinuer ?"):
            return
        st = (import_structured if kind == "csv" else import_rows)(rows, source or "import en masse")
        self.q.set("")
        self.current = None
        self.refresh()
        msg = (f"Nouveaux mots : {st['new']}\n"
               f"Sens ajoutés : {st['sens']}\n"
               f"Définitions déjà présentes (ignorées) : {st['dup']}")
        if st.get("filled"):
            msg += f"\nFiches existantes complétées (exemples…) : {st['filled']}"
        if st["var_conflict"]:
            msg += f"\nVariantes déjà utilisées par un autre mot (ignorées) : {st['var_conflict']}"
        if bad:
            msg += f"\nLignes illisibles : {bad}"
        messagebox.showinfo("Import terminé", msg)

    def export(self):
        f = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="zarma_export.csv",
                                         filetypes=[("CSV", "*.csv")])
        if not f:
            return
        rows = db.execute("""
            SELECT m.mot,
                   (SELECT group_concat(forme, ', ') FROM formes f
                    WHERE f.mot_id=m.id AND f.forme<>m.mot),
                   s.classe, s.definition, s.definition_zarma, s.exemple_zarma, s.exemple_fr, s.source, s.date
            FROM mots m LEFT JOIN sens s ON s.mot_id=m.id
            ORDER BY lower(m.mot), s.id""").fetchall()
        with open(f, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["mot", "variantes", "classe", "definition_fr", "definition_zarma", "exemple_zarma", "exemple_fr", "source", "date"])
            w.writerows(rows)
        messagebox.showinfo("Export", f"{len(rows)} lignes exportées.")


if __name__ == "__main__":
    App().mainloop()
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import sqlite3
from datetime import datetime
import csv, io

app = Flask(__name__)
CORS(app)

DB = "gomotorista.db"

def conectar():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def criar_tabela():
    conn = conectar()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS extrato (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT,
            valor REAL,
            categoria TEXT,
            data TEXT
        )
    """)
    conn.commit()
    conn.close()

criar_tabela()

@app.route("/ganho", methods=["POST"])
def ganho():
    data = request.get_json()
    if not data or "valor" not in data:
        return jsonify({"erro": "Valor não enviado"}), 400

    valor = float(data["valor"])
    conn = conectar()
    conn.execute(
        "INSERT INTO extrato VALUES (NULL, ?, ?, ?, ?)",
        ("Ganho", valor, "", datetime.now().strftime("%d/%m/%Y %H:%M"))
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route("/gasto", methods=["POST"])
def gasto():
    data = request.get_json()
    if not data or "valor" not in data or "categoria" not in data:
        return jsonify({"erro": "Dados incompletos"}), 400

    valor = float(data["valor"])
    categoria = data["categoria"]

    conn = conectar()
    conn.execute(
        "INSERT INTO extrato VALUES (NULL, ?, ?, ?, ?)",
        ("Gasto", valor, categoria, datetime.now().strftime("%d/%m/%Y %H:%M"))
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route("/resumo")
def resumo():
    mes = request.args.get("mes")
    ano = request.args.get("ano")

    filtro = ""
    params = []

    if mes and ano:
        filtro = "AND substr(data,4,2)=? AND substr(data,7,4)=?"
        params = [mes, ano]

    conn = conectar()
    cur = conn.cursor()

    cur.execute(f"SELECT SUM(valor) FROM extrato WHERE tipo='Ganho' {filtro}", params)
    ganhos = cur.fetchone()[0] or 0

    cur.execute(f"SELECT SUM(valor) FROM extrato WHERE tipo='Gasto' {filtro}", params)
    gastos = cur.fetchone()[0] or 0

    conn.close()
    return jsonify({
        "ganhos": ganhos,
        "gastos": gastos,
        "lucro": ganhos - gastos
    })

@app.route("/extrato")
def extrato():
    mes = request.args.get("mes")
    ano = request.args.get("ano")

    conn = conectar()
    cur = conn.cursor()

    if mes and ano:
        cur.execute("""
            SELECT * FROM extrato
            WHERE substr(data,4,2)=? AND substr(data,7,4)=?
            ORDER BY id DESC
        """, (mes, ano))
    else:
        cur.execute("SELECT * FROM extrato ORDER BY id DESC")

    dados = [dict(row) for row in cur.fetchall()]
    conn.close()
    return jsonify(dados)

@app.route("/extrato/<int:id>", methods=["DELETE"])
def excluir(id):
    conn = conectar()
    conn.execute("DELETE FROM extrato WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route("/exportar/csv")
def exportar():
    conn = conectar()
    cur = conn.cursor()
    cur.execute("SELECT * FROM extrato ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["Data", "Tipo", "Categoria", "Valor"])

    for r in rows:
        writer.writerow([r["data"], r["tipo"], r["categoria"], f"{r['valor']:.2f}"])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=extrato_gomotorista.csv"}
    )

if __name__ == "__main__":
    app.run(debug=True)

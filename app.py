from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from db import conectar, criar_tabelas
from gestao import (
    listar_funcionarios, adicionar_funcionario, editar_funcionario, excluir_funcionario,
    listar_fornecedores, adicionar_fornecedor, editar_fornecedor, excluir_fornecedor,
    listar_produtos, adicionar_produto, editar_produto, excluir_produto
)

# Pequeno loader para ler variáveis do arquivo senha.env
def _load_env(path="senha.env"):
    env = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"): 
                    continue
                if "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip()
    except FileNotFoundError:
        pass
    return env

_env = _load_env()

app = Flask(__name__, template_folder='.', static_folder='static')
app.secret_key = _env.get("SECRET_KEY", "minha_chave_super_secreta")

criar_tabelas()

# ================= LOGIN =================
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        senha = request.form.get("senha")
        conn = conectar()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuarios WHERE email=%s AND senha=%s", (email, senha))
        usuario = cursor.fetchone()
        cursor.close()
        conn.close()

        if usuario:
            session["usuario"] = usuario["email"]
            return redirect(url_for("dashboard"))
        else:
            flash("Email ou senha incorretos!", "erro")
            return redirect(url_for("login"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    flash("Logout realizado com sucesso!", "sucesso")
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", usuario=session.get("usuario"))

# ================= Cadastro de Usuário =================
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form.get("nome")
        email = request.form.get("email")
        senha = request.form.get("senha")
        conn = conectar()
        try:
            # Verifica se já existe usuário com este e-mail
            check = conn.cursor(dictionary=True)
            check.execute("SELECT id FROM usuarios WHERE email=%s", (email,))
            existente = check.fetchone()
            check.close()
            if existente:
                flash("Este e-mail já está cadastrado. Use outro ou faça login.", "erro")
                return redirect(url_for("cadastro"))

            cur = conn.cursor()
            try:
                cur.execute(
                    "INSERT INTO usuarios (nome, email, senha) VALUES (%s, %s, %s)",
                    (nome, email, senha)
                )
                conn.commit()
                flash("Usuário cadastrado com sucesso! Faça login.", "sucesso")
                return redirect(url_for("login"))
            except mysql.connector.errors.IntegrityError:
                # Caso a condição de corrida aconteça, trata a duplicidade
                flash("Este e-mail já está cadastrado. Use outro ou faça login.", "erro")
                return redirect(url_for("cadastro"))
            finally:
                cur.close()
        finally:
            conn.close()
    return render_template("cadastro.html")

# ================= FUNCIONÁRIOS =================
@app.route("/funcionarios")
def funcionarios():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return render_template("funcionarios.html", funcionarios=listar_funcionarios())

@app.route("/funcionarios/add", methods=["POST"])
def add_funcionario():
    nome = request.form["nome"]
    cargo = request.form["cargo"]
    salario = request.form["salario"]
    turno = request.form["turno"]
    adicionar_funcionario(nome, cargo, salario, turno)
    return redirect(url_for("funcionarios"))

@app.route("/funcionarios/del/<int:id>")
def del_funcionario(id):
    excluir_funcionario(id)
    return redirect(url_for("funcionarios"))

# ================= FORNECEDORES =================
@app.route("/fornecedores")
def fornecedores():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return render_template("fornecedores.html", fornecedores=listar_fornecedores())

@app.route("/fornecedores/add", methods=["POST"])
def add_fornecedor():
    nome = request.form["nome"]
    produto_fornecido = request.form["produto_fornecido"]
    valor_pago = request.form["valor_pago"]
    data_pagamento = request.form["data_pagamento"]
    adicionar_fornecedor(nome, produto_fornecido, valor_pago, data_pagamento)
    return redirect(url_for("fornecedores"))

@app.route("/fornecedores/del/<int:id>")
def del_fornecedor(id):
    excluir_fornecedor(id)
    return redirect(url_for("fornecedores"))

# ================= PRODUTOS =================
@app.route("/produtos")
def produtos():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return render_template("produtos.html", produtos=listar_produtos())

@app.route("/produtos/add", methods=["POST"])
def add_produto():
    nome = request.form["nome"]
    quantidade = request.form["quantidade"]
    preco = request.form["preco"]
    adicionar_produto(nome, quantidade, preco)
    return redirect(url_for("produtos"))

@app.route("/produtos/del/<int:id>")
def del_produto(id):
    excluir_produto(id)
    return redirect(url_for("produtos"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

# BORA+ — Segurança da Informação

Projeto acadêmico em Python e Flask com recursos de segurança, criptografia, autenticação administrativa, TLS e persistência SQLite.

## Como executar localmente

Requisitos: Python 3 e pip. Execute os comandos na raiz do projeto.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python generate_keys.py
```

Copie os três valores gerados para os respectivos campos do arquivo `.env`. Não publique esses valores.

```powershell
python generate_certificate.py
```

Informe `127.0.0.1` quando solicitado. Depois execute:

```powershell
python server.py
```

Acesse https://127.0.0.1:8443. O certificado local é autoassinado; o navegador poderá emitir um aviso. Use apenas no ambiente local de demonstração. Para entrar na área administrativa, utilize o valor de `ADMIN_TOKEN` configurado no `.env`.

O banco é inicializado pelo servidor. As chaves, certificados, banco original e logs não são distribuídos. Para executar o cliente em outro computador, ajuste `SERVER_URL` em `client.py` e gere o certificado para o endereço correspondente.

## Publicação

O repositório contém o código-fonte. GitHub Pages não executa o servidor Flask.

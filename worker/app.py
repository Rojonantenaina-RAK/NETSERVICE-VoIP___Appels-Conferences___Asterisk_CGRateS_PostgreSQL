import os, socket, threading, urllib.parse, sys
import psycopg2

RATE = int(os.getenv("RATE_AR_SEC", "2"))
DB = dict(
    host=os.getenv("DB_HOST","db"),
    dbname=os.getenv("DB_NAME","voip"),
    user=os.getenv("DB_USER","voip"),
    password=os.getenv("DB_PASS","voip"),
)

def pg_conn():
    return psycopg2.connect(**DB)

def recv_env(conn):
    env = {}
    while True:
        line = b""
        while not line.endswith(b"\n"):
            ch = conn.recv(1)
            if not ch: break
            line += ch
        s = line.decode(errors="ignore").strip()
        if not s: break
        if ":" in s:
            k,v=s.split(":",1)
            env[k.strip()] = v.strip()
    return env

def send_cmd(conn, cmd):
    conn.sendall((cmd+"\n").encode())
    # read reply line
    _ = b""
    while not _.endswith(b"\n"):
        r = conn.recv(1)
        if not r: break
        _ += r

def setvar(conn, k, v):
    send_cmd(conn, f'SET VARIABLE {k} "{v}"')

def topup(caller, amount):
    with pg_conn() as c:
        with c.cursor() as cur:
            cur.execute("INSERT INTO balances(ext,credit_ar) VALUES(%s,%s) ON CONFLICT (ext) DO UPDATE SET credit_ar=balances.credit_ar+EXCLUDED.credit_ar",
                        (caller, amount))
    return True

def check_prepaid(caller):
    credit = 0
    with pg_conn() as c:
        with c.cursor() as cur:
            cur.execute("SELECT credit_ar FROM balances WHERE ext=%s", (caller,))
            row = cur.fetchone()
            credit = int(row[0]) if row else 0
    if credit < RATE:
        return dict(CAN_CALL="NO", LIMIT_S=0, LIMIT_MS=0, BALANCE=credit)
    max_sec = credit // RATE
    return dict(CAN_CALL="YES", LIMIT_S=max_sec, LIMIT_MS=max_sec*1000, BALANCE=credit)

def debit(caller, callee, billsec):
    billsec = int(billsec or 0)
    cost = billsec * RATE
    remaining = 0
    with pg_conn() as c:
        with c.cursor() as cur:
            cur.execute("INSERT INTO cdrs(caller,callee,billsec,cost_ar) VALUES(%s,%s,%s,%s)",
                        (caller, callee, billsec, cost))
            cur.execute("UPDATE balances SET credit_ar = GREATEST(credit_ar-%s,0) WHERE ext=%s RETURNING credit_ar",
                        (cost, caller))
            r = cur.fetchone()
            remaining = int(r[0]) if r else 0
    return remaining

def handle_client(conn, addr):
    try:
        # First line from Asterisk is like: "agi_network: yes" ... then blank line, then Asterisk sends "agi://host:port/script?query"
        env = recv_env(conn)
        # Next line contains the request URL
        line = b""
        while not line.endswith(b"\n"):
            r = conn.recv(1)
            if not r: break
            line += r
        req = line.decode(errors="ignore").strip()
        # Parse path and query
        if req.startswith("agi://"):
            url = urllib.parse.urlparse(req)
            path = url.path.lstrip("/")
            qs = urllib.parse.parse_qs(url.query)
        else:
            # Fallback for some Asterisk versions that send EXEC commands immediately
            path = ""
            qs = {}

        if path.startswith("topup"):
            caller = qs.get("caller", [""])[0]
            amount = int(qs.get("amount", ["0"])[0])
            topup(caller, amount)
            setvar(conn, "TOPUP_OK", "YES")
        elif path.startswith("prepaid"):
            caller = qs.get("caller", [""])[0]
            res = check_prepaid(caller)
            for k,v in res.items(): setvar(conn, k, str(v))
        elif path.startswith("debit"):
            caller = qs.get("caller", [""])[0]
            callee = qs.get("callee", [""])[0]
            billsec = int(qs.get("billsec", ["0"])[0])
            remaining = debit(caller, callee, billsec)
            setvar(conn, "REMAINING_AR", str(remaining))
        else:
            # default: do nothing
            pass
    except Exception as e:
        # Best effort: don't break call flow
        try: setvar(conn, "CAN_CALL", "YES")
        except: pass
    finally:
        try: conn.close()
        except: pass

def main():
    port = int(os.getenv("FASTAGI_PORT","4573"))
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", port))
    srv.listen(50)
    print(f"FastAGI listening on :{port}", flush=True)
    while True:
        c, a = srv.accept()
        threading.Thread(target=handle_client, args=(c,a), daemon=True).start()

if __name__ == "__main__":
    main()

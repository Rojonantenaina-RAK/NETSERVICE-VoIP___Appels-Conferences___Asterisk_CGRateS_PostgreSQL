#!/usr/bin/env python3
import sys, psycopg2

RATE = 2  # Ar/sec

def agi_read():
    env={}
    while True:
        line=sys.stdin.readline().strip()
        if line=='':
            break
        if ':' in line:
            k,v=line.split(':',1); env[k.strip()]=v.strip()
    return env

def agi_set(var,val):
    sys.stdout.write(f'SET VARIABLE {var} "{val}"\n')
    sys.stdout.flush()
    sys.stdin.readline()

def main():
    env=agi_read()
    caller=sys.argv[1] if len(sys.argv)>1 else env.get('agi_callerid')
    try:
        conn=psycopg2.connect(dbname='voip',user='voip',password='voip',host='db')
        cur=conn.cursor()
        cur.execute("SELECT credit_ar FROM balances WHERE ext=%s",(caller,))
        row=cur.fetchone()
        credit=int(row[0]) if row else 0
    except Exception:
        credit=0
    finally:
        try:
            cur.close(); conn.close()
        except:
            pass

    if credit < RATE:
        agi_set("CAN_CALL","NO")
        agi_set("LIMIT_MS","0")
        agi_set("LIMIT_S","0")
        return

    max_sec = credit // RATE
    limit_ms = max_sec * 1000
    agi_set("CAN_CALL","YES")
    agi_set("LIMIT_MS",str(limit_ms))
    agi_set("LIMIT_S",str(max_sec))

if __name__=='__main__':
    main()

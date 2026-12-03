"""Unix socket daemon. 'kai' komutu buna baglanir."""
import asyncio, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SOCK = os.environ.get("KARAFSA_SOCK", "/run/karafsa/agent.sock")


async def handle(reader, writer):
    try:
        line = await asyncio.wait_for(reader.readline(), timeout=10)
        req = json.loads(line.decode() or "{}")
    except Exception:
        req = {}
    cmd = req.get("cmd")
    if cmd == "status":
        try:
            from core.state import State
            d = State().dump()
            resp = {"hosts": len(d["hosts"]),
                    "findings": len(d["findings"]),
                    "verified": sum(1 for f in d["findings"]
                                    if f["state"] == "verified")}
        except Exception as e:
            resp = {"error": str(e)}
    elif cmd == "engage":
        try:
            from boot import run_engagement
            asyncio.create_task(
                run_engagement(req.get("target", ""),
                               req.get("goal", ""),
                               req.get("yolo", True)))
            resp = {"started": True, "target": req.get("target")}
        except Exception as e:
            resp = {"error": str(e)}
    elif cmd == "doctor":
        try:
            from core.doctor import run, render
            resp = {"doctor": run(), "text": render(run())}
        except Exception as e:
            resp = {"error": str(e)}
    else:
        resp = {"error": "bilinmeyen komut; status|engage|doctor"}
    try:
        writer.write((json.dumps(resp) + "\n").encode())
        await writer.drain()
    finally:
        writer.close()


async def main():
    d = os.path.dirname(SOCK)
    if d and not os.path.isdir(d):
        try:
            os.makedirs(d, exist_ok=True)
        except OSError:
            raise SystemExit("[!] %s olusturulamadi (root gerekir)" % d)
    if os.path.exists(SOCK):
        os.unlink(SOCK)
    srv = await asyncio.start_unix_server(handle, path=SOCK)
    try:
        os.chmod(SOCK, 0o660)
    except OSError:
        pass
    print("[*] karafsa agentd dinliyor:", SOCK)
    async with srv:
        await srv.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())

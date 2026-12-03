"""Orkestrator: recon -> paralel uzmanlar -> exploit zinciri -> rapor."""
import asyncio, time
from core.bus import Bus
from core.checkpoint import Checkpoint
from core.llm import LLM
from core.scope import Scope
from core.state import State
from core.tty import Shell
from agents.recon import ReconAgent
from agents.web import WebAgent
from agents.ad import ADAgent
from agents.exploit import ExploitAgent
from agents.post import PostAgent
from agents.reporter import ReporterAgent


class Budget:
    def __init__(self, steps=120, seconds=1800):
        self.steps = steps
        self.deadline = time.time() + seconds
        self.used = 0

    def spend(self, n=1):
        self.used += n
        return self.used <= self.steps and time.time() < self.deadline


class Orchestrator:
    def __init__(self, llm, state, shell, scope, bus, budget=None,
                 checkpoint=None):
        self.llm, self.s, self.sh = llm, state, shell
        self.scope, self.bus = scope, bus
        self.budget = budget or Budget()
        self.cp = checkpoint or Checkpoint()
        self.sem = asyncio.Semaphore(3)
        self.agents = {
            "recon": ReconAgent(llm, state, shell, scope, bus),
            "web": WebAgent(llm, state, shell, scope, bus),
            "ad": ADAgent(llm, state, shell, scope, bus),
            "exploit": ExploitAgent(llm, state, shell, scope, bus),
            "post": PostAgent(llm, state, shell, scope, bus),
            "reporter": ReporterAgent(llm, state, shell, scope, bus),
        }

    async def _worker(self, agent, task):
        async with self.sem:
            if not self.budget.spend():
                return
            await self.bus.emit("agent.start", agent=agent.name, task=task)
            try:
                await agent.execute(task)
            except Exception as e:
                await self.bus.emit("agent.error", agent=agent.name,
                                    err=str(e))

    def _phase2_tasks(self, inv):
        tasks = []
        for h in inv["hosts"]:
            for svc in h["services"]:
                if svc["name"] in ("http", "https", "http-proxy",
                                   "nginx", "apache"):
                    tasks.append((self.agents["web"],
                                  "%s:%s web incele" % (h["addr"],
                                                        svc["port"])))
                if int(svc["port"]) == 445 or svc["name"] == "smb":
                    tasks.append((self.agents["ad"],
                                  "%s SMB/AD incele" % h["addr"]))
        return tasks

    async def run(self, goal):
        await self.bus.emit("engage.start", scope=str(self.scope),
                            goal=goal)
        # Faz 1: kesi
        targets = [t.strip() for t in str(self.scope).split(",")
                   if t.strip() and t.strip() != "(serbest — LAB)"]
        if not self.cp.done("recon"):
            if targets:
                for t in targets:
                    await self._worker(self.agents["recon"], t)
            self.cp.mark("recon", {"targets": targets})
        else:
            await self.bus.emit("checkpoint.skip", phase="recon")
        # Faz 2: paralel uzmanlar
        inv = self.s.dump()
        if not self.cp.done("specialists"):
            await asyncio.gather(*(self._worker(a, t)
                                   for a, t in self._phase2_tasks(inv)))
            self.cp.mark("specialists")
        if not self.cp.done("exploit"):
            await self._worker(self.agents["exploit"], "zincir")
            self.cp.mark("exploit")
        if not self.cp.done("post"):
            await self._worker(self.agents["post"], "lateral")
            self.cp.mark("post")
        if not self.cp.done("report"):
            await self._worker(self.agents["reporter"], "rapor")
            self.cp.mark("report")
        result = self.s.dump()
        await self.bus.emit("engage.done",
                            hosts=len(result["hosts"]),
                            findings=len(result["findings"]),
                            verified=sum(1 for f in result["findings"]
                                         if f["state"] == "verified"))
        return result


async def run_engagement(target, goal="", yolo=True):
    bus = Bus()
    state = State()
    shell = Shell()
    scope = Scope.from_target(target)
    llm = LLM()
    orch = Orchestrator(llm, state, shell, scope, bus)
    try:
        return await orch.run(goal)
    finally:
        shell.close()

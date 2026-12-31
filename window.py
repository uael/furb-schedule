"""schedule in the window: /schedule has what begins by itself and when, and how the last run of each ended."""
import types

def runs(r): return bool(r.run) and r.run[1] is None
def over(r): return not r.due and not runs(r)
def those():
  """Each job of each session that still goes: what comes next first, and at the end what came once and is over."""
  got = [types.SimpleNamespace(of=stands[of], **job) for of, jobs in (look("schedule", "jobs") or {}).items() if stands.get(of, {}).get("does", "ended") != "ended" for job in jobs]
  return sorted(got, key=lambda r: (over(r), r.paused, r.due or -r.run[0]))

def called(r): return r.about or (r.what.replace("_", " ") if r.own else r.what)  # a def by what it does, as its docstring says it
def comes(r):
  """Its plan as he would say it, where there is room, and the time that is left."""
  left = max(0, (r.due or 0) - me.now)
  return [(r.form * (me.width >= 80), "dim"), ("  over" if over(r) else "  paused" if r.paused or r.of["does"] == "paused" else f"  in {left // 86400:.0f} days" if left > 172800 else f"  in {seconds(left)}", "faint" if over(r) else "warn" if r.paused else "")]

def ended(r):
  """What came of the last run."""
  if not r.run: return "not run yet", "faint"
  return ("runs now", "accent") if runs(r) else (r.run[2] or "no message", "bad" if r.run[3] else "dim")

class Schedule(Sheet):
  reads = True
  empty = "Nothing is planned. Type what you want and when, such as: read the new issues each weekday at nine"
  def rows(self):
    if any(not over(r) for r in those()): again(1)
    got = [item(f"{r.of['id']} {r.id}", [self.sign(r), (short(called(r), 80), "" if over(r) else "bold"), ("   ", ""), (short(ended(r)[0]), ended(r)[1])], comes(r), self.does(r), lambda r=r: self.whole(r), r.what) for r in those()]
    return got + [item("plan", (f"Plan “{self.sought}”", ""), does=[("enter", "tell the agent", lambda: self.plans(self.sought))])] * bool(self.sought)
  def sign(self, r): return (spin() + " ", "accent turns") if runs(r) else icon("paused") if r.paused else icon("failed") if r.run and r.run[3] else ("  ", "")
  def whole(self, r):
    if len(called(r)) > min(80, me.width - 40): yield text((called(r), "dim"))  # its row cuts it
    if r.run: yield text((f"{'Since' if runs(r) else 'Failed' if r.run[3] else 'Ended'} {clock(r.run[1] or r.run[0])}  ", "faint"), *[(ended(r)[0], "bad" if r.run[3] else "")] * (not runs(r)))
    yield text((f"{r.id} of {r.of['name']}" + f", {r.what}()" * r.own + f", {r.form}" * (me.width < 80) + f", next {clock(r.due)}" * bool(r.due and not r.paused), "faint"))
  def does(self, r):
    act = lambda code, did: lambda: run(code, to=r.of["id"], id=r.id, says=f"{did} “{short(called(r), 60)}”")
    ends = ("x", "remove it" if over(r) else "end it", act("stop({id})", "Remove") if over(r) else lambda: self.asks(f"End “{short(called(r), 60)}”? It never runs again", lambda _: act("stop({id})", "End")()))
    now = [("enter", "run it again" if over(r) else "run it now", act("await schedule(now={id})", "Run now"))] * (not runs(r))
    return [*now, *[("p", "resume" if r.paused else "pause", act(*("resume({id})", "Go on with") if r.paused else ("pause({id})", "Pause")))] * (not over(r)), ends]
  def plans(self, said):
    self.sought = ""
    keys.on = ""
    send("say", text=f"Plan this with schedule(): {said}")

@command
def schedule(what: str = ""):
  """See what is scheduled and how it went, or schedule something new: /schedule read the new issues each weekday at nine"""
  one("Schedule").plans(what) if what else show_view("Schedule")

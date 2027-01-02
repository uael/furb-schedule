"""schedule: begins work at a time, once or again and again, such as each weekday at 9 or in an hour."""
import re
async def NOW():
  if not _copied() and me.jobs: yield "# What I began for later\nawait schedule()"
if "sets_up" not in __builtins__: FIRST = {"jobs_now": lambda: schedule() if not _copied() and me.jobs else None}  # for furb 0.5
vars(me).update({"jobs": {}, "jobs_made": 0, "jobs_kept": "", "jobs_of": vars(me).get("of", "")} | vars(me))  # by name: what, when, and how the last run ended. Only plain values, so they cross a compact. jobs_of: the source of the agent whose jobs they are
WEEK = "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"
FORMS = 'every="20m", every="weekdays", at="09:00", every="mon,thu", at="09:00", or once by after="20m", at="17:30" or at="2026-12-28 09:00"'
timers, unsaved = {}, []

async def schedule(what="", every="", at="", after="", now=""):
  """Get work at a time with no word from anybody. Then you owe an answer to these words: say in it how it ended, in one line that people read, or Refused(why). What needs no judgment is a def of yours in place of the words: it runs with no model, and wakes you only with what it returns.
  every="20m", or "day", "weekdays" or "mon,thu" with at="09:00" on the clock of the person. Once: after="20m", at="17:30" or at="2026-12-28 09:00". It gives its name, such as job1, which stop(), pause() and resume() take. schedule() lists them, a short line each, schedule("job1") has one whole, and now="job1" runs one at once. What was missed, as while the machine was off, comes once."""
  _copied()
  if now:
    if now not in me.jobs: raise Refused(f"No job is called {now}: {', '.join(me.jobs) or 'none is set'}")
    return _begins(now)
  if str(what) in me.jobs and not (every or at or after): return _line(str(what), whole=True)
  if not what: return "\n".join(_line(id) for id in me.jobs) or "Nothing is planned"
  if (said := re.fullmatch(r"\s*(?:await\s+)?(\w+)(?:\(\))?\s*", str(what))) and callable(names.get(said[1])): what = names[said[1]]  # words that only name or call a def mean it
  own = callable(what)
  verb = own and names.get(what.__name__) is not what
  if verb and verbs.get(what.__name__) is not what: raise Refused("The def must stand under its own name, so that it is found again after a compact")
  span, days = _span(after or every), _days(every)
  time_ = re.fullmatch(r"(?:(\d{4})-(\d\d?)-(\d\d?)[ T])?(\d\d?):(\d\d)", at)
  date = [int(n) for n in time_.groups()[:3]] if time_ and time_[1] else None
  if not (span and not at and not (after and every) or time_ and (not every or days and not date) and not after): raise Refused(f"When? Give one of these: {FORMS}")
  if every and span and span < (1 if own else 60): raise Refused("Words come at most once a minute. For more give a def, which needs no model")
  me.jobs_made += 1
  id = f"job{me.jobs_made}"
  job = {"what": what.__name__ if own else str(what), "own": own, "verb": verb, "about": (what.__doc__ or "").split("\n")[0] if own else "", "every": span if every else 0,
    "once": not every, "days": days, "date": date, "clock": time_ and [int(n) for n in time_.groups()[3:]], "due": loop.time() + span if span else None, "run": None, "bad": None}
  if time_: await _next(job)
  me.jobs[id] = job
  _times(id)
  tell(id, _line(id, whole=True))
  return id

def _span(said):
  """The seconds of 20m, 1h30m or 2 days."""
  parts = re.fullmatch(r"\s*".join(["", *[rf"(?:(\d+)\s*{unit}[a-z]*)?" for unit in "dhms"], ""]), said)
  return sum(int(n or 0) * one for n, one in zip(parts.groups(), (86400, 3600, 60, 1))) if parts else 0

def _days(said):
  groups = {"day": range(7), "weekdays": range(5), "weekend": (5, 6)}
  days = groups.get(said) or [next((n for n, day in enumerate(WEEK) if len(one.strip()) > 2 and day.startswith(one.strip().lower())), None) for one in said.split(",")]
  return None if None in days else [*days]

async def _next(job):
  """When it comes next. A span counts from the run that was due, so it never drifts. Of a clock only the machine knows the summer time."""
  now = loop.time()
  if job["clock"]: job["due"] = await shield(call("look", __name__, "when", [now, job["clock"], job["days"], job["date"]]))
  else: job["due"] += job["every"] * max(1, int((now - job["due"]) // job["every"]) + 1)

def _form(job):
  """When it comes, as a person says it."""
  at = " at {:02}:{:02}".format(*job["clock"]) if job["clock"] else ""
  if job["once"]: return "once" + (f" on {job['date'][2]} {time.strftime('%B', (2000, job['date'][1], 1, 0, 0, 0, 0, 1, -1))}" if job["date"] else "") + at
  if days := sorted(job["days"] or ()):
    *names_, last = [WEEK[n].capitalize() for n in days]
    return "each " + ("day" if len(days) == 7 else "weekday" if days == [*range(5)] else f"{', '.join(names_)}{' and ' * bool(names_)}{last}") + at
  left, parts = job["every"], []
  for one, name in (86400, "day"), (3600, "hour"), (60, "minute"), (1, "second"):
    n, left = divmod(left, one)
    if n: parts.append(f"{n} {name}" + "s" * (n > 1))
  return "every " + re.sub(r"^1 (\w+)$", r"\1", " ".join(parts))

def _at(then): return time.strftime("%a %d %B at %H:%M", time.localtime(then))
def _runs(job): return bool(job["run"]) and job["run"][1] is None

def _line(id, whole=False):
  """A short line, or with all its words and all of how it ended."""
  job, run = me.jobs[id], me.jobs[id]["run"]
  def cut(said, most): return said if whole or len(one := " ".join(said.split())) <= most else one[:most] + "…"
  line = f"{id}, {_form(job)}: {cut(job['what'] + '()' * job['own'], 40)}. Next: {'paused' if {'', id} & held else _at(job['due']) if job['due'] else 'over'}"
  if not run: return line
  return line + ". Last: " + ("runs now" if _runs(job) else f"{_at(run[0])}, {'failed' if run[3] else 'ended'}: {cut(run[2], 30) or 'with no word'}")

def _times(id):
  """Its timer begins anew."""
  if id in timers: timers.pop(id).cancel()
  start(_go, id)
  _keep()

async def _go(id):
  timers[id], job = asyncio.current_task(), me.jobs[id]
  while job["due"] and not {"", id} & held:
    await asyncio.sleep(max(0, job["due"] - loop.time()))
    if _copied(): return
    late = loop.time() - job["due"]
    if not _runs(job): _begins(id, late)
    if job["once"]: job["due"] = 0
    else:
      try: await _next(job)
      except Refused: job["due"] = loop.time() + 600  # the machine gave no time, so it is asked again
    _keep()

def _begins(id, late=0):
  """One run. The next one stays as it was."""
  job = me.jobs[id]
  if _runs(job): raise Refused(f"{id} runs already")
  job["run"] = [loop.time(), None, "", False]
  if not job["own"]:
    note = f", {int(late // 60)} minutes late, since nothing ran here then" * (late > 120)
    a = ask(str, f"{job['what']}\n[{id}, {_form(job)}{note}. Answer with how it ended, in one plain line for people, or Refused(why)]", me.name)
    job["ask"], a.program = a.id, ""
  _runs_on(id, job)
  _keep()

def _runs_on(id, job):
  async def run(): program.set(""); await _ends(id, job)
  task = loop.create_task(run(), name=id)  # a newer text of the kit ends only those with the name of the kit
  task.add_done_callback(lambda _: task.cancelled() and _over(id, job, "furb cut it off, since it computed for too long"), context=task.get_context())

async def _ends(id, job):
  run = job["run"]
  try:
    if job["own"]:
      program.set(id)  # so it is held to what holds the programs of the agent
      own, lost = names.get(job["what"]), lambda one: not callable(one) or getattr(one, "__name__", "")[:5] == "lost "  # the newest text, or the class that stands for what a new memory lost
      if job.get("verb", lost(own)): own = verbs.get(job["what"])  # jobs from before 1 January 2027 do not say which
      if lost(own): raise Refused(f"{job['what']}() is gone from your memory. Write it again or turn on the skill that brings it, then schedule(now={id!r}) runs it")
      if inspect.isawaitable(got := own()): got = await got
    else: got = await shield(calls[job["ask"]])
    run[2] = "" if got is None else str(got)
  except (Exception, asyncio.CancelledError) as x:
    if asyncio.current_task().cancelling(): raise
    run[2:] = " ".join(str(x).split()) or type(x).__name__, True
  _over(id, job)

def _over(id, job, cut=""):
  """How a run ends. What a def finds wakes the agent, and so does a fault that is new."""
  run, before = job["run"], job.get("said")
  if cut: run[2:] = cut, True
  if _copied(): return
  run[1], job["said"] = loop.time(), run[2]
  if job["own"] and run[2] and not (run[3] and run[2] == before): tell(id, f"{job['what']}() {'failed' if run[3] else 'gives'}: {run[2]}", "reply")
  bad = job["bad"] = [(job["bad"] or [0])[0] + 1, (job["bad"] or [0, run[0]])[1], bool(job["bad"] and job["bad"][2])] if run[3] else None
  if bad and bad[0] > 2 and run[1] - bad[1] >= 1800 and not bad[2]:
    bad[2] = True
    say(f"{id}, “{shorten(job['about'] or job['what'], 200)}”, failed {bad[0]} times since {_at(bad[1])}: {shorten(run[2], 300)}")
  if not job["own"] or run[2] != before or job["every"] >= 60: _keep()

def _keep():
  """Each window reads the jobs from a file. One write at a time, and the last word stands."""
  over = [id for id, job in me.jobs.items() if job["due"] == 0 and not _runs(job)]
  for id in over[:-5]: del me.jobs[id]  # how the last five ended stays in sight
  unsaved.append(1)
  if len(unsaved) == 1: start(_save)

async def _save():
  while n := len(unsaved):
    rows = [{key: job[key] for key in ("what", "own", "about", "due", "run")} | {"id": id, "form": _form(job), "paused": id in held} for id, job in me.jobs.items()]
    if a := calls.get(me.jobs_kept): await asyncio.wait([a])  # that of the text of the kit before this one
    a = call("look", __name__, "keep", [rows])
    me.jobs_kept = a.id
    try: await shield(a)
    except Refused:
      if len(unsaved) == n: raise  # else what came meanwhile is written
    finally: del unsaved[:n]

def shield(a): return asyncio.shield(a)  # a kit that loads anew ends its tasks, and what they wait for goes on

@on("call")
def _hear(kind, name="", *_):
  if kind == "stop" and name in me.jobs: del me.jobs[name]; held.discard(name); timers.pop(name).cancel(); _keep()
  if kind not in ("pause", "resume"): return
  for id, job in me.jobs.items():  # with no name the agent itself is meant, and all of its jobs
    if name not in ("", id): continue
    if kind == "resume" and job["due"] and job["due"] < loop.time() and not job["once"]: start(_resumes, id)  # who paused it wanted no run, so nothing is made up for
    else: _times(id)

async def _resumes(id):
  await _next(me.jobs[id])
  _times(id)

def _copied():
  """A copy of an agent takes none of its jobs, which go on there. No event says that it is one, but me.of then names another source: so who begins, ends or lists a job asks here first."""
  if me.jobs_of == (of := vars(me).get("of", "")): return False
  me.jobs_of = of
  for one in timers.values(): one.cancel()
  timers.clear(); me.jobs.clear()
  return True

@on("begin")
def _again(*_):
  live = {one.get_name() for one in asyncio.all_tasks()}
  for id, job in [*me.jobs.items()]:  # _over() takes the oldest that are over
    if _runs(job) and id not in live:
      if not job["own"] and job["ask"] in calls: _runs_on(id, job)
      else: _over(id, job, "furb began anew while it ran")
  for id in [*me.jobs]: _times(id)

_again()

"""What the kit schedule holds, each with its planted fault. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B ../furb-schedule/check.py"""
import json, pathlib, sys
import kit, play

HERE = str(pathlib.Path(__file__).resolve().parent)
def owed(w): return next(id for id in w.heap.furb.asks)
def kept(w): return [job for file in (w.folder / "home/project/jobs").iterdir() for job in json.loads(file.read_text())]

def wakes(w):
  """Words come at their hour on the clock of the person, again and again, and the answer is how the run ended"""
  assert "It is job1" in w.go("made = await schedule('Read the issues', every='day', at='09:00'); print('It is', made)")
  assert "Read the issues" not in w.go("+25000")
  assert "Read the issues" in w.go("+7200")
  w.go(f"answer('Two are new', '{owed(w)}')")
  assert "ended: Two are new" in w.go("await schedule()")
  assert "Read the issues" in w.go("+86400")
  assert "When?" in w.go("await schedule('Pay', every='month', at='09:00')"), "a month is no Monday"

def found(w):
  """A def of the agent or of a kit runs with no model, and wakes it only with what it returns, also after a compact"""
  w.go("async def news():\n  return (await read('a.txt')).strip() or None")
  w.go("await schedule(news, every='5s')")
  w.go("forget()")
  assert "#turn" not in w.go("+20")
  w.put("a.txt", "it came")
  assert "news() gives: it came" in w.go("+5")
  w.go("stop('job1')\nfor _ in 1, 2: await schedule(schedule, every='1h')\ndel me.jobs['job3']['verb']")  # as an older kit kept it
  assert (got := w.go("+3700")).count("schedule() gives: ") == 2, got

def gone(w):
  """A job whose def is gone from the memory of the agent says so, and what brings it back"""
  for n, name, lost in (1, "news", "del news"), (2, "news", "news = type('lost news', (), {})"), (3, "bash", "del bash"), (4, "json", "import json"):  # a verb of that name is another one
    w.go(f"def {name}(): return 'it came'\nawait schedule({name}, every='1h')\n{lost}")
    assert f"{name}() is gone from your memory" in (got := w.go("+3700")) and f"now='job{n}'" in got, got

def called(w):
  """Words that only name or call a def of the agent are that def, so no model is asked, and all others stay words"""
  w.go("def news(): return 'it came'\nfor one in 'news', 'await news()', 'olds()': await schedule(one, every='1h')")
  got = w.go("+3600")
  assert got.count("news() gives: it came") == 2 and "olds()\n[job3" in got and len(w.heap.furb.asks) == 1, got

def renewed(w):
  """A run goes on while a newer text of the kit comes, with words also over a compact, and ends with what its def or its answer gives"""
  w.go("async def long():\n  await asyncio.sleep(60)\n  return 'it held'\nfor one in long, 'Look': await schedule(one, every='1h')")
  w.go("+3601")
  name = next(iter(w.kits))
  for _ in "12":
    w.step("set", w.loads(name, (w.kits[name] / "agent.py").read_text()))
    assert sum("keep" in one for one in w.open.values()) == 1, "the jobs are written one at a time"
  assert "long() gives: it held" in w.go("+60")
  w.go("forget()")
  w.go(f"answer('All is well', '{owed(w)}')")
  got = w.go("print(await schedule())")
  assert "ended: it held" in got and "ended: All is well" in got and "anew" not in w.past(), got

def late(w):
  """What was missed while the machine was off comes once"""
  w.go("await schedule('Look', every='20m')")
  w.now += 9000
  w.step("clock")
  w.settle()
  assert w.past().count("minutes late") == 1 and len(w.heap.furb.asks) == 1

def pauses(w):
  """Paused it does not come, nor while its agent is paused, after that nothing is made up for, and its end is its end"""
  w.go("await schedule('Look', every='20m')")
  for name in "'job1'", "":
    w.go(f"/pause({name})")
    assert "Look" not in w.go("+5000") and kept(w)[0]["paused"] == bool(name)
    w.go(f"/resume({name})")
    assert "Look" not in w.go("+100")
    assert "Look\n" in w.go("+1200")
    w.go(f"answer('Seen', '{owed(w)}')")
  w.go("/stop('job1')")
  assert not kept(w)

def cut(w):
  """A run that furb ends, as one that computed without end, has failed: its agent hears so, the window has it, and the next one comes"""
  w.go("def looks(): return 'it came'")
  w.go("await schedule(looks, every='1h')")
  got = w.go("await schedule(now='job1'), [one.cancel() for one in asyncio.all_tasks() if one.get_name() == 'job1']")
  assert "looks() failed: furb cut it off" in got and "it came" not in got and kept(w)[0]["run"][3], got
  assert "it came" in w.go("+3700")

def sixth(w):
  """One that a new memory cut beside five that are over ends no list: the oldest goes, and those that are due come"""
  w.go("def looks(): return 'it came'\ndef ends(): pass\nasync def waits(): await bash('sleep 9000')")
  for n in range(5): w.go("await schedule(ends, after='1s')\nprint('one')"), w.go("+5")
  w.do_bash = lambda *_: None
  w.go("await schedule(waits, after='1s')\nawait schedule(looks, every='1h')")
  w.go("+5")
  w.go("forget()")
  got = w.go("print(await schedule())")
  assert "Error" not in w.past() and "waits() failed: furb began anew" in w.past() and "job1," not in got and "job6, once: waits(). Next: over. Last: Thu 01 January at 01:00, failed: furb began anew" in got and "it came" in w.go("+3700"), w.past()

def fails(w):
  """A job that fails says nothing to people until it did so three times, and then once"""
  w.go("def looks(): raise ValueError('no net')")
  w.go("await schedule(looks, every='40m')")
  assert "looks() failed: no net" in w.go("+2400") and not w.said
  w.go("+2400")
  assert not w.said
  w.go("+9600")
  assert len(w.said) == 1 and "failed 3 times" in w.said[0], w.said

def knows(w):
  """From its start an agent has its jobs by name, each in a short line with what comes, when and how it ended, and one whole by its name"""
  w.go("await schedule('Look ' * 99, after='20m')")
  w.go("+1300")
  w.go(f"answer('Seen', '{owed(w)}')")
  w.go("await schedule('Read the issues', every='day', at='09:00')")
  w.go("forget()")
  past = w.past()
  assert "job2, each day at 09:00: Read the issues. Next: " in past and "ended: Seen" in past and past.count("Look ") < 20, past
  assert w.go("print(await schedule('job1'))").count("Look ") > 90

def says(w):
  """When a job comes stands there as a person says it, for each way to give it"""
  for words, form in {"every='weekdays', at='09:00'": "each weekday at 09:00", "every='mon,thu,sat', at='7:05'": "each Monday, Thursday and Saturday at 07:05", "every='1h30m'": "every 1 hour 30 minutes", "every='1h'": "every hour", "every='2 days'": "every 2 days", "at='2030-02-03 17:30'": "once on 3 February at 17:30", "after='20m'": "once"}.items():
    assert f", {form}: Look. Next: " in w.go(f"await schedule('Look', {words})"), form

def copied(w):
  """A copy of the agent takes none of its jobs"""
  w.go("await schedule('Look', every='20m')")
  w.step("set", "me.of = 'a'; asks.clear()")  # as crates/furb-daemon/src/work.rs says it
  w.settle()
  assert "Look" not in w.go("+5000") and "Nothing is planned" in w.go("print(await schedule())")
  w.go("await schedule('Its own', every='20m')")
  w.step("set", "me.cwd = '/b'")
  assert "Its own" in w.go("+5000")

LAWS = {
  knows: [('later\\nawait schedule()"', 'later"'), ("if whole or", "if 1 or"), ("_line(str(what), whole=True)", "_line(str(what))")],
  wakes: ('time.localtime(at).tm_wday in days): return at', 'time.localtime(at).tm_wday in days): return after + 60'), found: [("else str(got)", "else 'nothing'"), ('"verb": verb', '"verb": False'), ('"verb", lost(own)', '"verb"')],
  renewed: [("if a := calls.get(me.jobs_kept)", "if a := None"), ("name=id)", "name=__name__)"), ("and id not in live", ""), ("_runs_on(id, job)\n      else", "pass\n      else")],
  cut: ("task.cancelled() and", "None and"), sixth: ("in [*me.jobs.items()]:  #", "in me.jobs.items():  #"),
  gone: [('[:5] == "lost "', '[:5] == "9"'), ("not callable(one)", "one is None"), ('job.get("verb", lost(own))', "lost(own)")],
  called: ("callable(names.get(said[1]))", "None"),
  late: ("late > 120", "late > 99999"), pauses: [('kind == "resume" and job["due"]', 'kind == "resume" and not job["due"]'), ('and not {"", id} & held', "and id not in held")], fails: ("bad[0] > 2", "bad[0] > 0"), copied: ('me.jobs_of == (of := vars(me).get("of", ""))', "True"), says: ('"s" * (n > 1)', '""'),
}
WINDOW = r"""schedule real 9 | /schedule has what begins by itself and when, how the last run ended, and a press starts, pauses or ends it
model def spent_today():\n  "What the day cost"\nawait schedule(spent_today, every="day", at="19:00")\nawait schedule("Read the new issues", every="weekdays", at="09:00"); say("I read them each weekday")
model answer("Two issues are new", [*asks][0])
open
see/60 model.py
type Read them each weekday
key enter
see/30 I read them each weekday
type /schedule
key enter
see/20 not run yet
see each weekday at 09:00
see What the day cost   not run yet
press Read the new issues
wait 1
see not run yet
key enter
see/30 Two issues are new
press p pause
see/20 paused
press p resume
gone/20 paused
press x end it
see It never runs again
key enter
gone/20 each weekday at 09:00
key esc
see Run now “Read the new issues”
gone schedule(now"""

if __name__ == "__main__":
  only = sys.argv[1:]
  kit.prove(HERE, {law: plant for law, plant in LAWS.items() if not only or law.__name__ in only}, files={"a.txt": ""})
  if not only or "planned" in only: play.prove(HERE, {"planned": (WINDOW, ('"await schedule(now={id})"', '"schedule"'))})

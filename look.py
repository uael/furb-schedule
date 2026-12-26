"""What the machine of a person knows: its clock, and what each session has planned."""
import json, os, sys, time

def when(after, clock, days, date):
  """The next time after this one, in seconds since the epoch. A day has 23 or 25 hours when the summer time begins or ends, so days are counted and never seconds."""
  day = date or time.localtime(after)[:3]
  for more in range(1 if date else 9):
    at = time.mktime((day[0], day[1], day[2] + more, *clock, 0, 0, 0, -1))
    if at > after and (days is None or time.localtime(at).tm_wday in days): return at
  sys.exit("That time is over: " + "-".join("%02d" % one for one in day))

def _folder():
  at = os.path.join(os.environ["FURB_PROJECT"], "jobs")
  os.makedirs(at, exist_ok=True)
  return at

def keep(jobs):
  """What this session has planned, for each window. With none its file goes."""
  path = os.path.join(_folder(), os.path.basename(os.environ.get("FURB_SESSION") or "main"))
  if jobs:
    with open(path + ".new", "w") as file: json.dump(jobs, file)
    os.replace(path + ".new", path)
  elif os.path.exists(path): os.remove(path)

def jobs():
  got = {}
  for name in os.listdir(_folder()):
    if name.endswith(".new"): continue
    try:
      with open(os.path.join(_folder(), name)) as file: got[name] = json.load(file)
    except (OSError, ValueError): pass  # it went away meanwhile
  return got

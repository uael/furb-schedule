# Schedule

Lets your agent start work at a time that you name. That can be once, every 20 minutes, or each weekday at nine.

<img src="window.webp" width="760" alt="The list that /schedule opens: three jobs, how often each one runs, and when it comes next.">

It's a kit for [furb](https://github.com/uael/furb). In a session, type:

```
/install schedule
```

## Plan something

Say it in your own words:

- `Read the new issues each weekday at nine and tell me what is urgent`
- `Remind me at 17:30 to call Ann`
- `Look every 20 minutes whether the deploy went through`

The agent does it in the session where you asked, so it knows what you talked about there. You can close the window, but the machine has to be on. Whatever came due while it was off runs once, as soon as it's back.

`/schedule` lists the jobs of all your sessions, with the next time and how the last run went.

| Key in the list | What it does |
| --- | --- |
| `enter` | runs the job now. Its next time stays |
| `p` | pauses the job, or lets it go on |
| `x` | ends it |

## What it costs

A run asks the model, just like a message from you. If the job only checks something, such as the deploy above, the agent can write a small program for it. That runs for free, and the model is only asked once there is something to say.

## Limits

- There are no monthly jobs and no cron lines.
- When a job fails, you hear about it after the third time in a row, half an hour after the first at the earliest.
- A copy of a session doesn't take the jobs along.

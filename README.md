# Sample Systems Check · Highwind

A sample of the Systems Check that [Highwind](https://highwindrevops.com) runs on a company's revenue tools. **The company is an example, and all of its data is made up.** It shows the format: how the tools connect, what to fix first, and a preview of every change.

**[See the sample report →](https://highwindrevops.com/sample/)**

## Run it yourself

Needs Python 3.9 or newer. Nothing to install.

```bash
python3 make_data.py && python3 check.py && python3 build.py
```

- `make_data.py` creates the made-up data
- `check.py` finds the problems. It's read-only and never changes the data
- `build.py` turns the results into the report

# Sample GTM Systems Check

A sample of the audit I run on a company's revenue tools. **The company, Larkfield, and all of its data are made up.**

**[See the live report →](https://kevinwilliams-34.github.io/gtm-systems-check-sample/)** It has a system map, a ranked fix list and a preview of every change.

## Run it yourself

Needs Python 3.9 or newer. Nothing to install.

```bash
python3 make_data.py && python3 check.py && python3 build.py
```

- `make_data.py` creates the made-up data
- `check.py` finds the problems. It's read-only and never changes the data
- `build.py` turns the results into the report

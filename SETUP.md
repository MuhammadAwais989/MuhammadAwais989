# How this profile is put together

Everything here lives in the repo `MuhammadAwais989/MuhammadAwais989`, the special
public repo whose README shows up at <https://github.com/MuhammadAwais989>.

| File | What it does |
| --- | --- |
| `profile.json` | The only file you edit by hand: name, roles, about text, links, projects, tools, accent colour. |
| `build.py` | Draws every SVG in `assets/` and rewrites `README.md`. |
| `fetch_stats.py` | Pulls fresh contribution numbers into `data/stats.json`. |
| `preview.py` | Writes `preview/index.html`, a self-contained copy of the profile page. |
| `.github/workflows/profile.yml` | Runs the two scripts every morning at 00:30 UTC and commits the result. |

## Put it live

From a folder on your machine:

```bash
git clone https://github.com/MuhammadAwais989/MuhammadAwais989.git
cd MuhammadAwais989
# copy the contents of this folder in here, then:
git add -A
git commit -m "profile: animated panels, contribution city and fish tank"
git push
```

The push triggers the Action once; after that it runs on its own every morning.
You can also run it by hand: repo → **Actions** → *Update profile city and fish* → **Run workflow**.

## Change something

Edit `profile.json`, then:

```bash
python3 fetch_stats.py        # optional, refreshes the numbers
python3 build.py profile.json .
python3 preview.py .          # open preview/index.html to check
```

## Undo

Your old README is still in git history:

```bash
git log --oneline -- README.md
git checkout <commit-before-this-one> -- README.md
```

To stop the daily update, delete `.github/workflows/profile.yml` or disable it in the Actions tab.

## Honest notes

- The numbers come from GitHub's own contribution API — the same data behind your contribution graph.
  Private work only shows if "private contributions" is on in your profile settings.
- Images can take a minute to refresh after a push; GitHub caches them.
- The scripts use nothing outside the Python standard library, and nothing outside GitHub.

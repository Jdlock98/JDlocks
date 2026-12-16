# Putting JDLock online for free

When you're done, JDLock will live at `https://YOUR-USERNAME.github.io/jdlock/`. Anyone can open it without signing in, and The Daily Drop, Locks and Top edges refresh themselves every morning at 10 AM Eastern. It costs $0.

Total time: about 15 minutes.

## What's in this folder

| File | What it does |
|---|---|
| `index.html` | The website. |
| `data/picks.json` | Today's picks. The daily job rewrites this file; the site reads it. |
| `scripts/check_picks.py` | Checks each day's picks follow the rules (odds ranges, 90% hit rates, 3-leg lay, and so on) before they go live. |
| `NIGHTLY_TASK.md` | The instructions the daily job follows. Edit this to change how picks are made. |
| `SETUP.md` | This guide. |

## Step 1: Make a GitHub account (2 minutes)

1. Go to **github.com** and click **Sign up**.
2. Pick a username. It becomes part of your web address, so something like `jdlock` or your name works well.
3. Verify your email.

## Step 2: Create the repository (2 minutes)

1. Click the **+** in the top-right corner, then **New repository**.
2. Name it **jdlock** (lowercase).
3. Set it to **Public**. Free GitHub Pages sites need a public repository.
4. Leave everything else as it is and click **Create repository**.

## Step 3: Upload the files (3 minutes)

1. Unzip `jdlock-site.zip` on your computer.
2. On your new repository's page, click **uploading an existing file** (or **Add file**, then **Upload files**).
3. Open the unzipped folder and drag **everything inside it** into the upload box: `index.html`, `SETUP.md`, `NIGHTLY_TASK.md` and the `data` and `scripts` folders. Drag the folders themselves, not just the files inside them, so they keep their structure.
4. Click **Commit changes**.

Check: your repository should show `index.html` at the top level, with `data/picks.json` and `scripts/check_picks.py` inside their folders.

## Step 4: Turn on GitHub Pages (2 minutes)

1. In your repository, click **Settings**, then **Pages** in the left menu.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
3. Set **Branch** to **main** and the folder to **/ (root)**, then click **Save**.
4. Wait a minute or two and refresh. GitHub shows "Your site is live at `https://YOUR-USERNAME.github.io/jdlock/`".

Open that link. You'll see JDLock with "drops right after midnight Eastern" messages on the daily tabs. That's expected until the first nightly run.

## Step 5: Connect the daily job (5 minutes, back in Claude)

Go back to the chat where JDLock was built and send:

> My repo is YOUR-USERNAME/jdlock. Set up the daily job.

Claude will connect to the repository. GitHub may ask you to install the Claude app on that one repository; choose **Only select repositories**, pick **jdlock**, and approve. Claude then sets up a scheduled task that runs every morning so new picks are live by 10 AM Eastern. Each run:

1. researches the day's games across many betting sites,
2. writes `data/picks.json`,
3. runs the checker and fixes anything that fails, and
4. pushes the file, so the site updates a minute or two later.

The scheduled task uses your Claude plan, so it doesn't cost anything extra. You can see each day's run in your list of scheduled tasks in Claude.

## How each tab works on the free site

- **The Daily Drop, Locks, Top edges:** filled in every morning by 10 AM, the same for every visitor, no sign-in.
- **Bet finder and Bankroll plan:** the odds calculator works right on the page. The **Run live search** and **Build my plan live** buttons open JDLock Live on claude.ai, where visitors sign in with a free Claude account to run a custom search.

## Optional: your own .com later

A custom domain like `jdlock.com` is the one thing that costs money (about $10 to $15 a year). If you buy one later, go to **Settings > Pages > Custom domain** in the repository, type it in, and follow GitHub's instructions for the DNS records at your domain company. The site and daily job keep working as they are.

## If something looks wrong

- **Site shows a 404:** wait two minutes after turning on Pages, and check `index.html` is at the top level of the repository, not inside another folder.
- **Daily tabs still say "on its way" after 10:30 AM:** check the scheduled task's latest run in Claude to see what happened.
- **Picks look off:** edit `NIGHTLY_TASK.md` in GitHub (click it, then the pencil icon) to change the rules. The next daily run follows the new version.

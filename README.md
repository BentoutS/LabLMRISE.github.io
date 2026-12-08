# LMRiSE website — GitHub Pages setup

This package updates the existing [bentouts/LabLMRISE.github.io repository](https://github.com/bentouts/LabLMRISE.github.io). It includes the redesigned website, photographs and illustrations, news summaries, working category filters, and a scheduled news updater.

The public website changes **after you upload the files and GitHub Pages completes a successful deployment**. You can open `index.html` on your computer to review the included news edition first.

## 1. Upload the website

1. Extract the downloaded ZIP on your computer.
2. Open the repository above, select the **main** branch, and stay at the top-level file list.
3. Choose **Add file → Upload files**. Upload the **contents** of the extracted website folder, replacing matching existing files. `index.html` must appear directly at the repository root, beside `news.json`. Upload the extracted files rather than the ZIP; avoid an extra `lmri-se-site/` or package-name folder inside the repository.
4. Commit the changes to **main**. Upload the complete package so the page, scripts, news data and pictures stay in sync.

Keep these files and folders in the repository:

| File or folder | Purpose |
| --- | --- |
| `index.html` | Homepage |
| `assets/` | All styles, scripts, logos, photographs and illustrations |
| `workshop.html`, `credits.html` | Workshop page and image credits |
| `news.json`, `news-data.js` | Matching generated news editions; both are required |
| `news-manual.json` | Editable, verified news and translations |
| `sources.json`, `update_news.py` | Official source configuration and updater |
| `tests/` | Checks required before publication |
| `.github/workflows/news.yml` | Scheduled refresh and GitHub Pages deployment |
| `sources-notes.md` | Editorial source and date notes |

### If the uploader misses the hidden `.github` folder

At the repository root, choose **Add file → Create new file**. Enter this complete filename:

```text
.github/workflows/news.yml
```

Open the package’s `.github/workflows/news.yml` in a text editor, copy its complete contents, paste them into GitHub, and commit to **main**. Enable “show hidden files” in your computer’s file manager if needed. If this file already exists on GitHub, open it and use **Edit** to replace its contents with the supplied version. Preserve the indentation.

## 2. Enable publication and run it once

1. In the repository, open **Settings → Pages**. Under **Build and deployment → Source**, select **GitHub Actions**. The included workflow handles publication.
2. Open **Actions → Update and publish scientific news → Run workflow**. Select **main**, then click **Run workflow**. This package runs on the repository’s default branch, which should be `main`.
3. Wait for the run and its **Deploy website** step to succeed. Open the website address shown by the deployment or **Settings → Pages**. Reload that public page to see the changes.

## 3. How news updates work

The workflow checks news after a push to `main`, when run manually, and every six hours. The supplied schedule is approximately **01:23, 07:23, 13:23 and 19:23 Algeria time** (`23 */6 * * *` in UTC). GitHub can delay scheduled runs.

The updater reads official university and faculty pages, MESRS announcements, MIT News and NASA Science feeds. UNESCO items are selected editorially. It produces `news.json` and `news-data.js`, saves them to the repository, then deploys the public website. It requires **no API key or third-party news proxy**.

If one publisher is unavailable, its previously saved records remain available. If every automatic source fails, the workflow reports failure and leaves the existing public deployment available. The website also keeps its bundled news edition if a browser refresh cannot load `news.json`.

Publication dates, event dates, deadlines and source-check times are separate. Dates and times are displayed in **Africa/Algiers**. A new source check does not change an article’s original publication date. New articles appear when publishers release them and a refresh succeeds.

### Add or correct a news item

Edit `news-manual.json` using GitHub’s pencil button. Follow an existing entry: give it a unique `id`, official source URL, accurate dates, and English/French/Arabic titles and summaries. Use `"funding"` in `categories` for a scholarship or funding opportunity. Keep an unknown publication date as `null`.

Commit the edit to `main`; the workflow merges it into the displayed news. Edit the manual file for lasting changes, because the updater regenerates `news.json` and `news-data.js`. Source definitions are in `sources.json`.

## If Funding is empty or the website still looks old

1. **Check the uploaded files.** Confirm `index.html`, both news files, `assets/`, the workflow and the other required files are at the paths listed above. Missing data/scripts or a nested upload can leave the old page or empty categories visible.
2. **Check publication.** In **Actions**, open the latest run for your uploaded commit. Confirm **Deploy website** succeeded and Pages uses **GitHub Actions**. A failed refresh or deployment is shown in the run’s log and source-status summary; fix the reported issue, then run the workflow again.
3. **Check the browser.** Open the deployment’s website link, clear the news search, and select **Funding**. Reload the page; if it still shows the old edition, try a private window or clear the site’s cached files. The included edition contains a verified Subotica student-mobility notice, with its actual deadline displayed.

## Optional local checks

From this folder, with Python 3 installed:

```bash
python3 -m unittest discover -s tests -v
python3 update_news.py
python3 update_news.py --stage _site
```

The first command checks the updater, the second retrieves news, and the third prepares the public files. GitHub performs these steps for you after setup.

GitHub help: [Pages publishing settings](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [creating a file and folders](https://docs.github.com/en/repositories/working-with-files/managing-files/creating-new-files), [running a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow), and [scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

// The workflow only receives category summaries and random public references.
export async function sync(github, repo, api) {
  const { items } = await api({ action: "queue" });
  if (!items.length) return 0;
  const issues = github.rest.issues;
  const existing = await github.paginate(issues.listForRepo, {
    ...repo,
    state: "all",
    per_page: 100,
  });
  let failed = 0;
  for (const { key, number, body, version } of items) {
    try {
      if (
        !/^[a-f0-9]{32}$/.test(key) ||
        typeof body !== "string" ||
        body.length > 60000
      )
        throw Error();
      const title = "Accessibility review " + key;
      const matches = existing.filter(
        (i) =>
          i.title === title &&
          !i.pull_request &&
          i.user.login === "github-actions[bot]",
      );
      if (matches.length > 1 || (number && matches[0]?.number !== number))
        throw Error();
      let issue = matches[0];
      if (!issue) {
        issue = (await issues.create({ ...repo, title, body })).data;
        existing.push(issue);
      } else if (issue.body !== body || issue.state !== "open") {
        issue = (
          await issues.update({
            ...repo,
            issue_number: issue.number,
            state: "open",
            body,
          })
        ).data;
      }
      if (!issue.locked)
        await issues.lock({ ...repo, issue_number: issue.number });
      await api({ action: "confirm", key, version, number: issue.number });
    } catch {
      failed++;
    }
  }
  if (failed) throw Error(failed + " tracking updates need reconciliation");
  return items.length;
}

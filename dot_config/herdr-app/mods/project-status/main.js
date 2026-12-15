// Project status for the focused pane's repo: `proj-status --json <cwd>`, run on the pane's
// machine like Files, Changes and Journal. Polls every 5 s while the window is visible and the
// layout column is open; proj-status caches each source itself, so a poll is cheap.
// Toggle: layout.toggle:project (ctrl-shift-s). Repo: code.bcc.sh/erewhon/proj-status.
import { View, div, svg } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { spaces, panes, focused, exec, theme, window, layout } from "herdr";

const COLUMN = "project", POLL_MS = 5000;

function location() {
  const space = spaces().find((s) => s.active), f = focused();
  const pane = f?.pane ? panes().find((p) => p.pane === f.pane) : null;
  const on = f?.pane === null ? (f.terminal?.includes("/") ? f.terminal.split("/")[0] : null) : space?.machine ?? null;
  return { cwd: pane?.cwd || f?.cwd || space?.folder, on };
}
const key = () => JSON.stringify(location());

function findNode(node, id) {
  if (node?.id === id) return node;
  for (const child of node?.children ?? []) {
    const found = findNode(child, id);
    if (found) return found;
  }
  return null;
}
const columnOpen = () => { const n = findNode(layout(), COLUMN); return !n || !n.hidden; };

// herdr's exec may not have ~/.local/bin on PATH; 127 means proj-status is not installed.
const RUN = 'p=$(command -v proj-status || echo "$HOME/.local/bin/proj-status"); [ -x "$p" ] || exit 127; exec "$p" --json "$@"';
const INSTALL = "uv tool install git+ssh://code.bcc.sh:23231/erewhon/proj-status";

function ago(iso) {
  if (!iso) return "";
  const s = Math.max(0, (Date.now() - Date.parse(iso)) / 1000);
  if (s < 60) return "just now";
  if (s < 3600) return `${Math.floor(s / 60)}m ago`;
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`;
  return `${Math.floor(s / 86400)}d ago`;
}

const STATE = { success: ["✓", "ansi2"], failure: ["✗", "ansi1"], error: ["✗", "ansi1"], pending: ["●", "blocked"],
  in_progress: ["●", "blocked"], queued: ["●", "blocked"], cancelled: ["–", "muted"], inactive: ["–", "muted"], none: ["·", "dim"] };
const mark = (state, t) => { const [glyph, color] = STATE[state] ?? ["?", "dim"]; return { glyph, color: t[color] ?? t.dim }; };

export default class ProjectStatus extends View {
  init(_props, cx) {
    this.report = null; this.error = null; this.missing = false; this.seen = null; this.loading = false;
    this.refresh(cx);
    cx.timer.every(POLL_MS, (cx) => {
      if (window()?.visible === false || !columnOpen()) return;
      this.refresh(cx);
    });
  }

  refresh(cx, force = false) {
    if (this.loading) return;
    const { cwd, on } = location(), context = key();
    if (!cwd) { this.report = null; this.error = "No folder"; return; }
    this.loading = true;
    cx.spawn(async (cx) => {
      try {
        const args = ["-c", RUN, "proj-status", ...(force ? ["--refresh"] : []), cwd];
        const r = await exec("sh", args, { cwd, on, timeout: 30000 });
        if (key() !== context) return;
        this.on = on; this.missing = r.code === 127;
        if (this.missing) { this.report = null; this.error = null; return; }
        if (r.code === 2 && !r.stdout.trim()) { this.report = null; this.error = (r.stderr || "Not a repository").trim(); return; }
        const report = JSON.parse(r.stdout);
        this.report = report; this.error = null;
      } catch (e) {
        if (key() === context) this.error = String(e?.message ?? e);
      } finally {
        this.loading = false;
        cx.notify();
      }
    });
  }

  open(url) {
    if (url) exec("xdg-open", [url]).catch(() => {});
  }

  title(text, t) {
    return div().pt(10).pb(4).text_size(11).font_semibold().text_color(t.muted).child(text.toUpperCase());
  }

  line(t, glyph, color, text, extra) {
    return h_flex().gap(8).items_center().min_w(0).py(2)
      .child(div().w(14).flex_none().text_color(color).child(glyph))
      .child(div().flex_1().min_w(0).truncate().child(text))
      .when(Boolean(extra), (el) => el.child(div().flex_none().text_size(11).text_color(t.dim).child(extra)));
  }

  sectionError(name, s, t) {
    return v_flex().child(this.title(name, t)).child(this.line(t, "!", t.ansi1, s.error || "failed"));
  }

  vcs(s, t) {
    if (s.status === "error") return this.sectionError("Working copy", s, t);
    const d = s.data;
    const rows = [this.title("Working copy", t)];
    rows.push(h_flex().gap(8).items_center().min_w(0).py(2)
      .child(div().flex_none().px(5).rounded(4).bg(t.raised).text_size(11).text_color(t.muted).child(d.kind))
      .child(div().flex_none().text_size(11).text_color(t.dim).child(d.head?.id?.slice(0, 8) ?? ""))
      .child(div().flex_1().min_w(0).truncate().child(d.head?.description || "(no description)")));
    if (d.bookmarks?.length) rows.push(this.line(t, "⎇", t.dim, d.bookmarks.join(", "), d.upstream ? `→ ${d.upstream}` : null));
    if (d.conflicts) rows.push(this.line(t, "!", t.ansi1, `${d.conflicts} conflicted`));
    rows.push(d.dirty
      ? this.line(t, "●", t.blocked, `${d.changed_files} uncommitted file${d.changed_files === 1 ? "" : "s"}`)
      : this.line(t, "✓", t.ansi2, "Clean"));
    if (!d.has_remote) rows.push(this.line(t, "·", t.dim, "No remote"));
    else {
      const unpushed = d.unpushed?.length ?? 0;
      if (unpushed) rows.push(this.line(t, "↑", t.blocked, `${unpushed}${d.unpushed_more ? "+" : ""} unpushed commit${unpushed === 1 ? "" : "s"}`));
      if (d.behind) rows.push(this.line(t, "↓", t.blocked, `${d.behind} behind ${d.upstream ?? "upstream"}`));
      if (!unpushed && !d.behind) rows.push(this.line(t, "✓", t.ansi2, "In sync with the remote"));
      for (const c of (d.unpushed ?? []).slice(0, 5)) rows.push(h_flex().gap(8).pl(22).min_w(0).text_size(11.5)
        .child(div().flex_none().text_color(t.dim).child(c.id?.slice(0, 8) ?? ""))
        .child(div().flex_1().min_w(0).truncate().text_color(t.muted).child(c.description || "(no description)")));
    }
    return v_flex().children(rows);
  }

  ci(s, t) {
    if (s.status === "error") return this.sectionError("CI", s, t);
    const d = s.data, m = mark(d.state, t);
    const label = d.provider === "github" ? "GitHub Actions" : "sprinkles";
    const rows = [this.title(`CI · ${label}`, t)];
    let head = d.state === "none" ? "No runs for this commit" : d.state;
    if (!d.sha) head = "Branch not on the remote";
    else if (!d.head_is_pushed) head += " (local commits not pushed)";
    rows.push(h_flex().id("ci-repo").cursor_pointer().hover((st) => st.bg(t.hover)).rounded(5)
      .on_click(() => this.open(d.web_url))
      .child(this.line(t, m.glyph, m.color, head, d.ref ? `${d.ref} @ ${d.sha?.slice(0, 7) ?? ""}` : null)));
    if (d.branch_state && d.branch_state !== "none" && d.branch_state !== d.state) {
      const b = mark(d.branch_state, t);
      rows.push(this.line(t, b.glyph, b.color, `Latest on ${d.ref}: ${d.branch_state}`));
    }
    d.runs?.slice(0, 8).forEach((run, i) => {
      const r = mark(run.state, t);
      rows.push(h_flex().id(`ci-run-${i}`).pl(14).rounded(5).cursor_pointer().hover((st) => st.bg(t.hover))
        .on_click(() => this.open(run.url))
        .child(this.line(t, r.glyph, r.color, run.name || run.description || "run", ago(run.updated_at || run.started_at))));
    });
    return v_flex().children(rows);
  }

  deploy(s, t) {
    if (s.status === "error") return this.sectionError("Deployments", s, t);
    const rows = [this.title("Deployments", t)];
    for (const [i, dep] of (s.data?.environments ?? []).entries()) {
      const m = mark(dep.state, t);
      rows.push(h_flex().id(`deploy-${i}`).rounded(5).cursor_pointer().hover((st) => st.bg(t.hover))
        .on_click(() => this.open(dep.url))
        .child(this.line(t, m.glyph, m.color, `${dep.environment}: ${dep.state}`, `${dep.ref ?? ""} ${ago(dep.created_at)}`.trim())));
    }
    return v_flex().children(rows);
  }

  // Issues and PRs: one row each, newest-updated first as gh returns them; a click opens it.
  github(kind, s, t) {
    const jira = s.data?.provider === "jira", shown = kind === "prs" ? 10 : jira ? 10 : 8;
    const title = kind === "prs" ? "Pull requests" : jira ? `Jira · ${s.data.repo}` : "Issues";
    if (s.status === "error") return this.sectionError(kind === "prs" ? title : "Issues", s, t);
    const d = s.data, rows = [this.title(`${title} · ${d.total}${d.more ? "+" : ""} open`, t)];
    if (!d.items.length) rows.push(this.line(t, "✓", t.ansi2, `No open ${kind === "prs" ? "pull requests" : "issues"}`));
    d.items.slice(0, shown).forEach((it, i) => {
      let glyph = "○", color = t.ansi2, extra = ago(it.updated_at);
      if (kind === "prs") {
        ({ glyph, color } = it.checks === "none" ? { glyph: "·", color: t.dim } : mark(it.checks, t));
        const review = { APPROVED: "approved", CHANGES_REQUESTED: "changes", REVIEW_REQUIRED: "review" }[it.review];
        extra = [it.draft ? "draft" : review, it.author].filter(Boolean).join(" · ");
      } else if (jira) {
        const active = /progress|review|testing/i.test(it.status ?? "");
        glyph = active ? "●" : "○"; color = active ? t.blocked : t.dim; extra = it.status;
      } else if (it.labels.length) extra = it.labels.map((l) => l.name).slice(0, 2).join(", ");
      rows.push(h_flex().id(`${kind}-${i}`).rounded(5).cursor_pointer().hover((st) => st.bg(t.hover))
        .on_click(() => this.open(it.url))
        .child(h_flex().flex_1().min_w(0).gap(8).items_center().py(2)
          .child(div().w(14).flex_none().text_color(color).child(glyph))
          .child(div().flex_none().text_size(11).text_color(t.dim).child(it.key ?? `#${it.number}`))
          .child(div().flex_1().min_w(0).truncate().text_color(it.draft ? t.muted : t.foreground).child(it.title))
          .when(Boolean(extra), (el) => el.child(div().flex_none().max_w(140).truncate().text_size(11).text_color(t.dim).child(extra)))));
    });
    const more = d.total - Math.min(d.items.length, shown);
    if (more > 0 && jira) rows.push(div().pl(22).py(2).text_size(11.5).text_color(t.dim).child(`${more}${d.more ? "+" : ""} more in Jira`));
    else if (more > 0) rows.push(div().id(`${kind}-more`).pl(22).py(2).text_size(11.5).text_color(t.dim).cursor_pointer()
      .hover((st) => st.text_color(t.foreground))
      .on_click(() => this.open(`https://github.com/${d.repo}/${kind === "prs" ? "pulls" : "issues"}`))
      .child(`${more} more on GitHub`));
    return v_flex().children(rows);
  }

  // GitHub-profile grid: a column per week, Sunday on top; proj-status supplies the levels.
  heatmap(s, t) {
    if (s.status === "error") return this.sectionError("Activity", s, t);
    const d = s.data, cell = 5, gap = 1.5;
    const shade = ["", "50", "88", "c0", ""];
    const color = (n) => {
      const level = d.levels.filter((x) => n >= x).length;
      return level === 0 ? t.raised : t.ansi2 + shade[level];
    };
    const weeks = [];
    for (let w = 0; w * 7 < d.days.length; w++) {
      weeks.push(v_flex().gap(gap).flex_none().children(d.days.slice(w * 7, w * 7 + 7)
        .map((n) => div().size(cell).rounded(1).bg(color(n)))));
    }
    const busy = d.days.filter(Boolean).length;
    return v_flex().child(this.title(`Activity · ${d.mine_only ? "my commits" : "commits"}`, t))
      .child(h_flex().gap(gap).py(4).children(weeks))
      .child(div().text_size(11).text_color(t.dim)
        .child(`${d.total} in the last year · ${busy} active days · up to ${d.max} a day`));
  }

  // Sections this panel does not draw yet show their status only.
  generic(name, s, t) {
    if (s.status === "error") return this.sectionError(name, s, t);
    const items = Array.isArray(s.data?.items) ? s.data.items : null;
    return v_flex().child(this.title(name, t))
      .child(this.line(t, "·", t.dim, items ? `${items.length} item${items.length === 1 ? "" : "s"}` : "ok"));
  }

  body(t) {
    if (this.missing) return v_flex().p(12).gap(8).text_size(12)
      .child(div().text_color(t.blocked).child(`proj-status is not installed${this.on ? ` on ${this.on}` : ""}.`))
      .child(div().text_color(t.muted).child("Install it with:"))
      .child(div().p(8).rounded(6).bg(t.raised).font_family("JetBrains Mono").text_size(11).child(INSTALL));
    if (this.error) return div().p(12).text_size(12).text_color(t.dim).child(this.error);
    const r = this.report;
    if (!r) return div().p(12).text_size(12).text_color(t.dim).child("Loading…");
    const out = [];
    if (r.config_error) out.push(this.line(t, "!", t.ansi1, `Config: ${r.config_error}`));
    const draw = { vcs: (s) => this.vcs(s, t), ci: (s) => this.ci(s, t), deploy: (s) => this.deploy(s, t),
      issues: (s) => this.github("issues", s, t), prs: (s) => this.github("prs", s, t), heatmap: (s) => this.heatmap(s, t) };
    for (const [name, s] of Object.entries(r.sections ?? {})) {
      if (s.status === "absent") continue;
      out.push((draw[name] ?? ((s) => this.generic(name, s, t)))(s));
    }
    return v_flex().id("project-status-body").size_full().overflow_y_scroll().px(12).pb(12).text_size(12.5).children(out);
  }

  render(cx) {
    const t = theme();
    if (key() !== this.seen) { this.seen = key(); this.report = null; this.error = null; this.missing = false; this.refresh(cx); }
    const r = this.report;
    const header = h_flex().id("project-status-header").h(30).px(10).gap(8).flex_none().items_center()
      .border_b(1).border_color(t.border).text_size(12)
      .child(div().font_semibold().text_color(t.foreground).child("Status"))
      .child(div().flex_1().min_w(0).truncate().text_color(t.dim).child(r?.repo?.name ?? ""))
      .when(Boolean(this.on), (el) => el.child(div().text_color(t.muted).child(this.on)))
      .child(div().id("project-status-refresh").size(22).flex().items_center().justify_center().rounded(5)
        .cursor_pointer().hover((s) => s.bg(t.hover)).tooltip("Refresh (skip the cache)")
        .on_click((_e, cx) => this.refresh(cx, true))
        .child(this.loading
          ? svg("mods/workspace-chrome/spinner.svg").size(13).text_color(t.muted).spin(900)
          : svg("mods/workspace-chrome/clock.svg").size(13).text_color(t.muted)));
    return v_flex().size_full().bg(t.surface).text_color(t.foreground)
      .child(header)
      .child(div().flex_1().min_h(0).child(this.body(t)));
  }
}
